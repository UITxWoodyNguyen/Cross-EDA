"""Safe BPE sanitization, decompiler artifact auditing, silent-patch detection,
and unified BinDeObfBench schema normalization.
"""

from __future__ import annotations

import hashlib
import os
import re
from typing import Any, Dict, List, Optional


def decode_bpe_artifacts(text: str) -> str:
    """Safely decode raw byte-level BPE markers (Ġ, Ċ, ĉ) without keyword regex splitting.

    Avoids destructive regexes such as ``\\b(kw)([a-zA-Z0-9_])`` that corrupt valid
    identifiers like ``int32_t``, ``internal``, ``charset``, and ``return_val``.
    """
    if not text:
        return ""
    cleaned = text.replace("Ġ", " ").replace("Ċ", "\n").replace("ĉ", "\t")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    return cleaned


def extract_code_block(text: str, prefer_last: bool = True) -> str:
    """Extract code from markdown fenced blocks with clean fallback to raw decoded text."""
    if not text:
        return ""
    cleaned = decode_bpe_artifacts(text).strip()
    matches = re.findall(r"```(?:[a-zA-Z0-9_+-]*)\n?(.*?)```", cleaned, flags=re.DOTALL)
    if matches:
        chosen = matches[-1] if prefer_last else matches[0]
        return chosen.strip()
    cleaned = re.sub(r"^```[a-zA-Z0-9_+-]*\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def balance_braces(code: str) -> str:
    """Append missing closing braces if truncated generation left open scopes."""
    if not code:
        return ""
    open_cnt = code.count("{")
    close_cnt = code.count("}")
    if open_cnt > close_cnt:
        code = code + ("\n}" * (open_cnt - close_cnt))
    return code


def fix_param_shadowing(code: str, target_func_name: str) -> str:
    """Prevent parameter identifiers from colliding with renamed target function."""
    if not code or not target_func_name:
        return code
    m = re.search(rf"\b{re.escape(target_func_name)}\s*\(([^)]*)\)", code)
    if not m:
        return code
    params = m.group(1)
    if re.search(rf"\b{re.escape(target_func_name)}\b", params):
        new_params = re.sub(
            rf"\b{re.escape(target_func_name)}\b",
            f"{target_func_name}_param",
            params,
        )
        code = code[: m.start(1)] + new_params + code[m.end(1) :]
    return code


def sanitize_c_code(code: str, target_func_name: Optional[str] = None) -> str:
    """Sanitize LLM-generated C / pseudocode safely for GCC compilation and metrics."""
    if not code:
        return ""
    out = extract_code_block(code, prefer_last=True)
    # Remove stray C++ namespaces sometimes hallucinated by coding LLMs
    out = re.sub(r"::\s*", "_", out)
    # Rejoin a narrow allowlist of keywords split by BPE spacing errors without breaking identifiers
    out = re.sub(r"\bunsigned\s+(int|char|long|short)\b", r"unsigned \1", out)
    if target_func_name:
        sig = re.search(
            r"^\s*(?:static\s+|inline\s+|extern\s+)*(?:const\s+)?[a-zA-Z_][\w\s\*]*?\b([a-zA-Z_]\w*)\s*\(",
            out,
            flags=re.MULTILINE,
        )
        if sig and sig.group(1) not in {"if", "for", "while", "switch", "return", "sizeof", target_func_name}:
            old_name = sig.group(1)
            out = re.sub(rf"\b{re.escape(old_name)}\b", target_func_name, out, count=1)
        out = fix_param_shadowing(out, target_func_name)
    out = balance_braces(out)
    return out.strip()


def detect_decompiler_artifacts(pcode: str) -> Dict[str, Any]:
    """Audit IDA/Hex-Rays pseudocode for lifting failures and anti-decompilation artifacts.

    Used to quantify Survivorship Bias (Task 6) and separate Decompiler Lifting failures
    from LLM Reasoning failures (Task 7).
    """
    text = (pcode or "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("//")]
    loc = len(lines)

    body_stub = bool(re.search(r"\{\s*;?\s*\}\s*$", text))
    is_empty_or_stub = (loc <= 2) or body_stub
    has_jumpout = "JUMPOUT(" in text
    has_inline_asm = ("__asm" in text) or ("MEMORY[" in text)
    has_stack_failure = any(
        tok in text
        for tok in (
            "BADSPACEBASE",
            "positive sp value",
            "call analysis failed",
            "stack frame",
            "__usercall",
            "__spoils",
            "__unaligned",
        )
    )
    switch_count = len(re.findall(r"\bswitch\s*\(", text))
    goto_count = len(re.findall(r"\bgoto\b", text))
    is_flattened_like = (switch_count >= 1 and goto_count >= 3) or (goto_count >= 6)

    decompiler_broken_flag = bool(
        is_empty_or_stub or has_jumpout or has_inline_asm or has_stack_failure
    )

    return {
        "loc": loc,
        "is_empty_or_stub": is_empty_or_stub,
        "has_jumpout": has_jumpout,
        "has_inline_asm": has_inline_asm,
        "has_stack_failure": has_stack_failure,
        "switch_count": switch_count,
        "goto_count": goto_count,
        "is_flattened_like": is_flattened_like,
        "decompiler_broken_flag": decompiler_broken_flag,
    }


def detect_silent_patch_or_guard(ref_code: str, gen_code: str) -> Dict[str, Any]:
    """Heuristic detector for Crash Absence / Silent Patching introduced by LLMs.

    Checks whether the candidate code injects extra defensive null/bounds/zero-divisor
    checks that were not present in reference code, which can mask crashes and create a
    false positive in Build Rate / Measurement Paradox evaluation.
    """
    ref = ref_code or ""
    gen = gen_code or ""

    guard_patterns = {
        "null_guard": r"if\s*\(\s*(?:!\s*[a-zA-Z_]\w*|[a-zA-Z_]\w*\s*==\s*(?:NULL|0))\s*\)\s*(?:return|break|continue)",
        "bounds_guard": r"if\s*\([^)]*(?:<=\s*0|<\s*0|>=\s*[a-zA-Z_]\w*|>\s*[a-zA-Z_]\w*)[^)]*\)\s*(?:return|exit)",
        "assert_removed": r"\bassert\s*\(",
    }
    ref_null = len(re.findall(guard_patterns["null_guard"], ref))
    gen_null = len(re.findall(guard_patterns["null_guard"], gen))
    ref_bnd = len(re.findall(guard_patterns["bounds_guard"], ref))
    gen_bnd = len(re.findall(guard_patterns["bounds_guard"], gen))

    extra_null_guards = max(0, gen_null - ref_null)
    extra_bounds_guards = max(0, gen_bnd - ref_bnd)
    has_silent_guard = (extra_null_guards + extra_bounds_guards) > 0

    return {
        "has_silent_guard": has_silent_guard,
        "extra_null_guards": extra_null_guards,
        "extra_bounds_guards": extra_bounds_guards,
    }


def normalize_obf_name(obf_type: str, level: str = "") -> str:
    """Normalize known schema drifts such as ``Movobf`` -> ``ImmMove``."""
    raw = (obf_type or "").strip()
    if raw.lower() == "movobf":
        return "ImmMove"
    if not raw and level:
        return level
    return raw or "UNKNOWN"


def normalize_record_schema(raw_rec: Dict[str, Any], source_path: str = "") -> Dict[str, Any]:
    """Normalize Exp1-4 (15-key), Exp5 Malware (7-key), and IDA intermediate JSON schemas."""
    path_lower = source_path.replace("\\", "/").lower()

    file_id = str(raw_rec.get("file") or raw_rec.get("file_name") or "")
    if not file_id and raw_rec.get("src_path"):
        file_id = os.path.splitext(os.path.basename(str(raw_rec["src_path"])))[0]

    func_name = str(raw_rec.get("function_name") or raw_rec.get("func_name") or "unknown_func")
    unstripped_name = str(raw_rec.get("unstripped_function_name") or raw_rec.get("func_name_ori") or func_name)

    arch = str(raw_rec.get("architecture") or "")
    opt = str(raw_rec.get("optimization") or raw_rec.get("opt") or "")
    level = str(raw_rec.get("level") or "")
    obf_type = normalize_obf_name(str(raw_rec.get("obfuscation_type") or ""), level=level)

    # Infer missing metadata from path if reading Exp5 or raw IDA dumps
    if not opt:
        m_opt = re.search(r"\b(O[0-3])\b", source_path)
        opt = m_opt.group(1) if m_opt else "O0"
    if not arch:
        m_arch = re.search(r"\b(x64|x86|arm|mips)\b", path_lower)
        arch = m_arch.group(1) if m_arch else "x64"

    if "exp5" in path_lower or "malware" in path_lower or "obfuscated_function_addr" in raw_rec:
        dataset_group = "Malware"
    elif "exp2" in path_lower or re.match(r"^level[1-6]$", level.lower()) or re.match(r"^level[1-6]$", obf_type.lower()):
        dataset_group = "MultiLevel"
    elif "exp3" in path_lower or arch in {"x86", "arm", "mips"} or opt in {"O1", "O2", "O3"}:
        dataset_group = "CrossISA"
    else:
        dataset_group = "SingleObf"

    pseudo_clean = str(raw_rec.get("pseudo_code") or raw_rec.get("unobfuscated_pseudo_code") or "")
    obf_pseudo = str(
        raw_rec.get("obfuscated_pseudo_code")
        or raw_rec.get("function_code")
        or raw_rec.get("pseudocode")
        or ""
    )
    unstripped_obf = str(raw_rec.get("unstripped_obfuscated_pseudo_code") or "")
    source_code = str(raw_rec.get("source_code") or raw_rec.get("func") or "")
    deobf_code = str(raw_rec.get("deobfuscated_pseudo_code") or "")

    seed_str = f"{dataset_group}|{file_id}|{func_name}|{raw_rec.get('function_addr', '')}|{arch}|{opt}|{level}|{obf_type}|{hashlib.md5(obf_pseudo.encode('utf-8', errors='ignore')).hexdigest()[:8]}"
    sample_id = hashlib.sha1(seed_str.encode("utf-8")).hexdigest()[:16]

    return {
        "sample_id": sample_id,
        "dataset_group": dataset_group,
        "file": file_id,
        "function_name": func_name,
        "unstripped_function_name": unstripped_name,
        "function_addr": raw_rec.get("function_addr"),
        "architecture": arch,
        "optimization": opt,
        "level": level or ("Level1" if obf_type != "UNKNOWN" else ""),
        "obfuscation_type": obf_type,
        "source_code": source_code,
        "pseudo_code": pseudo_clean,
        "obfuscated_pseudo_code": obf_pseudo,
        "unstripped_obfuscated_pseudo_code": unstripped_obf,
        "deobfuscated_pseudo_code": deobf_code,
        "asm": str(raw_rec.get("asm") or raw_rec.get("ida_asm") or ""),
        "source_file": os.path.basename(source_path) if source_path else "",
    }
