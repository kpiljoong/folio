#!/usr/bin/env python3
"""Check the folio skill: frontmatter, name, description length, word count."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
p = ROOT / "skills" / "folio" / "SKILL.md"
text = p.read_text(encoding="utf-8")
errors = []
m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
if not m:
    errors.append("SKILL.md: missing frontmatter")
else:
    if m.group(1) != "folio":
        errors.append("SKILL.md: name is not folio")
    if len(m.group(2)) > 1024:
        errors.append(f"SKILL.md: description is {len(m.group(2))} characters (max 1024)")
words = len(text.split())
if words > 2000:
    errors.append(f"SKILL.md: {words} words (max 2000)")
for ref in re.findall(r"`(references/[^`]+)`", text):
    if not (p.parent / ref).exists():
        errors.append(f"SKILL.md: {ref} does not exist")
for e in errors:
    print("error:", e)
print(f"folio: {words} words, {len(errors)} errors")
sys.exit(1 if errors else 0)
