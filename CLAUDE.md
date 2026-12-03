# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Repository Overview

This repository holds shared Markdown rule files and ships them as the Claude Code plugin `software-development-rules`. The repository is also its own marketplace, `agent-shared-rules`. Every change MUST follow the authoring rules below.

- `rules/` holds the rules. Each file carries `paths:` frontmatter, so a project can also link it into `.claude/rules/`.
- `skills/` holds the skills that load the rules: `design-api`, `model-data`, `review-against-rules` and `write-rule-file`. A skill MUST read rule files through `${CLAUDE_PLUGIN_ROOT}` and MUST NOT copy their content.
- `evals/` holds one or more eval cases per skill, plus a case that no skill should load.
- When you add or rename a rule file, update the tables and `paths:` of every skill that loads it, and add or update an eval case.

| Task | Command |
|------|---------|
| Validate the plugin | `claude plugin validate .` |
| Run every eval | `claude plugin eval .` |
| Run one eval once | `claude plugin eval . --case <case-name> --runs 1` |
| Install in another project | `/plugin marketplace add <repo>`, then `/plugin install software-development-rules@agent-shared-rules` |

# Rule File Authoring Rules

Every rule file and skill in this repository MUST follow the authoring rules, imported here:

@skills/write-rule-file/authoring_rules.md

# Folder Structure

Rule files live at `rules/<artefact>/<phase>/<topic>_rules.md`.

The first level under `rules/` names the type of artefact the rules apply to:

- `api`: Application Programming Interfaces
- `data`: Data models

The second level names the phase of the authoring process the rules apply to:

- `design`: Design and modelling principles
- `implementation`: Implementation guidelines, conventions and standards

Each phase folder has one `general_rules.md` and one file per technology, such as `openapi_rules.md` or `typespec_rules.md`. The data design technology files share their rule numbers.

# Precedence Between Files

- `rules/api/design/general_rules.md` is the root file. It defines MUST, SHOULD and MAY, and owns the rules on UUIDs, ISO 8601, naming suffixes, money and errors.
- Technology files apply a general file to one technology. The general file wins in any conflict.
- `rules/data/design/general_rules.md` defers to `rules/api/design/general_rules.md` for identifiers, dates and money.
- Implementation files implement the design files of the same artefact. Every design file wins over every implementation file. All data models are written in TypeSpec (`rules/data/implementation/general_rules.md`).
- When you change a rule owned by a general file, check every file that refers to it (Rule 13).