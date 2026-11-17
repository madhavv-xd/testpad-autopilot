"""Offline check of bank solutions against fixture files (for maintainers).

Fixture format (one or more per file):
    @@@ <question_id> <lang>        lang: 8 = Java, 77 = C++, 7 = C
    @@HEAD
    ...
    @@TAIL
    ...
    @@IN
    ...
    @@OUT
    ...                              (@@IN/@@OUT pairs repeat)

`{{name}}` inside a fixture expands to <fixture_dir>/../tpl/name.txt.
For checking against the real (hidden) tests, use `python run.py verify` instead.

Usage: python tools/local_test.py FIXTURE_DIR [question_id ...]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from autopilot.localjudge import LANG_EXT, judge  # noqa: E402

BANK = ROOT / "bank" / "coding"


def parse_fixtures(text):
    out = []
    for block in re.split(r"^@@@ ", text, flags=re.M)[1:]:
        header, _, rest = block.partition("\n")
        qid, lang = header.split()[:2]
        parts = re.split(r"^@@(HEAD|TAIL|IN|OUT)\n?", rest, flags=re.M)
        fx = {"id": qid, "lang": lang, "head": "", "tail": "", "tests": []}
        cur_in = None
        for tag, body in zip(parts[1::2], parts[2::2]):
            body = body[:-1] if body.endswith("\n") else body
            if tag == "HEAD":
                fx["head"] = body
            elif tag == "TAIL":
                fx["tail"] = body
            elif tag == "IN":
                cur_in = body
            else:
                fx["tests"].append((cur_in, body))
        out.append(fx)
    return out


def main():
    fdir = Path(sys.argv[1])
    only = set(sys.argv[2:])
    tpl = fdir.parent / "tpl"
    fixtures = []
    for f in sorted(fdir.glob("*.txt")):
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: (tpl / f"{m.group(1)}.txt").read_text().rstrip("\n"), f.read_text())
        fixtures += parse_fixtures(text)
    ok = bad = 0
    for fx in fixtures:
        if only and fx["id"] not in only:
            continue
        sol = BANK / f"{fx['id']}{LANG_EXT[fx['lang']]}"
        if not sol.exists():
            print(f"MISSING        {fx['id']}")
            bad += 1
            continue
        res = judge(fx["lang"], fx["head"], sol.read_text(), fx["tail"], fx["tests"])
        print(f"{res.status:14} {fx['id']} ({res.passed}/{res.total})")
        if res.status == "OK":
            ok += 1
        else:
            bad += 1
            print(res.detail)
    print(f"\n{ok} passed, {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
