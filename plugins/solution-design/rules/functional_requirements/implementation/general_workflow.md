---
paths:
  - "**/*.feature"
  - "**/*.{mmd,mermaid}"
  - "**/*use-case*.md"
  - "**/.gplintrc"
applyTo: "**/*.feature,**/*.mmd,**/*.mermaid,**/*use-case*.md,**/.gplintrc"
---

# Functional Requirements Workflow

These rules set the steps that turn a use case into Gherkin features, Mermaid use case diagrams and generated HTML documentation. They apply when you write or change functional requirements. The design files win in any conflict: `rules/functional_requirements/design/general_rules.md`, `rules/functional_requirements/design/gherkin_rules.md` and `rules/functional_requirements/design/mermaid_usecase_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Gherkin Rule n" refers to `rules/functional_requirements/design/gherkin_rules.md`, and "Mermaid Rule n" to `rules/functional_requirements/design/mermaid_usecase_rules.md`.

## Rule 1: Take the documentation folders from the project

The project that uses this plugin MUST state its two documentation root folders in its `CLAUDE.md`, as below. If the section is missing, ask for the folders before you write a file. MUST NOT guess them.

```markdown
## Requirements documentation
- Source root: docs
- Generated root: site
```

Below, `<doc_src_root_folder>` is the source root and `<doc_generated_root_folder>` the generated root.

```text
<doc_src_root_folder>/requirements/functional/<context>/
  <capability>.feature        # Step 1
  actors.mmd                  # Step 2
  use-cases-<actor>.mmd       # Step 3, one per actor
<doc_generated_root_folder>/requirements/functional/
  <context>.html              # Step 6
  mermaid.min.js              # Step 6
```

## Rule 2: Never edit generated files

MUST NOT edit a file under `<doc_generated_root_folder>`. Change the source and generate again. CI MUST run Steps 4 to 6 and fail on any error.

# Workflow

## Step 1: Write the Gherkin features

Write one `.feature` file per business capability in the use case, as Gherkin Rule 1 requires. Update an existing feature instead of adding a second one for the same capability. List missing information as open questions (`rules/functional_requirements/design/general_rules.md` Rule 18).

## Step 2: Draw the actor diagram

Create or update `actors.mmd`. It MUST show every actor of the context and the generalizations between actors, and nothing else (Mermaid Rule 1).

## Step 3: Draw one use case diagram per actor

Create or update `use-cases-<actor>.mmd` for each actor that starts at least one use case, with the actor ID in `kebab-case`, such as `use-cases-business-customer.mmd` (Mermaid Rule 1). Delete the diagram of an actor that no longer starts a use case.

## Step 4: Lint the features and diagrams

- Lint every `.feature` file with gplint, using the `.gplintrc` under Commands.
- Parse every diagram with the pinned Mermaid library, and fail on any parse error: each `.mmd` and `.mermaid` file, and each `mermaid` code block in a `*use-case*.md` file (the files `rules/functional_requirements/design/mermaid_usecase_rules.md` covers).

## Step 5: Scan for secrets

Scan `<doc_src_root_folder>/requirements/functional` with gitleaks and fail on any finding. Requirements often quote example data, so check that none of it is a real key, password or personal record. Scan the dependencies of the tools with OSV-Scanner, and fail on a known vulnerability that has a fix.

## Step 6: Generate the HTML documentation

Generate one `<context>.html` per context, holding its actor diagram, its use case diagrams and its features. Convert features to Markdown with `@cucumber/gherkin-utils` through standard input only, because passing a file replaces the `.feature` file with a `.feature.md` file. Copy `mermaid.min.js` from the pinned `mermaid` package next to the pages, so the pages load no script from a content delivery network.

# Commands

Pin every tool to an exact version, because output changes between versions. Verified with gplint 2.6.2, `@cucumber/gherkin-utils` 13.0.0, mermaid 12.4.1, marked 18.4.0 and gitleaks 8.30.1.

```bash
npm install --save-exact gplint @cucumber/gherkin-utils mermaid jsdom marked
go install github.com/zricethezav/gitleaks/v8@v8.30.1
```

## Step 4: Lint

```json
{
  "no-unnamed-features": "error", "no-unnamed-scenarios": "error",
  "no-dupe-feature-names": "error", "no-dupe-scenario-names": ["error", "anywhere"],
  "no-files-without-scenarios": "error", "keywords-in-logical-order": "error",
  "max-keywords": ["error", { "when": 1 }],
  "scenario-size": ["error", { "steps-length": { "Background": 4, "Scenario": 7 } }],
  "file-name": ["error", { "style": "kebab-case" }],
  "required-tags": ["error", { "ignoreUntagged": false, "feature": ["/^@req-/"] }],
  "no-restricted-patterns": ["error", { "Global": ["\\b(click|clicks|button|page|field|URL)\\b"],
                                        "Scenario": ["^(Test \\d+|Happy path)$"] }]
}
```

```js
// scripts/parse-mermaid.mjs: node scripts/parse-mermaid.mjs <files>
import { JSDOM } from "jsdom"; import { readFileSync } from "node:fs";
const dom = new JSDOM(""); globalThis.window = dom.window; globalThis.document = dom.window.document;
const { default: mermaid } = await import("mermaid");
let failed = 0;
for (const f of process.argv.slice(2)) {
  const text = readFileSync(f, "utf8");  // a Markdown file holds diagrams in mermaid code blocks
  const diagrams = f.endsWith(".md") ? [...text.matchAll(/^```mermaid\n([\s\S]*?)^```/gm)].map((m) => m[1]) : [text];
  for (const d of diagrams) {
    try { await mermaid.parse(d); } catch (e) { failed++; console.error(f, e.message); }
  }
}
process.exit(failed ? 1 : 0);
```

```bash
npx gplint <doc_src_root_folder>/requirements/functional
shopt -s globstar nullglob
node scripts/parse-mermaid.mjs <doc_src_root_folder>/requirements/functional/*/*.{mmd,mermaid} \
  <doc_src_root_folder>/**/*use-case*.md
```

## Step 5: Scan

```bash
gitleaks dir <doc_src_root_folder>/requirements/functional --no-banner
osv-scanner scan source -r .
```

## Step 6: Generate HTML

````bash
src=<doc_src_root_folder>/requirements/functional; out=<doc_generated_root_folder>/requirements/functional
mkdir -p "$out" && cp node_modules/mermaid/dist/mermaid.min.js "$out/"
for ctx in "$src"/*/; do
  name=$(basename "$ctx")
  { echo "# $name"; for d in "$ctx"actors.mmd "$ctx"use-cases-*.mmd; do printf '\n```mermaid\n%s\n```\n' "$(cat "$d")"; done
    for f in "$ctx"*.feature; do echo; npx gherkin-utils format --to-syntax markdown < "$f"; done; } > "$out/$name.md"
  { echo "<!doctype html><meta charset=\"utf-8\"><title>$name</title><script src=\"mermaid.min.js\"></script>"
    npx marked -i "$out/$name.md"
    echo '<script>mermaid.run({ querySelector: "code.language-mermaid" });</script>'; } > "$out/$name.html"
  rm "$out/$name.md"
done
````
