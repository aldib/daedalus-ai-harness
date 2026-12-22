---
name: design-architecture
description: Apply the shared architecture rules when you design, document or change a software architecture, such as C4 diagrams, a FINOS CALM architecture or pattern, or an Architecture Decision Record (ADR). Use for systems, containers, components, relationships, deployment views and architecture decisions.
paths:
  - "**/*.architecture.json"
  - "**/*.pattern.json"
  - "**/decisions/*.md"
  - "**/adr/*.md"
  - "**/.adr-dir"
---

# Design an architecture

This skill applies the rules in the plugin's `rules/architecture/design/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

1. Read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`. It defines MUST, SHOULD and MAY, and wins over every other file.
2. Read `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/general_rules.md`. It wins over the other architecture files.
3. Read the file for each thing you write:

| You write | Rule file |
|-----------|-----------|
| A CALM architecture or pattern (`*.architecture.json`, `*.pattern.json`) | `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/calm_rules.md` |
| An architecture decision | `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/adr_rules.md` |

4. Read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md` when the architecture carries commands, queries or events, because `rules/architecture/design/general_rules.md` Rule 17 depends on it.

## Step 2: Apply the rules

Write the model as a CALM architecture document unless the user names another tool. When a change is an important decision as `rules/architecture/design/general_rules.md` Rule 14 defines it, write an ADR for it in the same change.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. If you can run `calm validate -a <system>.architecture.json --strict`, run it and fix every error and warning. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
