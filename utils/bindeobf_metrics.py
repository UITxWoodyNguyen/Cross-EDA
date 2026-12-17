"""Bug-fixed 4-dimensional BinDeObfBench evaluation metrics, GCC compilation + type-stubbing,
and paired execution probe evaluator for Measurement Paradox (Build Rate vs Matched Rate).
"""

from __future__ import annotations

import math
import os
import re
import subprocess
import tempfile
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .code_sanitizer import detect_silent_patch_or_guard, restore_compact_c_spacing, sanitize_c_code

# Exact published reference values from BinDeObfBench paper summary (for 05b & 07 gap tables)
PAPER_BENCHMARKS: Dict[str, Any] = {
    "clean_reference": {"delta_entropy": 5.61, "halstead_effort": 7.75e4},
    "dataset_targets": {
        "codenet_filtered_programs": 2092,
        "codenet_total_submissions": 754058,
        "stripped_binaries": 1564816,
        "obfuscated_programs": 2108736,
        "malware_functions": 500,
        "per_config_samples": 500,
    },
    "rq1_single_x64_o0": {
        "D810_BCF_bleu": 82.96,
        "ChatDEOB_BCF_bleu": 63.97,
        "ChatDEOB_BCF_semantic": 72.45,
        "ReCopilot_BCF_bleu": 33.10,
        "ReCopilot_BCF_semantic": 71.17,
        "DeepSeekR1_FLA_bleu_gain": 18.89,
        "DeepSeekR1_FLA_semantic_gain": 3.95,
        "Llama31_FLA_bleu_drop": -5.31,
        "Qwen25Coder32B_BCF_bleu_gain": 16.14,
        "Qwen25Coder32B_BCF_semantic_gain": 2.30,
        "Llama31_BCF_bleu_drop": -7.98,
        "Llama31_BCF_semantic_drop": -9.14,
    },
    "rq2_multilevel": {
        "ChatDEOB_L1_semantic": 78.24,
        "ChatDEOB_L6_semantic": 58.30,
        "ChatDEOB_L6_halstead": 40.15e4,
        "ReCopilot_L1_semantic": 74.18,
        "ReCopilot_L6_semantic": 54.62,
        "DeepSeekR1_L1_semantic": 69.60,
        "DeepSeekR1_L6_semantic": 62.89,
        "DeepSeekR1_L6_halstead": 36.92e4,
    },
    "rq3_cross_isa": {
        "CodeLlama_O3_ARM_halstead": 31.23e4,
        "DeepSeekR1_O3_ARM_halstead": 27.08e4,
        "DeepSeekR1_ARM_semantic": 72.31,
        "DeepSeekR1_O1_ARM_semantic": 74.20,
    },
    "rq4_fewshot": {
        "input_halstead_before": 25.74e4,
        "CodeLlama_5shot_semantic": 72.92,
        "DeepSeekR1_5shot_semantic": 70.29,
    },
    "sk2decompile_humaneval": {
        "O0": 86.59,
        "O1": 70.59,
        "O2": 61.31,
        "O3": 57.52,
        "ALL_AVG": 69.00,
    },
}

STD_HEADERS = """#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>
#include <math.h>
#include <limits.h>
#include <ctype.h>
#include <assert.h>
typedef unsigned char uchar;
typedef unsigned short ushort;
typedef unsigned int uint;
typedef unsigned long ulong;
typedef unsigned long long ullong;
typedef long long llong;
typedef char my_bool;
typedef unsigned char _BYTE;
typedef unsigned short _WORD;
typedef unsigned int _DWORD;
typedef unsigned long long _QWORD;
#ifndef __fastcall
#define __fastcall
#endif
#ifndef __cdecl
#define __cdecl
#endif
#ifndef __stdcall
#define __stdcall
#endif
#ifndef __int64
#define __int64 long long
#endif
#ifndef __int8
#define __int8 char
#endif
#ifndef __int16
#define __int16 short
#endif
#ifndef __int32
#define __int32 int
#endif
#ifndef LODWORD
#define LODWORD(x) (*((unsigned int*)&(x)))
#endif
#ifndef HIDWORD
#define HIDWORD(x) (*((unsigned int*)&(x)+1))
#endif
"""

