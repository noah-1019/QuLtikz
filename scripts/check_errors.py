#!/usr/bin/env python3
"""Expected-failure tests for QuLtikz (qultikz.sty).

Usage:  python3 scripts/check_errors.py [build_dir]     (normally via `make check-errors`)

Every tests/errors/<name>.tex must FAIL to compile, and the first TeX error in its log
must contain the text of the file's `% expect: ...` header line. The files are built in
build_dir/errors/ with max_print_line=10000 so that long error messages are not wrapped.
The LaTeX engine comes from $LATEX (default pdflatex), like the Makefile.

Exit status 0 means every file failed with its expected message.
"""
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build").resolve() / "errors"
LATEX = os.environ.get("LATEX", "pdflatex")


def first_error(log):
    lines = log.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("! "):
            # a \PackageError message may continue on the next lines until a blank line
            msg = [line[2:]]
            for more in lines[i + 1:i + 4]:
                if not more.strip() or more.startswith(("See ", "Type ", "l.")):
                    break
                msg.append(more.strip())
            return " ".join(msg)
    return None


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, max_print_line="10000",
               TEXINPUTS=f"{ROOT}{os.pathsep}{os.environ.get('TEXINPUTS', '')}")
    failures = 0
    tests = sorted((ROOT / "tests" / "errors").glob("*.tex"))
    if not tests:
        print("FAIL  no tests in tests/errors/")
        return 1
    for tex in tests:
        m = re.search(r"^% expect: (.+)$", tex.read_text(), re.M)
        if not m:
            print(f"FAIL  {tex.name}: no '% expect:' header")
            failures += 1
            continue
        expect = m.group(1).strip()
        proc = subprocess.run(
            [LATEX, "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={BUILD}", str(tex)],
            cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log = (BUILD / tex.with_suffix(".log").name).read_text(errors="replace")
        err = first_error(log)
        if proc.returncode == 0:
            print(f"FAIL  {tex.name}: compiled without error (expected: {expect})")
            failures += 1
        elif err is None or expect not in err:
            print(f"FAIL  {tex.name}: first error was\n        {err}\n      expected\n        {expect}")
            failures += 1
        else:
            print(f"ok    {tex.name}: {err}")
    print(f"== {failures} failure(s) in {len(tests)} expected-failure test(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
