#!/usr/bin/env python3
"""Write each rule file's `applyTo:` frontmatter from its `paths:` list.

Claude Code reads `paths:`, and GitHub Copilot reads `applyTo:`, a comma-separated list of globs
without {a,b} alternatives. Run this after you change `paths:` in any rule file.
"""
import re, pathlib

root = pathlib.Path(__file__).resolve().parent.parent

def expand(glob):
    m = re.search(r"\{([^{}]*)\}", glob)
    if not m:
        return [glob]
    return [g for alt in m.group(1).split(",") for g in expand(glob[:m.start()] + alt + glob[m.end():])]

for f in sorted((root / "plugins").glob("*/rules/**/*.md")):
    text = f.read_text()
    if not text.startswith("---\npaths:"):
        continue
    _, fm, body = text.split("---", 2)
    globs = re.findall(r'^  - "([^"]+)"', fm, re.M)
    fm = re.sub(r'^applyTo: .*\n', "", fm, flags=re.M)
    fm = fm.rstrip("\n") + '\napplyTo: "' + ",".join(g for x in globs for g in expand(x)) + '"\n'
    new = "---" + fm + "---" + body
    if new != text:
        f.write_text(new)
        print("updated", f.relative_to(root))
