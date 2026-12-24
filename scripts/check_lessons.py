"""Fails when a lessons file outgrows its limit, or a link in it breaks.

LESSONS.md is loaded in every session, lessons/*.md by topic, lessons/archive/ only
on demand, so the archive has no limit. Counts characters, not bytes: a Hebrew letter
is 2 bytes, so `wc -c` misleads.
Run from anywhere: python3 scripts/check_lessons.py
"""
import re
import sys
from pathlib import Path

MAX_CHARS = 6000
MAX_RULES = 15
MAX_TOPIC_CHARS = 6000
MAX_ELEMENTS = 12
END = "=== סוף LESSONS.md: הקובץ נטען עד הסוף ==="

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
text = (root / "LESSONS.md").read_text(encoding="utf-8")
topics = sorted((root / "lessons").glob("*.md"))
archive = sorted((root / "lessons" / "archive").glob("*.md"))
errors = []

if len(text) > MAX_CHARS:
    errors.append(f"LESSONS.md: {len(text)} characters, the limit is {MAX_CHARS}. Move detail to lessons/.")
if text.rstrip().split("\n")[-1] != END:
    errors.append("LESSONS.md: the last line must be the end marker.")

section = re.search(r"^## הכללים\n(.*?)(?=^## )", text, re.M | re.S)
rules = re.findall(r"^\d+\. ", section.group(1), re.M) if section else []
if not 1 <= len(rules) <= MAX_RULES:
    errors.append(f"LESSONS.md: {len(rules)} rules, expected 1 to {MAX_RULES}.")

linked = set(re.findall(r"\]\((lessons/[^)/]+\.md)\)", text))
existing = {f"lessons/{p.name}" for p in topics}
errors += [f"{f}: not linked from LESSONS.md, so nobody will find it." for f in sorted(existing - linked)]

print(f"LESSONS.md: {len(text)}/{MAX_CHARS} characters, {len(rules)}/{MAX_RULES} rules")
for p in topics:
    n = len(p.read_text(encoding="utf-8"))
    print(f"lessons/{p.name}: {n}/{MAX_TOPIC_CHARS} characters")
    if n > MAX_TOPIC_CHARS:
        errors.append(f"lessons/{p.name}: {n} characters, the limit is {MAX_TOPIC_CHARS}. "
                      "Merge lines or drop the weakest; its story stays in lessons/archive/.")

elements = root / "lessons" / "elements.md"
if elements.exists():
    blocks = re.split(r"^## ", elements.read_text(encoding="utf-8"), flags=re.M)[1:]
    print(f"elements: {len(blocks)}/{MAX_ELEMENTS}")
    if len(blocks) > MAX_ELEMENTS:
        errors.append(f"elements.md: {len(blocks)} elements, the limit is {MAX_ELEMENTS}.")
    for b in blocks:
        title = b.split("\n")[0]
        if "?" not in title:
            errors.append(f"elements.md: '{title}' must be a question.")
        if len(set(re.findall(r"\]\(archive/([^)]+)\)", b))) < 2:
            errors.append(f"elements.md: '{title}' needs sources from at least 2 topics.")

for p in [root / "LESSONS.md", *topics, *archive]:
    for link in re.findall(r"\]\(([^)#]+)\)", p.read_text(encoding="utf-8")):
        if "://" not in link and not (p.parent / link).exists():
            errors.append(f"{p.relative_to(root)}: broken link {link}")

for e in errors:
    print("FAIL", e)
sys.exit(bool(errors))
