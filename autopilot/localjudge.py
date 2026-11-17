"""Compile head + body + tail on this machine and compare against expected outputs.

Used by `python run.py verify` (tests pulled live from Testpad) and by tools/local_test.py.
Needs `javac`/`java` for Java and `g++`/`gcc` for C/C++ on PATH.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

LANG_EXT = {"8": ".java", "77": ".cpp", "7": ".c"}


@dataclass
class JudgeResult:
    status: str  # OK | WRONG | COMPILE_ERROR | TIMEOUT | NO_TOOLCHAIN
    detail: str = ""
    passed: int = 0
    total: int = 0


def normalize(text: str) -> str:
    """Whitespace-tolerant comparison (Testpad ignores trailing spaces / blank lines)."""
    return "\n".join(line.rstrip() for line in text.strip().splitlines())


def toolchain_ok(lang: str) -> bool:
    need = {"8": ["javac", "java"], "77": ["g++"], "7": ["gcc"]}.get(lang, [])
    return bool(need) and all(shutil.which(t) for t in need)


def _java_main_class(code: str) -> tuple[str, str]:
    m = re.search(r"public\s+class\s+(\w+)", code)
    file_name = m.group(1) if m else "Main"
    bare = re.sub(r"//[^\n]*|/\*.*?\*/", "", code, flags=re.S)
    mains = [c for c in re.findall(r"\bclass\s+(\w+)", bare)
             if re.search(rf"\bclass\s+{c}\b[^{{]*{{(?:(?!\bclass\b).)*static\s+void\s+main", bare, re.S)]
    return file_name, (mains or [file_name])[0]


def build(lang: str, code: str, workdir: str) -> tuple[list[str] | None, str]:
    wd = Path(workdir)
    if lang == "8":
        file_name, main_class = _java_main_class(code)
        src = wd / f"{file_name}.java"
        src.write_text(code)
        r = subprocess.run(["javac", "-nowarn", "-encoding", "UTF-8", str(src)], capture_output=True, text=True)
        if r.returncode:
            return None, r.stderr[-3000:]
        return ["java", "-Xss64m", "-cp", workdir, main_class], ""
    src = wd / ("main.cpp" if lang == "77" else "main.c")
    src.write_text(code)
    exe = wd / "a.out"
    cc = ["g++", "-O2", "-std=gnu++17"] if lang == "77" else ["gcc", "-O2"]
    r = subprocess.run(cc + [str(src), "-o", str(exe), "-lm"], capture_output=True, text=True)
    if r.returncode:
        return None, r.stderr[-3000:]
    return [str(exe)], ""


def judge(lang: str, head: str, body: str, tail: str, tests: list[tuple[str, str]], timeout: float = 10.0) -> JudgeResult:
    if not toolchain_ok(lang):
        return JudgeResult("NO_TOOLCHAIN", f"compiler for language {lang} not found on PATH")
    code = f"{head}\n{body}\n{tail}"
    with tempfile.TemporaryDirectory() as wd:
        cmd, err = build(lang, code, wd)
        if cmd is None:
            return JudgeResult("COMPILE_ERROR", err, 0, len(tests))
        passed = 0
        first_fail = ""
        for i, (tin, tout) in enumerate(tests):
            try:
                r = subprocess.run(cmd, input=tin + "\n", capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                return JudgeResult("TIMEOUT", f"test {i} took longer than {timeout}s", passed, len(tests))
            if normalize(r.stdout) == normalize(tout):
                passed += 1
            elif not first_fail:
                first_fail = (f"test {i}\n--- input\n{tin[:400]}\n--- expected\n{tout[:400]}\n"
                              f"--- got\n{r.stdout[:400]}\n{r.stderr[-400:]}")
        status = "OK" if passed == len(tests) else "WRONG"
        return JudgeResult(status, first_fail, passed, len(tests))
