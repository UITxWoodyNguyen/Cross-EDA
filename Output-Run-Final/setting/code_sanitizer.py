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


_SAFE_PREFIX_PATTERN = re.compile(
    r"^(?:int(?:8|16|32|64|ptr|max_t|least|fast)|uint(?:8|16|32|64|ptr|max_t|least|fast)|"
    r"internal|interface|integer|interval|init|input|index|info|"
    r"char_?ptr|charset|charmap|chars|floating|double_?val|void_?ptr|"
    r"short_?val|long_?val|boolean|bool_?val|return_?val|format|forward|"
    r"struct_|const_|static_)",
    re.IGNORECASE,
)

_COMPOUND_CTYPES = [
    ("staticvolatileint", "static volatile int"),
    ("unsignedlonglong", "unsigned long long"),
    ("unsignedshort", "unsigned short"),
    ("unsignedlong", "unsigned long"),
    ("unsignedchar", "unsigned char"),
    ("unsignedint", "unsigned int"),
    ("volatilelong", "volatile long"),
    ("volatileint", "volatile int"),
    ("intlonglong", "long long"),
    ("staticint", "static int"),
    ("longlong", "long long"),
    ("constchar", "const char"),
    ("constvoid", "const void"),
    ("constint", "const int"),
    ("signedint", "signed int"),
    ("signedlong", "signed long"),
]

_SINGLE_CTYPE_KWS = (
    "double",
    "float",
    "short",
    "size_t",
    "void",
    "char",
    "long",
    "bool",
    "int",
    "unsigned",
    "volatile",
    "const",
    "static",
)


def restore_compact_c_spacing(code: str) -> str:
    """Safely restore spacing in compact BPE-elided C output (e.g. SK2 Phase 2).

    Strict anti-regression guarantee: only splits statement/parameter-boundary glued
    keywords (never uses unanchored ``\\b(kw)([a-zA-Z0-9_])``) and preserves valid
    identifiers matching ``_SAFE_PREFIX_PATTERN`` (such as ``int32_t``, ``internal``,
    ``charset``, ``return_val``).
    """
    if not code:
        return ""
    text = code

    # 1. Expand glued multi-word C type clusters
    for compact, expanded in _COMPOUND_CTYPES:
        text = re.sub(
            rf"(?<![A-Za-z0-9_]){compact}(?=[A-Za-z_*)\s]|$)",
            lambda _m, exp=expanded: exp,
            text,
        )
        exp_esc = re.escape(expanded)
        text = re.sub(
            rf"(?<![A-Za-z0-9_]){exp_esc}([A-Za-z_]\w*)",
            rf"{expanded} \1",
            text,
        )

    # 2. Repair glued control-flow statements
    text = re.sub(r"(?<![A-Za-z0-9_])elseif(?=\s*\(|$)", "else if", text)
    text = re.sub(r"\breturn0\b", "return 0", text)
    text = re.sub(r"\breturn1\b", "return 1", text)
    text = re.sub(r"(?<![A-Za-z0-9_])return-(\d+)\b", r"return -\1", text)
    text = re.sub(r"\breturn\(", "return (", text)
    text = re.sub(
        r"(?<![A-Za-z0-9_])return([A-Za-z][A-Za-z0-9_]*)(?=\s*[;+*/%&|^<>=!?(\[-])",
        lambda m: m.group(0)
        if _SAFE_PREFIX_PATTERN.match("return" + m.group(1))
        else f"return {m.group(1)}",
        text,
    )
    text = re.sub(r"(?<![A-Za-z0-9_])goto([A-Za-z_][A-Za-z0-9_]*)\s*;", r"goto \1;", text)
    text = re.sub(r"(?<![A-Za-z0-9_])case((?:0x[0-9A-Fa-f]+|-?\d+))\s*:", r"case \1:", text)

    # 3. Split single C type keywords glued to identifiers strictly at decl/param/qualifier boundaries
    for kw in _SINGLE_CTYPE_KWS:
        pat = re.compile(
            rf"(^|[;{{}},(\n][ \t]*|\b(?:static|const|volatile|unsigned|signed|register|extern)[ \t]+)({re.escape(kw)})([A-Za-z_][A-Za-z0-9_]*)"
        )

        def _split_kw(m: re.Match, keyword: str = kw) -> str:
            full_tok = keyword + m.group(3)
            if _SAFE_PREFIX_PATTERN.match(full_tok):
                return m.group(0)
            return f"{m.group(1)}{keyword} {m.group(3)}"

        text = pat.sub(_split_kw, text)

    return text