GCC_COMPAT_FLAGS = [
    "-O0",
    "-std=gnu99",
    "-Wno-incompatible-pointer-types",
    "-Wno-int-conversion",
    "-Wno-implicit-function-declaration",
    "-Wno-implicit-int",
    "-Wno-builtin-declaration-mismatch",
]


def _simple_code_tokenize(code: str) -> List[str]:
    return re.findall(r"[A-Za-z_]\w*|0x[0-9A-Fa-f]+|\d+|[^\s\w]", code or "")


def compute_bleu_score(reference: str, hypothesis: str, tokenizer=None) -> float:
    """Compute sentence BLEU with SmoothingFunction().method4 (BinDeObfBench Lexical Consistency)."""
    ref_s = (reference or "").strip()
    hyp_s = (hypothesis or "").strip()
    if not ref_s or not hyp_s:
        return 0.0
    from nltk.translate.bleu_score import SmoothingFunction, sentence_bleu

    smoothie = SmoothingFunction().method4
    if tokenizer is not None:
        ref_tok = tokenizer.tokenize(ref_s)
        hyp_tok = tokenizer.tokenize(hyp_s)
    else:
        ref_tok = _simple_code_tokenize(ref_s)
        hyp_tok = _simple_code_tokenize(hyp_s)
    if not ref_tok or not hyp_tok:
        return 0.0
    return float(sentence_bleu([ref_tok], hyp_tok, smoothing_function=smoothie))


def compute_bleu_scores(pairs: List[Tuple[str, str]], tokenizer=None) -> List[float]:
    return [compute_bleu_score(ref, hyp, tokenizer=tokenizer) for ref, hyp in pairs]


class IDAPseudoCodeExtractor:
    """Extract parameters, IDA global symbols, function calls, and returns.

    Fixes missing '+' quantifier on ``dword_[0-9A-Fa-f]+`` present in the original repo.
    """

    def __init__(self, code: str):
        self.code = code or ""

    def extract_parameters(self) -> List[str]:
        m = re.search(r"^[\w\s\*\(\)]+?\b\w+\s*\(([^)]*)\)", self.code, re.M)
        if not m:
            return []
        param_str = m.group(1).strip()
        if not param_str or param_str == "void":
            return []
        params = []
        for p in param_str.split(","):
            m2 = re.search(r"(\w+)\s*$", p.strip())
            if m2:
                params.append(m2.group(1))
        return params

    def extract_globals(self) -> List[str]:
        pattern = (
            r"\b(byte_[0-9A-Fa-f]+|word_[0-9A-Fa-f]+|dword_[0-9A-Fa-f]+|"
            r"qword_[0-9A-Fa-f]+|off_[0-9A-Fa-f]+|unk_[0-9A-Fa-f]+|g_\w+)\b"
        )
        return list(set(re.findall(pattern, self.code)))

    def extract_function_calls(self) -> List[str]:
        return list(set(re.findall(r"\b(sub_[0-9A-Fa-f]+|FUN_[0-9A-Fa-f]+)\s*\(", self.code)))

    def extract_return_values(self) -> List[str]:
        return re.findall(r"return\s+([^;]+);", self.code)

    def extract_all(self) -> Dict[str, List[str]]:
        return {
            "parameters": self.extract_parameters(),
            "global_variables": self.extract_globals(),
            "function_calls": self.extract_function_calls(),
            "return_values": self.extract_return_values(),
        }


