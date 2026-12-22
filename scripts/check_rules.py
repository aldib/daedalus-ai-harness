#!/usr/bin/env python3
"""Check the rule files, skills and evals of every plugin in this marketplace. Exit 1 on any error.

A reference to a file in the same plugin is written as a path from the plugin root, such as
`rules/api/design/general_rules.md`. A reference to a file in another plugin is prefixed with
the plugin's name, such as `solution-design:rules/api/design/general_rules.md`.
"""
import json, re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
plugins_dir = root / "plugins"
plugins = sorted(d.name for d in plugins_dir.iterdir() if (d / ".claude-plugin" / "plugin.json").exists())
errors = []

# Files that every plugin needing them holds as an identical copy, because a plugin can read only its own files.
# Each entry lists the paths one shared file has in the plugins that hold it.
SHARED = [["rules/general_rules.md"], ["rules/iac/design/general_rules.md", "rules/automation/design/general_rules.md"]]

def expand(glob):
    """Expand {a,b} alternatives, because GitHub Copilot's applyTo has no braces."""
    m = re.search(r"\{([^{}]*)\}", glob)
    if not m:
        return [glob]
    return [g for alt in m.group(1).split(",") for g in expand(glob[:m.start()] + alt + glob[m.end():])]

def err(path, msg):
    errors.append(f"{path.relative_to(root)}: {msg}")

PLUGIN = "(?:(" + "|".join(map(re.escape, plugins)) + "):)?"
REF = PLUGIN + r"((?:rules|skills)/[A-Za-z0-9_/.\-]+\.md)"

def resolve(own, prefix, path):
    """Return the (plugin, path) a reference points to."""
    return (prefix or own, path)

rule_files = {pl: sorted((plugins_dir / pl / "rules").rglob("*.md")) for pl in plugins}
skills = {pl: sorted((plugins_dir / pl / "skills").glob("*/SKILL.md")) for pl in plugins}

# Rule and step headings per file: {(plugin, "rules/x.md"): {1, 2, ...}}
headings, steps = {}, {}
for pl in plugins:
    for f in rule_files[pl]:
        text = f.read_text()
        key = (pl, str(f.relative_to(plugins_dir / pl)))
        headings[key] = {int(n) for n in re.findall(r"^## Rule (\d+):", text, re.M)}
        found = {int(n) for n in re.findall(r"^## Steps? (\d+)", text, re.M)}
        if found:
            steps[key] = found

NUMS = r"(\d+(?:(?:, | and | or | to )\d+)*)"

def check_numbers(f, label, target, nums):
    for n in re.findall(r"\d+", nums):
        if target in headings and int(n) not in headings[target]:
            err(f, f'"{label} {n}" points to {target[0]}:{target[1]}, which has no Rule {n}')