def fix_param_shadowing(code: str, target_func_name: Optional[str] = None) -> str:
    """Prevent parameter collisions with target function name and local shadowed declarations."""
    if not code:
        return code
    if target_func_name:
        m = re.search(rf"\b{re.escape(target_func_name)}\s*\(([^)]*)\)", code)
        if m:
            params = m.group(1)
            if re.search(rf"\b{re.escape(target_func_name)}\b", params):
                new_params = re.sub(
                    rf"\b{re.escape(target_func_name)}\b",
                    f"{target_func_name}_param",
                    params,
                )
                code = code[: m.start(1)] + new_params + code[m.end(1) :]

    # Rename local variable declarations that shadow input parameters
    if "(" not in code or "{" not in code:
        return code
    first_paren = code.find("(")
    depth = 0
    close_paren = -1
    for i in range(first_paren, len(code)):
        if code[i] == "(":
            depth += 1
        elif code[i] == ")":
            depth -= 1
            if depth == 0:
                close_paren = i
                break
    if close_paren == -1:
        return code
    param_str = code[first_paren + 1 : close_paren].strip()
    if not param_str or param_str == "void":
        return code
    params = set()
    for p in param_str.split(","):
        p_clean = re.sub(r"\[.*?\]", "", p).strip()
        ids = re.findall(r"[A-Za-z_]\w*", p_clean)
        if ids:
            params.add(ids[-1])
    if not params:
        return code
    body_start = code.find("{", close_paren)
    if body_start == -1:
        return code
    sig_part = code[: body_start + 1]
    body_part = code[body_start + 1 :]
    type_decl_re = re.compile(
        r"^(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:long\s+long|long|short|int|char|float|double|bool|size_t|uint\d+_t|int\d+_t)\s*\*?\s*)"
        r"([A-Za-z_]\w*)(\s*(?:\[[^\]]*\])?\s*(?:=|;))",
        re.MULTILINE,
    )
    shadowed = {m.group(2) for m in type_decl_re.finditer(body_part) if m.group(2) in params}
    for var in shadowed:
        decl_match = re.search(
            rf"^(\s*(?:const\s+)?(?:unsigned\s+|signed\s+)?(?:long\s+long|long|short|int|char|float|double|bool|size_t|uint\d+_t|int\d+_t)\s*\*?\s*)\b{re.escape(var)}\b",
            body_part,
            flags=re.MULTILINE,
        )
        if decl_match:
            pos = decl_match.start()
            body_part = body_part[:pos] + re.sub(rf"\b{re.escape(var)}\b", f"{var}_local", body_part[pos:])
    return sig_part + body_part


def sanitize_c_code(
    code: str,
    target_func_name: Optional[str] = None,
    apply_compact_spacer: bool = True,
) -> str:
    """Sanitize LLM-generated C / pseudocode safely for GCC compilation and metrics."""
    if not code:
        return ""
    out = extract_code_block(code, prefer_last=True)
    # Remove stray C++ namespaces sometimes hallucinated by coding LLMs
    out = re.sub(r"::\s*", "_", out)
    # Rejoin split unsigned pairs cleanly
    out = re.sub(r"\bunsigned\s+(int|char|long|short)\b", r"unsigned \1", out)
    if apply_compact_spacer:
        out = restore_compact_c_spacing(out)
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


def detect_degenerate_loop(code: str) -> Dict[str, Any]:
    """Detect degenerate repetitive declaration/token/UTF-8 storms in AutoDecompiler outputs."""
    text = code or ""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    decl_line_re = re.compile(
        r"^(?:unsigned\s+|signed\s+|const\s+)*(?:long\s+long|long|int|short|char|float|double|void|struct\s+\w+|_?(?:BYTE|WORD|DWORD|QWORD))\s*\*?\s*[A-Za-z_]\w*(?:_\d+|\d+)\s*(?:;|=)",
        re.IGNORECASE,
    )
    max_decl_streak = 0
    cur_streak = 0
    for ln in lines:
        if decl_line_re.match(ln):
            cur_streak += 1
            if cur_streak > max_decl_streak:
                max_decl_streak = cur_streak
        else:
            cur_streak = 0

    comma_temp_cnt = len(re.findall(r",\s*(?:[A-Za-z_]+\d+|edx_\d+|ecx_\d+|v\d+_\d+|mem_0x[0-9a-fA-F]+)", text))

    line_counts: Dict[str, int] = {}
    for ln in lines:
        if len(ln) >= 12:
            line_counts[ln] = line_counts.get(ln, 0) + 1
    max_repeated_line = max(line_counts.values(), default=0)

    non_ascii_cnt = sum(1 for ch in text if ord(ch) > 127)
    utf8_garbage = non_ascii_cnt > 20

    is_degenerate = bool(
        max_decl_streak >= 25
        or comma_temp_cnt >= 25
        or max_repeated_line >= 12
        or utf8_garbage
    )
    return {
        "is_degenerate_loop": is_degenerate,
        "repeated_decl_streak": max_decl_streak,
        "comma_temp_cnt": comma_temp_cnt,
        "repeated_line_count": max_repeated_line,
        "non_ascii_cnt": non_ascii_cnt,
        "utf8_garbage": utf8_garbage,
    }


def detect_decompiler_artifacts(pcode: str, lifter_backend: str = "") -> Dict[str, Any]:
    """Audit lifted pseudocode for decompiler failures and anti-decompilation artifacts.

    Strips synthetic Tigress annotation pragmas before checking ``__asm`` so
    source-level C outputs are not misclassified as broken binary decompiles.
    """
    text = (pcode or "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.strip().startswith("//")]
    loc = len(lines)

    angr_failed = (lifter_backend == "angr_failed") or ("/* ANGR_DECOMPILE_FAILED */" in text)
    body_stub = bool(re.search(r"\{\s*;?\s*\}\s*$", text))
    is_empty_or_stub = (loc <= 2) or body_stub or angr_failed
    has_jumpout = "JUMPOUT(" in text
    non_annot = re.sub(r'__asm__\s*(?:volatile\s*)?\(\s*"##_ANNOTATION_[^"]*"\s*:\s*\)\s*;?', "", text)
    has_inline_asm = ("__asm" in non_annot) or ("MEMORY[" in non_annot)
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

    if lifter_backend in {"tigress_compiled", "synthetic_c_obf"}:
        decompiler_broken_flag = False
    else:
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
        "func_dep": str(raw_rec.get("func_dep") or ""),
        "test_code": str(raw_rec.get("test_code") or raw_rec.get("test") or ""),
        "data_origin": str(raw_rec.get("data_origin") or "zenodo_official"),
        "asm_origin": str(raw_rec.get("asm_origin") or ("dataset_asm" if str(raw_rec.get("asm") or raw_rec.get("ida_asm") or "").strip() else "")),
        "lifter_backend": str(raw_rec.get("lifter_backend") or "ida_zenodo"),
        "source_file": os.path.basename(source_path) if source_path else "",
    }
