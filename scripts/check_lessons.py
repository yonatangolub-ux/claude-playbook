"""Fails when LESSONS.md outgrows what a Claude Code hook can load, or loses its links.

Counts characters, not bytes: a Hebrew letter is 2 bytes, so `wc -c` misleads.
Run from anywhere: python3 scripts/check_lessons.py
"""
import re
import sys
from pathlib import Path

MAX_CHARS = 6000
MAX_RULES = 15
END = "=== סוף LESSONS.md: הקובץ נטען עד הסוף ==="

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
text = (root / "LESSONS.md").read_text(encoding="utf-8")
errors = []

if len(text) > MAX_CHARS:
    errors.append(f"LESSONS.md: {len(text)} characters, the limit is {MAX_CHARS}. Move detail to lessons/.")
if text.rstrip().split("\n")[-1] != END:
    errors.append("LESSONS.md: the last line must be the end marker.")

section = re.search(r"^## הכללים\n(.*?)(?=^## )", text, re.M | re.S)
rules = re.findall(r"^\d+\. ", section.group(1), re.M) if section else []
if not 1 <= len(rules) <= MAX_RULES:
    errors.append(f"LESSONS.md: {len(rules)} rules, expected 1 to {MAX_RULES}.")

linked = set(re.findall(r"\]\((lessons/[^)]+)\)", text))
existing = {f"lessons/{p.name}" for p in (root / "lessons").glob("*.md")}
errors += [f"{f}: linked from LESSONS.md but missing." for f in sorted(linked - existing)]
errors += [f"{f}: not linked from LESSONS.md, so nobody will find it." for f in sorted(existing - linked)]

print(f"LESSONS.md: {len(text)}/{MAX_CHARS} characters, {len(rules)}/{MAX_RULES} rules, {len(existing)} detail files")
for e in errors:
    print("FAIL", e)
sys.exit(bool(errors))