for pl in plugins:
    proot = plugins_dir / pl
    for f in rule_files[pl]:
        text = f.read_text()
        n = len(text.splitlines())
        if n > 500:
            err(f, f"{n} lines, over the 500-line limit (authoring Rule 7)")
        if not text.startswith("---\npaths:"):
            err(f, "missing `paths:` frontmatter (authoring Rule 9)")
        else:
            fm = text.split("---", 2)[1]
            globs = re.findall(r'^  - "([^"]+)"', fm, re.M)
            m = re.search(r'^applyTo: "([^"]*)"$', fm, re.M)
            if not m:
                err(f, "missing `applyTo:` frontmatter for GitHub Copilot")
            elif m.group(1).split(",") != [g for x in globs for g in expand(x)]:
                err(f, "`applyTo:` does not match `paths:`; run scripts/sync_apply_to.py")
        if not re.search(r"^## (Rule|Step) ", text, re.M) and "# Workflow" not in text:
            err(f, "no numbered rules or steps")
        for i, line in enumerate(text.splitlines(), 1):
            if "nullable: true" in line and "MUST NOT" not in line:
                err(f, f"line {i} uses nullable: true")

    for f in rule_files[pl] + list(proot.glob("skills/**/*.md")):
        text = f.read_text()
        # 1. Every referenced path exists, in this plugin or in the named one.
        for prefix, p in set(re.findall("`" + REF + "`", text)) | set(re.findall(r"(?<![\w/.-])" + PLUGIN + r"(rules/[a-z_/]+\.md)(?=\s+Rule)", text)):
            target = resolve(pl, prefix, p)
            if not (plugins_dir / target[0] / target[1]).exists():
                hint = "" if prefix else " (prefix a file in another plugin with `<plugin>:`)"
                err(f, f"refers to missing file {target[0]}:{target[1]}{hint}")
        # A skill names files by paths relative to itself, which Claude Code and GitHub Copilot both resolve.
        if f.name == "SKILL.md" and "${CLAUDE_PLUGIN_ROOT}" in text:
            err(f, "uses ${CLAUDE_PLUGIN_ROOT}; use a path relative to the file, such as ../../rules/general_rules.md")
        for p in set(re.findall(r"`((?:\.\./)+[A-Za-z0-9_/.\-]+\.md)`", text)) if f.name == "SKILL.md" else ():
            if not (f.parent / p).resolve().exists():
                err(f, f"refers to missing file {p}")
        # 2. `path` Rule N must exist in that file.
        for prefix, p, n in re.findall(r"`?" + PLUGIN + r"(rules/[A-Za-z0-9_/.\-]+\.md)`?,? (?:[A-Za-z ]{0,20})?Rule (\d+)", text):
            target = resolve(pl, prefix, p)
            if target in headings and int(n) not in headings[target]:
                err(f, f"refers to {target[0]}:{p} Rule {n}, which has no such heading")
        for prefix, p, n in re.findall(r"`" + PLUGIN + r"(rules/[A-Za-z0-9_/.\-]+\.md)`,? Steps? (\d+)", text):
            target = resolve(pl, prefix, p)
            if target in steps and int(n) not in steps[target]:
                err(f, f"refers to {target[0]}:{p} Step {n}, which has no such heading")

    # 2b. Short references must exist in the file they point to. A scope paragraph defines each
    #     short form with its path, such as: "Container Rule n" refers to `rules/iac/design/container_rules.md`.
    #     A reference with no prefix, such as "(Rule 6)", points to the file it is in.
    for f in rule_files[pl]:
        text = f.read_text()
        own = (pl, str(f.relative_to(proot)))
        work = re.sub(r"```.*?```", lambda m: " " * len(m.group()), text, flags=re.S)
        work = re.sub(r"`" + PLUGIN + r"rules/[^`]+`,? (?:[A-Za-z ]{0,20})?(?:Rules?|Steps?) " + NUMS, lambda m: " " * len(m.group()), work)
        terms = {}
        for term, prefix, p, this in re.findall(r'"([A-Za-z ]+?) Rule n" (?:refers )?to (?:`' + PLUGIN + r'(rules/[^`]+)`|(this file))', text):
            terms[term] = own if this else resolve(pl, prefix, p)
        for term in sorted(terms, key=len, reverse=True):
            pattern = rf"(?<![\w`]){re.escape(term)} Rules? {NUMS}"
            for m in re.finditer(pattern, work, re.I):
                check_numbers(f, f"{term} Rule", terms[term], m.group(1))
            work = re.sub(pattern, lambda m: " " * len(m.group()), work, flags=re.I)
        for m in re.finditer(r"(?:^|(?<=[\s(]))(?:(\S+) )?Rules? " + NUMS, work, re.M):
            prefix = m.group(1)
            if prefix is None or prefix.islower() and prefix not in {"general", "workflow", "authoring"}:
                check_numbers(f, "Rule", own, m.group(2))

    # 3. Every skill has name, description, an eval in its plugin that mentions it, and a line in CLAUDE.md.
    eval_text = " ".join(p.read_text() for p in (proot / "evals").rglob("*.md") if "results" not in p.parts)
    for s in skills[pl]:
        text = s.read_text()
        name = s.parent.name
        if not re.search(rf"^name: {re.escape(name)}$", text, re.M):
            err(s, "name does not match the folder")
        if "description:" not in text:
            err(s, "no description")
        if name not in eval_text:
            err(s, "no eval case in this plugin mentions this skill")
        if f"`{name}`" not in (root / "CLAUDE.md").read_text():
            err(s, "not listed in CLAUDE.md")
    if not skills[pl]:
        err(proot / ".claude-plugin" / "plugin.json", "plugin has no skill")

    # 4. Every eval case has a prompt and a grader.
    evals = proot / "evals"
    for d in sorted(p for p in evals.iterdir() if p.is_dir() and p.name != "results") if evals.exists() else []:
        if not (d / "prompt.md").exists():
            err(d / "prompt.md", "missing")
        if not list((d / "graders").glob("*.md")):
            err(d / "graders" / "x", "no graders")

# 5. Shared files are identical in every plugin that holds them.
for paths in SHARED:
    copies = [plugins_dir / pl / sp for pl in plugins for sp in paths if (plugins_dir / pl / sp).exists()]
    for c in copies[1:]:
        if c.read_text() != copies[0].read_text():
            err(c, f"differs from {copies[0].relative_to(root)}; shared files must stay identical")

# 6. The marketplace lists every plugin, and the root files point to files that exist.
listed = {p["source"] for p in json.loads((root / ".claude-plugin" / "marketplace.json").read_text())["plugins"]}
for pl in plugins:
    if f"./plugins/{pl}" not in listed:
        err(root / ".claude-plugin" / "marketplace.json", f"does not list plugins/{pl}")
for f in [root / "CLAUDE.md", root / "README.md", root / "AGENTS.md"]:
    for p in set(re.findall(r"`(plugins/[A-Za-z0-9_/.\-]+\.md)`", f.read_text())) | set(re.findall(r"@(plugins/[A-Za-z0-9_/.\-]+\.md)", f.read_text())):
        if not (root / p).exists():
            err(f, f"refers to missing file {p}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {len(plugins)} plugins, {sum(map(len, rule_files.values()))} rule files, {sum(map(len, skills.values()))} skills")
