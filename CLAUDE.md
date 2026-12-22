# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Repository Overview

This repository holds shared Markdown rule files and ships them as the Claude Code plugin `software-development-rules`. The repository is also its own marketplace, `agent-shared-rules`. Every change MUST follow the authoring rules below.

- `rules/` holds the rules. Each file carries `paths:` frontmatter, so a project can also link it into `.claude/rules/`.
- `skills/` holds the skills that load the rules: `design-api`, `implement-api`, `model-data`, `design-architecture`, `write-requirements`, `write-iac`, `review-against-rules` and `write-rule-file`. A skill MUST read rule files through `${CLAUDE_PLUGIN_ROOT}` and MUST NOT copy their content.
- `evals/` holds one or more eval cases per skill, plus a case that no skill should load.
- When you add or rename a rule file, update the tables and `paths:` of every skill that loads it, and add or update an eval case.

| Task | Command |
|------|---------|
| Validate the plugin | `claude plugin validate .` |
| Check paths, rule numbers, limits and evals | `python3 scripts/check_rules.py` |
| Run every eval | `claude plugin eval .` |
| Run one eval once | `claude plugin eval . --case <case-name> --runs 1` |
| Install in another project | `/plugin marketplace add <repo>`, then `/plugin install software-development-rules@agent-shared-rules` |

# Rule File Authoring Rules

Every rule file and skill in this repository MUST follow the authoring rules, imported here:

@skills/write-rule-file/authoring_rules.md

# Folder Structure

Rule files live at `rules/<artefact>/<phase>/<topic>_rules.md`. A file that sets the steps of a procedure is named `<topic>_workflow.md`, such as `rules/api/implementation/graphql_workflow.md`.

The first level under `rules/` names the type of artefact the rules apply to:

- `api`: Application Programming Interfaces
- `architecture`: Software architecture (C4, FINOS CALM, decision records)
- `data`: Data models
- `functional_requirements`: Functional requirements (BDD, Gherkin, Mermaid use case diagrams)
- `iac`: Infrastructure as code (container images, Docker, Taskfile automation, image build workflow)

The second level names the phase of the authoring process the rules apply to:

- `design`: Design and modelling principles, guidelines, conventions and standards
- `implementation`: Technology stacks, commands, libraries, and implementation workflows

Each phase folder has one `general_rules.md` and one file per technology or format, such as `openapi_rules.md`, `protobuf_rules.md` or `adr_rules.md`. The data design files for OpenAPI, GraphQL and protobuf share their rule numbers.

# Precedence Between Files

- `rules/general_rules.md` is the root file. It defines MUST, SHOULD and MAY, the exception process and the order of precedence.
- `rules/api/design/general_rules.md` owns the rules on UUIDs, ISO 8601, naming suffixes, money and errors.
- Technology files apply a general file to one technology. The general file wins in any conflict.
- The architecture and functional requirements files defer to `rules/api/design/general_rules.md` for commands, queries and events, and to `rules/data/design/general_rules.md` for bounded contexts and ownership.
- `rules/data/design/general_rules.md` defers to `rules/api/design/general_rules.md` for identifiers, dates and money.
- In `rules/iac/`, `design/general_rules.md` wins over `container_rules.md` and `taskfile_rules.md`, and `container_rules.md` wins over `docker_rules.md`. The workflow never overrides a design file.
- Each API style is designed in its own schema language and constructs, with no common modelling language (`rules/api/implementation/general_rules.md` Rule 3). Its data model meets the matching data design technology file.
- When you change a rule owned by a general file, check every file that refers to it (Rule 13).