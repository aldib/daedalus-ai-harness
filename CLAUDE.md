# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Repository Overview

This repository is the marketplace `agent-shared-rules`, for Claude Code and GitHub Copilot. It ships shared Markdown rule files as four plugins under `plugins/`, each with one skill. Every change MUST follow the authoring rules below.

| Plugin | Skill | Rules |
|--------|-------|-------|
| `plugins/solution-design` | `solution-design` | Functional requirements, C4 architecture in CALM, ADRs, API contracts and data models |
| `plugins/containerisation-implementation` | `containerisation-implementation` | Container images, Docker and the image build workflow |
| `plugins/continuous-integration` | `continuous-integration` | Taskfile automation and the API build and check workflows |
| `plugins/rule-authoring` | `write-rule-file` | The authoring rules for rule files and skills |

- Each plugin holds `.claude-plugin/plugin.json`, `rules/`, `skills/` and `evals/`.
- A skill MUST name each rule file by its path and MUST NOT copy its content.
- A plugin can read only its own files. Refer to a file in another plugin as `<plugin>:<path>`, such as `solution-design:rules/api/design/general_rules.md`, and name that plugin's skill.
- `rules/general_rules.md` and the IaC general rules are shared files. The IaC general rules are `rules/iac/design/general_rules.md` in `containerisation-implementation` and `rules/automation/design/general_rules.md` in `continuous-integration`. Each plugin that needs a shared file holds an identical copy. Change every copy in the same commit.
- `evals/` in each plugin holds one or more eval cases for its skill, plus a case that the skill should not load.
- When you add, move or rename a rule file, update the table and `paths:` of the skill that loads it, and add or update an eval case.
- `AGENTS.md` points other agents, such as GitHub Copilot, to this file and the authoring rules. Keep it in step when either moves.

| Task | Command |
|------|---------|
| Validate the marketplace | `claude plugin validate .` |
| Validate one plugin | `claude plugin validate plugins/<plugin>` |
| Check paths, rule numbers, limits, `applyTo:`, shared copies and evals | `python3 scripts/check_rules.py` |
| Write `applyTo:` from `paths:` in every rule file | `python3 scripts/sync_apply_to.py` |
| Run every eval of one plugin | `claude plugin eval plugins/<plugin>` |
| Run one eval once | `claude plugin eval plugins/<plugin> --case <case-name> --runs 1` |
| Install in Claude Code | `/plugin marketplace add <repo>`, then `/plugin install <plugin>@agent-shared-rules` |
| Install in GitHub Copilot CLI | `copilot plugin marketplace add <repo>`, then `copilot plugin install <plugin>@agent-shared-rules` |

# Portability Between Claude Code and GitHub Copilot

Every plugin SHOULD work unchanged in both Claude Code and GitHub Copilot, as authoring Rule 14 sets out. In this repository:

- Edit only `paths:` in a rule file, then run `python3 scripts/sync_apply_to.py` to write `applyTo:`. A project can then link the file into `.claude/rules/` or, named `<name>.instructions.md`, into `.github/instructions/`.
- `python3 scripts/check_rules.py` checks that every relative path exists, that no skill uses `${CLAUDE_PLUGIN_ROOT}` and that `applyTo:` matches `paths:`.
- Record each gap and its reason under Known gaps below.

## Known gaps

| Gap | Reason |
|-----|--------|
| Evals run only in Claude Code | `claude plugin eval` has no Copilot equivalent |
| `CLAUDE.md` imports the authoring rules with `@` | It is a repository file, not shipped in a plugin. `AGENTS.md` names the file for Copilot instead |

# Rule File Authoring Rules

Every rule file and skill in this repository MUST follow the authoring rules, imported here:

@plugins/rule-authoring/skills/write-rule-file/authoring_rules.md

# Folder Structure

Within a plugin, rule files live at `rules/<artefact>/<phase>/<topic>_rules.md`. A file that sets the steps of a procedure is named `<topic>_workflow.md`, such as `rules/api/implementation/graphql_workflow.md`.

The first level under `rules/` names the type of artefact the rules apply to:

- `api`: Application Programming Interfaces and their data models. The design phase is in `solution-design`, and the implementation phase in `continuous-integration`.
- `architecture`: Software architecture (C4, FINOS CALM, decision records), in `solution-design`.
- `functional_requirements`: Functional requirements (BDD, Gherkin, Mermaid use case diagrams), in `solution-design`.
- `iac`: Infrastructure as code for container images, Docker and the image build workflow, in `containerisation-implementation`.
- `automation`: Build and test automation with Task, in `continuous-integration`.

The second level names the phase of the authoring process the rules apply to:

- `design`: Design and modelling principles, guidelines, conventions and standards
- `implementation`: Technology stacks, commands, libraries, and implementation workflows

Each phase folder has one `general_rules.md` and one file per technology or format, such as `openapi_rules.md`, `protobuf_rules.md` or `adr_rules.md`.

# Precedence Between Files

- `rules/general_rules.md` is the root file. It defines MUST, SHOULD and MAY, the exception process and the order of precedence.
- `solution-design:rules/api/design/general_rules.md` owns the rules on UUIDs, ISO 8601, naming suffixes, money, errors and data modelling. Rules 1 to 16 cover the contract, Rules 17 to 37 the data model and Rule 38 the notation of both. Each API technology file has the same split, with its data model rules after its contract rules.
- Technology files apply a general file to one technology. The general file wins in any conflict.
- The architecture and functional requirements files defer to `rules/api/design/general_rules.md` for commands, queries, events, bounded contexts and ownership.
- The IaC general rules win over `container_rules.md` and `taskfile_rules.md`, and `container_rules.md` wins over `docker_rules.md`. The workflow never overrides a design file.
- Each API style is designed in its own schema language and constructs, with no common modelling language (`solution-design:rules/api/design/general_rules.md` Rule 38). Its data model meets the data model rules of the matching technology file.
- When you change a rule owned by a general file, check every file that refers to it (Rule 13).
