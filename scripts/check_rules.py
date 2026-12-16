#!/usr/bin/env python3
"""Check the rule files, skills and evals of this plugin. Exit 1 on any error."""
import re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
errors = []

def err(path, msg):
    errors.append(f"{path.relative_to(root)}: {msg}")

rule_files = sorted((root / "rules").rglob("*.md"))
skills = sorted((root / "skills").glob("*/SKILL.md"))
all_md = rule_files + skills + [root / "CLAUDE.md", root / "README.md"]

# Rule headings per file: {"rules/x.md": {1, 2, ...}}
headings = {}
for f in rule_files:
    text = f.read_text()
    headings[str(f.relative_to(root))] = {int(n) for n in re.findall(r"^## Rule (\d+):", text, re.M)}
steps = {}
for f in rule_files:
    found = {int(n) for n in re.findall(r"^## Steps? (\d+)", f.read_text(), re.M)}
    if found:
        steps[str(f.relative_to(root))] = found

for f in rule_files:
    text = f.read_text()
    n = len(text.splitlines())
    if n > 500:
        err(f, f"{n} lines, over the 500-line limit (authoring Rule 7)")
    if not text.startswith("---\npaths:"):
        err(f, "missing `paths:` frontmatter (authoring Rule 9)")
    if not re.search(r"^## (Rule|Step) ", text, re.M) and "# Workflow" not in text:
        err(f, "no numbered rules or steps")

for f in all_md:
    text = f.read_text()
    # 1. Every referenced path exists.
    for p in set(re.findall(r"`((?:rules|skills)/[A-Za-z0-9_/.\-]+\.md)`", text)):
        if not (root / p).exists():
            err(f, f"refers to missing file {p}")
    for p in set(re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_/.\-]+\.md)", text)):
        if not (root / p).exists():
            err(f, f"refers to missing file {p}")
    # 2. `path` Rule N must exist in that file.
    for p, n in re.findall(r"`((?:rules)/[A-Za-z0-9_/.\-]+\.md)`,? (?:[A-Za-z ]{0,20})?Rule (\d+)", text):
        if p in headings and int(n) not in headings[p]:
            err(f, f"refers to {p} Rule {n}, which has no such heading")
    for p, n in re.findall(r"`(rules/[A-Za-z0-9_/.\-]+\.md)`,? Steps? (\d+)", text):
        if p in steps and int(n) not in steps[p]:
            err(f, f"refers to {p} Step {n}, which has no such heading")

# 2b. Short references must exist in the file they point to. A scope paragraph defines each
#     short form with its path, such as: "Container Rule n" refers to `rules/iac/design/container_rules.md`.
#     A reference with no prefix, such as "(Rule 6)", points to the file it is in.
NUMS = r"(\d+(?:(?:, | and | or | to )\d+)*)"

def check_numbers(f, label, target, nums):
    for n in re.findall(r"\d+", nums):
        if target in headings and int(n) not in headings[target]:
            err(f, f'"{label} {n}" points to {target}, which has no Rule {n}')

for f in rule_files:
    text = f.read_text()
    own = str(f.relative_to(root))
    # Hide code blocks and path references; check 2 covers the latter.
    work = re.sub(r"```.*?```", lambda m: " " * len(m.group()), text, flags=re.S)
    work = re.sub(r"`rules/[^`]+`,? (?:[A-Za-z ]{0,20})?(?:Rules?|Steps?) " + NUMS, lambda m: " " * len(m.group()), work)
    terms = {}
    for term, p in re.findall(r'"([A-Za-z ]+?) Rule n" (?:refers )?to (`rules/[^`]+`|this file)', text):
        terms[term] = own if p == "this file" else p.strip("`")
    for term in sorted(terms, key=len, reverse=True):
        pattern = rf"(?<![\w`]){re.escape(term)} Rules? {NUMS}"
        for m in re.finditer(pattern, work, re.I):
            check_numbers(f, f"{term} Rule", terms[term], m.group(1))
        work = re.sub(pattern, lambda m: " " * len(m.group()), work, flags=re.I)
    # What is left with no prefix word, or a lower-case connecting word, refers to this file.
    for m in re.finditer(r"(?:^|(?<=[\s(]))(?:(\S+) )?Rules? " + NUMS, work, re.M):
        prefix = m.group(1)
        if prefix is None or prefix.islower() and prefix not in {"general", "workflow", "authoring"}:
            check_numbers(f, "Rule", own, m.group(2))

# 3. Every skill has name, description and an eval that mentions it.
eval_text = " ".join(p.read_text() for p in (root / "evals").rglob("*.md"))
for s in skills:
    text = s.read_text()
    name = s.parent.name
    if not re.search(rf"^name: {re.escape(name)}$", text, re.M):
        err(s, "name does not match the folder")
    if "description:" not in text:
        err(s, "no description")
    if name not in eval_text:
        err(s, "no eval case mentions this skill")
    if f"`{name}`" not in (root / "CLAUDE.md").read_text():
        err(s, "not listed in CLAUDE.md")

# 4. Every eval case has a prompt and a grader.
for d in sorted(p for p in (root / "evals").iterdir() if p.is_dir() and p.name != "results"):
    if not (d / "prompt.md").exists():
        err(d / "prompt.md", "missing")
    if not list((d / "graders").glob("*.md")):
        err(d / "graders" / "x", "no graders")

# 5. No file under rules/ may use the nullable-property pattern the model forbids.
for f in rule_files:
    for i, line in enumerate(f.read_text().splitlines(), 1):
        if "nullable: true" in line and "MUST NOT" not in line:
            err(f, f"line {i} uses nullable: true")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(rule_files)} rule files, {len(skills)} skills")