def _jaccard(a: List[str], b: List[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa and not sb:
        return 1.0
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def compute_jaccard_similarity(code1: str, code2: str) -> float:
    f1 = IDAPseudoCodeExtractor(code1).extract_all()
    f2 = IDAPseudoCodeExtractor(code2).extract_all()
    return float(np.mean([_jaccard(f1[k], f2[k]) for k in f1]))


def min_max_norm(x: np.ndarray) -> np.ndarray:
    arr = np.asarray(x, dtype=np.float64)
    if arr.size == 0:
        return arr
    span = arr.max() - arr.min()
    if span <= 1e-12:
        return np.ones_like(arr) * float(arr.mean())
    return (arr - arr.min()) / (span + 1e-8)


class DualSemanticEvaluator:
    """Bug-fixed Dual-Perspective Semantic Fusion evaluator (ALPHA=0.55, BETA=0.45).

    Fixes:
      1. Invalid dict syntax and missing '+' in ``dword_[0-9A-Fa-f]+`` regex.
      2. Attention-mask-weighted mean pooling (instead of averaging padding tokens).
      3. Graceful Jaccard-only fallback if no transformer embedding model is loaded.
    """

    def __init__(
        self,
        base_model_path: Optional[str] = None,
        embed_weight_path: Optional[str] = None,
        max_len: int = 2048,
        batch_size: int = 2,
        alpha: float = 0.55,
    ):
        self.alpha = alpha
        self.beta = 1.0 - alpha
        self.max_len = max_len
        self.batch_size = max(1, int(batch_size))
        self.model = None
        self.tokenizer = None
        self.device = "cpu"

        if base_model_path:
            import torch
            from transformers import AutoModel, AutoTokenizer

            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            if self.device == "cuda":
                bf16_ok = getattr(torch.cuda, "is_bf16_supported", lambda: False)()
                model_dtype = torch.bfloat16 if bf16_ok else torch.float16
            else:
                model_dtype = torch.float32

            self.tokenizer = AutoTokenizer.from_pretrained(base_model_path, trust_remote_code=True)
            try:
                self.model = AutoModel.from_pretrained(
                    base_model_path,
                    trust_remote_code=True,
                    dtype=model_dtype,
                ).to(self.device)
            except TypeError:
                self.model = AutoModel.from_pretrained(
                    base_model_path,
                    trust_remote_code=True,
                    torch_dtype=model_dtype,
                ).to(self.device)
            if hasattr(self.model, "config") and hasattr(self.model.config, "use_cache"):
                self.model.config.use_cache = False
            if embed_weight_path and os.path.exists(embed_weight_path):
                state_dict = torch.load(embed_weight_path, map_location="cpu")
                self.model.load_state_dict(state_dict, strict=False)
            self.model.eval()

    def _encode_batch(self, texts: List[str]):
        import torch

        enc = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=self.max_len,
            return_tensors="pt",
        )
        enc = {k: v.to(self.device) for k, v in enc.items()}
        with torch.no_grad():
            try:
                out = self.model(**enc, use_cache=False)
            except TypeError:
                out = self.model(**enc)
            hidden = out.last_hidden_state
            if "attention_mask" in enc:
                mask = enc["attention_mask"].unsqueeze(-1).type_as(hidden)
                denom = mask.sum(dim=1).clamp(min=1e-9)
                emb = (hidden * mask).sum(dim=1) / denom
            else:
                emb = hidden.mean(dim=1)
            normed = torch.nn.functional.normalize(emb, dim=-1).float().cpu()
        del out, hidden, enc
        return normed

    def evaluate_pairs(
        self,
        pairs: List[Tuple[str, str]],
        apply_minmax: bool = False,
    ) -> Dict[str, Any]:
        """Evaluate ``(candidate, reference)`` code pairs and return raw + fused scores."""
        if not pairs:
            return {"jaccard": [], "embedding": [], "fused": [], "avg_fused": 0.0}

        jac = np.array([compute_jaccard_similarity(a, b) for a, b in pairs], dtype=np.float64)

        if self.model is not None:
            import torch

            emb_sims: List[float] = []
            cur_bs = max(1, int(self.batch_size))
            idx = 0
            while idx < len(pairs):
                batch = pairs[idx : idx + cur_bs]
                try:
                    e1 = self._encode_batch([x[0] for x in batch])
                    e2 = self._encode_batch([x[1] for x in batch])
                    emb_sims.extend((e1 * e2).sum(dim=1).float().cpu().numpy().tolist())
                    idx += len(batch)
                except torch.cuda.OutOfMemoryError:
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()
                    if cur_bs > 1:
                        cur_bs = max(1, cur_bs // 2)
                        self.batch_size = cur_bs
                        print(f"[WARN] CUDA OOM in DualSemanticEvaluator; retrying with batch_size={cur_bs}.")
                    elif self.device != "cpu":
                        print("[WARN] CUDA OOM at batch_size=1; falling back DualSemanticEvaluator to CPU.")
                        self.device = "cpu"
                        self.model = self.model.float().to("cpu")
                        if torch.cuda.is_available():
                            torch.cuda.empty_cache()
                    else:
                        raise
            emb = np.array(emb_sims, dtype=np.float64)
            emb_use = min_max_norm(emb) if apply_minmax else emb
            jac_use = min_max_norm(jac) if apply_minmax else jac
            fused = self.alpha * emb_use + self.beta * jac_use
        else:
            emb = np.full_like(jac, np.nan)
            fused = jac.copy()

        return {
            "jaccard": jac.tolist(),
            "embedding": emb.tolist(),
            "fused": fused.tolist(),
            "avg_jaccard": float(np.mean(jac)),
            "avg_embedding": float(np.nanmean(emb)) if not np.all(np.isnan(emb)) else None,
            "avg_fused": float(np.mean(fused)),
        }

    def close(self) -> None:
        """Release transformer weights and clear CUDA cache."""
        import gc

        self.model = None
        self.tokenizer = None
        gc.collect()
        try:
            import torch

            if torch.cuda.is_available():
                torch.cuda.empty_cache()
                if hasattr(torch.cuda, "ipc_collect"):
                    torch.cuda.ipc_collect()
        except Exception:
            pass


def shannon_entropy(tokens: List[str]) -> float:
    """Compute Shannon entropy H(X) over a list of tokens in O(n) time."""
    n = len(tokens)
    if n == 0:
        return 0.0
    counts = Counter(tokens)
    ent = 0.0
    for c in counts.values():
        p = c / n
        ent -= p * math.log2(p)
    return ent


def compute_delta_entropy(code: str, tokenizer=None) -> float:
    """Compute BinDeObfBench Token-wise Delta Entropy sum in O(n) time.

    Mathematically identical to the telescoping sum in ``Metrics/CodeSimplicity.py``:
    ``sum_{i=1..n} (H(tokens[:i]) - H(tokens[:i-1])) = H(tokens[:n]) - 0 = H(tokens)``.
    Clean unobfuscated reference in the paper is ``5.61``.
    """
    text = (code or "").strip()
    if not text:
        return 0.0
    toks = tokenizer.tokenize(text) if tokenizer is not None else _simple_code_tokenize(text)
    return float(shannon_entropy(toks))


_HALSTEAD_KEYWORDS = {"int", "void", "return", "for", "while", "else", "if"}
_HALSTEAD_SEPARATORS = {" ", "\n", "\t", "\r"}
_HALSTEAD_OPERS = {
    ",", ";", "=", "+", "*", "-", "(", ")", "!", "/", ">", "<", "{", "}", "[", "]",
    "++", "--", "+=", "-=", "*=", ">=", "<=", "!=", "==", "%", "&", "&&", "|", "||",
}
_HALSTEAD_DOUBLE = {"=", "+", "*", "-", ">", "<", "!", "&", "|"}
_HALSTEAD_LOOPS = {"if", "for", "while"}


def calculate_halstead_safe(code: str) -> Dict[str, float]:
    """Bug-fixed Halstead complexity calculator matching ``Metrics/utils/halstead.py``.

    Fixes missing trailing-token flush after EOF and adds zero-division guards when
    code snippets are malformed or empty (never truncates at 50 samples).
    """
    text = code or ""
    splits: List[str] = []
    word = ""
    opr = ""

    for char in text:
        if char in _HALSTEAD_SEPARATORS:
            if word:
                splits.append(word)
            if opr:
                splits.append(opr)
                opr = ""
            word = ""
        elif char in _HALSTEAD_OPERS and char in _HALSTEAD_DOUBLE:
            if word:
                splits.append(word)
            opr += char
            word = ""
        elif char in _HALSTEAD_OPERS:
            if word:
                splits.append(word)
            if opr:
                splits.append(opr)
                opr = ""
            splits.append(char)
            word = ""
        else:
            if opr:
                splits.append(opr)
                opr = ""
            word += char

    if word:
        splits.append(word)
    if opr:
        splits.append(opr)

    operators: Dict[str, int] = {}
    operands: Dict[str, int] = {}
    for tok in splits:
        if tok in _HALSTEAD_KEYWORDS or tok in _HALSTEAD_OPERS:
            operators[tok] = operators.get(tok, 0) + 1
        else:
            operands[tok] = operands.get(tok, 0) + 1

    small_n1 = len(operators)
    cap_n1 = sum(operators.values())
    small_n2 = len(operands)
    cap_n2 = sum(operands.values())

    prog_length = cap_n1 + cap_n2
    prog_vocab = small_n1 + small_n2
    cc_count = 1 + sum(operators.get(w, 0) for w in _HALSTEAD_LOOPS)

    if prog_length == 0 or prog_vocab <= 1 or small_n2 == 0:
        return {
            "n1": small_n1,
            "N1": cap_n1,
            "n2": small_n2,
            "N2": cap_n2,
            "progLength": prog_length,
            "progVocab": prog_vocab,
            "volume": 0.0,
            "difficulty": 0.0,
            "progEffort": 0.0,
            "ccCount": cc_count,
        }

    est_len = (small_n1 * (math.log2(small_n1) if small_n1 > 0 else 0.0)) + (
        small_n2 * (math.log2(small_n2) if small_n2 > 0 else 0.0)
    )
    volume = est_len * math.log2(prog_vocab)
    difficulty = (small_n1 / 2.0) * (cap_n2 / small_n2)
    effort = difficulty * volume
    return {
        "n1": small_n1,
        "N1": cap_n1,
        "n2": small_n2,
        "N2": cap_n2,
        "progLength": prog_length,
        "progVocab": prog_vocab,
        "volume": float(volume),
        "difficulty": float(difficulty),
        "progEffort": float(effort),
        "ccCount": int(cc_count),
    }


def classify_gcc_error(stderr: str) -> str:
    """Classify GCC stderr into syntax, type/symbol, or other compilation error."""
    err = (stderr or "").lower()
    if not err.strip():
        return "none"
    type_markers = (
        "unknown type name",
        "undeclared",
        "implicit declaration",
        "undefined reference",
        "incomplete type",
        "has no member named",
        "conflicting types",
        "redefinition of",
    )
    if any(m in err for m in type_markers):
        return "type_or_symbol_error"
    syntax_markers = (
        "expected ';'",
        "expected ')'",
        "expected '}'",
        "expected expression",
        "expected declaration",
        "stray '",
        "unterminated",
        "parse error",
    )
    if any(m in err for m in syntax_markers):
        return "syntax_error"
    return "other_compile_error"


def generate_type_stubs(code: str, gcc_stderr: str) -> str:
    """Generate minimal forward typedefs/stubs for missing IDA/project types from GCC stderr."""
    stubs: List[str] = []
    seen = set()
    for pat, tmpl in (
        (r"unknown type name '([A-Za-z_]\w*)'", "typedef long long {name};"),
        (r"'([A-Za-z_]\w*)' undeclared", "typedef long long {name};"),
    ):
        for name in re.findall(pat, gcc_stderr or ""):
            if name not in seen and name not in {"int", "void", "char", "long"}:
                seen.add(name)
                stubs.append(tmpl.format(name=name))
    if not stubs:
        return code
    return "\n".join(stubs) + "\n" + code


def _filter_func_dep(func_dep: str) -> str:
    """Drop stray single-line .c/.h path annotations while preserving real helper code."""
    dep = (func_dep or "").strip()
    if not dep:
        return ""
    if "\n" not in dep and (dep.endswith((".c", ".h")) or (dep.startswith("/") and "{" not in dep)):
        return ""
    return dep


def compile_and_classify_c(
    code: str,
    target_func_name: Optional[str] = None,
    use_type_stubs: bool = False,
    gcc_bin: str = "gcc",
    timeout: int = 10,
    func_dep: str = "",
    apply_compact_spacer: bool = True,
) -> Dict[str, Any]:
    """Compile sanitized C snippet cleanly to an object file and return diagnostics."""
    sanitized = sanitize_c_code(
        code,
        target_func_name=target_func_name,
        apply_compact_spacer=apply_compact_spacer,
    )
    if not sanitized:
        return {
            "comp_ok": False,
            "comp_stub_ok": False,
            "err_type": "syntax_error",
            "err_msg": "Empty sanitized code",
            "sanitized_code": "",
        }

    dep_clean = _filter_func_dep(func_dep)
    dep_block = (dep_clean + "\n") if dep_clean else ""

    with tempfile.TemporaryDirectory() as td:
        src_path = os.path.join(td, "cand.c")
        obj_path = os.path.join(td, "cand.o")
        full_src = STD_HEADERS + "\n" + dep_block + sanitized
        with open(src_path, "w", encoding="utf-8") as f:
            f.write(full_src)

        cmd = [gcc_bin, "-c", src_path, "-o", obj_path] + GCC_COMPAT_FLAGS
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except Exception as exc:
            return {
                "comp_ok": False,
                "comp_stub_ok": False,
                "err_type": "other_compile_error",
                "err_msg": str(exc),
                "sanitized_code": sanitized,
            }

        if proc.returncode == 0:
            return {
                "comp_ok": True,
                "comp_stub_ok": True,
                "err_type": "none",
                "err_msg": "",
                "sanitized_code": sanitized,
            }

        err_msg = (proc.stderr or "")[:800]
        err_type = classify_gcc_error(err_msg)
        comp_stub_ok = False

        if use_type_stubs:
            stubbed = STD_HEADERS + "\n" + dep_block + generate_type_stubs(sanitized, err_msg)
            stub_src = os.path.join(td, "cand_stub.c")
            with open(stub_src, "w", encoding="utf-8") as f:
                f.write(stubbed)
            try:
                p2 = subprocess.run(
                    [gcc_bin, "-c", stub_src, "-o", obj_path] + GCC_COMPAT_FLAGS,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                )
                comp_stub_ok = p2.returncode == 0
            except Exception:
                comp_stub_ok = False

        return {
            "comp_ok": False,
            "comp_stub_ok": comp_stub_ok,
            "err_type": err_type,
            "err_msg": err_msg,
            "sanitized_code": sanitized,
        }


def check_execution_equivalence(
    ref_source_code: str,
    cand_code: str,
    probe_inputs: Optional[List[str]] = None,
    gcc_bin: str = "gcc",
    timeout: int = 5,
    test_code: str = "",
    func_dep: str = "",
    target_func_name: Optional[str] = None,
    apply_compact_spacer: bool = True,
) -> Dict[str, Any]:
    """Compare standalone compilable programs or assert-harness functions to detect Measurement Paradox.

    Supports two modes:
      1. Unit-test assert harness mode when ``test_code`` is provided (e.g. expanded HumanEval-C).
      2. Standalone ``main()`` stdin probe mode (for Zenodo CodeNet samples).
    """
    has_unit_test = bool((test_code or "").strip())
    has_main = bool((ref_source_code or "").strip()) and ("main" in (ref_source_code or ""))
    if not has_unit_test and not has_main:
        return {
            "testable": False,
            "ref_built": False,
            "cand_built": False,
            "matched": None,
            "divergent": None,
            "crash_absence": False,
            "exec_err_type": "not_testable",
            "silent_guard_info": detect_silent_patch_or_guard(ref_source_code, cand_code),
        }

    dep_clean = _filter_func_dep(func_dep)
    dep_block = (dep_clean + "\n") if dep_clean else ""
    cand_clean = sanitize_c_code(
        cand_code,
        target_func_name=target_func_name if has_unit_test else None,
        apply_compact_spacer=apply_compact_spacer,
    )
    silent_info = detect_silent_patch_or_guard(ref_source_code, cand_clean)

    if has_unit_test:
        if not cand_clean:
            return {
                "testable": True,
                "ref_built": False,
                "cand_built": False,
                "matched": False,
                "divergent": False,
                "crash_absence": False,
                "exec_err_type": "syntax_error",
                "silent_guard_info": silent_info,
            }
        with tempfile.TemporaryDirectory() as td:
            cand_c = os.path.join(td, "cand_test.c")
            cand_bin = os.path.join(td, "cand_test.out")
            cand_full = f"{STD_HEADERS}\n{dep_block}{cand_clean}\n\n{test_code}\n"
            with open(cand_c, "w", encoding="utf-8") as f:
                f.write(cand_full)

            c_comp = subprocess.run([gcc_bin, cand_c, "-o", cand_bin, "-lm"] + GCC_COMPAT_FLAGS, capture_output=True, text=True, timeout=15)
            cand_built = c_comp.returncode == 0

            ref_built = True
            ref_crashed = False
            if (ref_source_code or "").strip():
                ref_c = os.path.join(td, "ref_test.c")
                ref_bin = os.path.join(td, "ref_test.out")
                with open(ref_c, "w", encoding="utf-8") as f:
                    f.write(f"{STD_HEADERS}\n{dep_block}{ref_source_code}\n\n{test_code}\n")
                r_comp = subprocess.run([gcc_bin, ref_c, "-o", ref_bin, "-lm"] + GCC_COMPAT_FLAGS, capture_output=True, text=True, timeout=15)
                ref_built = r_comp.returncode == 0
                if ref_built:
                    try:
                        r_run = subprocess.run([ref_bin], capture_output=True, text=True, timeout=timeout)
                        ref_crashed = r_run.returncode < 0
                    except subprocess.TimeoutExpired:
                        ref_crashed = True

            if not cand_built:
                return {
                    "testable": True,
                    "ref_built": ref_built,
                    "cand_built": False,
                    "matched": False if ref_built else None,
                    "divergent": False,
                    "crash_absence": False,
                    "exec_err_type": classify_gcc_error(c_comp.stderr),
                    "silent_guard_info": silent_info,
                    "cand_err": (c_comp.stderr or "")[:600],
                }

            import signal as _sig

            try:
                c_run = subprocess.run([cand_bin], capture_output=True, text=True, timeout=timeout)
                if c_run.returncode == 0:
                    matched = not ref_crashed
                    crash_absence = bool(ref_crashed or (not matched and silent_info["has_silent_guard"]))
                    return {
                        "testable": True,
                        "ref_built": ref_built,
                        "cand_built": True,
                        "matched": matched,
                        "match_ratio": 1.0 if matched else 0.0,
                        "divergent": not matched,
                        "ref_crashed": ref_crashed,
                        "crash_absence": crash_absence,
                        "exec_err_type": "none",
                        "silent_guard_info": silent_info,
                    }
                if c_run.returncode < 0:
                    s = -c_run.returncode
                    et = "segfault_error" if s == _sig.SIGSEGV else ("assertion_or_abort_error" if s == _sig.SIGABRT else "runtime_signal_error")
                else:
                    et = "semantic_logic_error"
                return {
                    "testable": True,
                    "ref_built": ref_built,
                    "cand_built": True,
                    "matched": False,
                    "match_ratio": 0.0,
                    "divergent": True,
                    "ref_crashed": ref_crashed,
                    "crash_absence": bool(silent_info["has_silent_guard"]),
                    "exec_err_type": et,
                    "silent_guard_info": silent_info,
                }
            except subprocess.TimeoutExpired:
                return {
                    "testable": True,
                    "ref_built": ref_built,
                    "cand_built": True,
                    "matched": False,
                    "match_ratio": 0.0,
                    "divergent": True,
                    "ref_crashed": ref_crashed,
                    "crash_absence": False,
                    "exec_err_type": "infinite_loop_timeout",
                    "silent_guard_info": silent_info,
                }

    probes = probe_inputs or ["0\n", "1\n", "5\n1 2 3 4 5\n", "-1\n", "10 20\n"]
    with tempfile.TemporaryDirectory() as td:
        ref_c = os.path.join(td, "ref.c")
        ref_bin = os.path.join(td, "ref.out")
        cand_c = os.path.join(td, "cand.c")
        cand_bin = os.path.join(td, "cand.out")

        with open(ref_c, "w", encoding="utf-8") as f:
            f.write(STD_HEADERS + "\n" + dep_block + ref_source_code)
        with open(cand_c, "w", encoding="utf-8") as f:
            f.write(STD_HEADERS + "\n" + dep_block + cand_clean)

        r_comp = subprocess.run([gcc_bin, ref_c, "-o", ref_bin, "-lm"] + GCC_COMPAT_FLAGS, capture_output=True, text=True, timeout=15)
        c_comp = subprocess.run([gcc_bin, cand_c, "-o", cand_bin, "-lm"] + GCC_COMPAT_FLAGS, capture_output=True, text=True, timeout=15)

        ref_built = r_comp.returncode == 0
        cand_built = c_comp.returncode == 0

        if not (ref_built and cand_built):
            return {
                "testable": True,
                "ref_built": ref_built,
                "cand_built": cand_built,
                "matched": False if ref_built else None,
                "divergent": False,
                "crash_absence": bool(cand_built and silent_info["has_silent_guard"]),
                "exec_err_type": classify_gcc_error(c_comp.stderr) if not cand_built else "ref_compile_error",
                "silent_guard_info": silent_info,
                "cand_err": (c_comp.stderr or "")[:600],
            }

        matches = 0
        ref_crashed = False
        cand_survived_ref_crash = False
        for inp in probes:
            try:
                r_run = subprocess.run([ref_bin], input=inp, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                r_run = None
            try:
                c_run = subprocess.run([cand_bin], input=inp, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                c_run = None

            if r_run is None or r_run.returncode < 0:
                ref_crashed = True
                if c_run is not None and c_run.returncode >= 0:
                    cand_survived_ref_crash = True
            elif c_run is not None and r_run.returncode == c_run.returncode and r_run.stdout.strip() == c_run.stdout.strip():
                matches += 1

        all_matched = matches == len(probes)
        crash_absence = bool(cand_survived_ref_crash or (not all_matched and silent_info["has_silent_guard"]))
        return {
            "testable": True,
            "ref_built": True,
            "cand_built": True,
            "matched": all_matched,
            "match_ratio": round(matches / len(probes), 4),
            "divergent": not all_matched,
            "ref_crashed": ref_crashed,
            "crash_absence": crash_absence,
            "exec_err_type": "none" if all_matched else "semantic_logic_error",
            "silent_guard_info": silent_info,
        }
