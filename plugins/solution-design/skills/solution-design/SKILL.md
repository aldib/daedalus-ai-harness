---
name: solution-design
description: Apply the shared solution design rules when you design, write, change or review the design of a solution, such as functional requirements, user stories, BDD scenarios, use case diagrams, C4 architectures in FINOS CALM, Architecture Decision Records (ADRs), API contracts in OpenAPI, GraphQL or protobuf, and their data models. Use for actors, use cases, systems, containers, relationships, decisions, commands, queries, events, entities and value objects, and to review any of them against the rules.
paths:
  - "**/*.feature"
  - "**/*.{mmd,mermaid}"
  - "**/.gplintrc"
  - "**/*.{architecture,pattern}.json"
  - "**/{decisions,adr}/*.md"
  - "**/.adr-dir"
  - "**/*openapi*.{yaml,yml,json}"
  - "**/*.{graphql,gql}"
  - "**/*.proto"
---

# Design a solution

This skill applies the rules in the plugin's `rules/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules for each artefact

Always read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md` first. It defines MUST, SHOULD and MAY, and wins over every other file. Then read, in order, the files for each artefact you write or review. An earlier file wins over a later one.

| Artefact | Rule files |
|----------|------------|
| Functional requirements, Gherkin features | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/gherkin_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/implementation/general_workflow.md` |
| Use case diagrams | `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/mermaid_usecase_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/implementation/general_workflow.md` |
| C4 architecture in CALM | `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/calm_rules.md` |
| Architecture decision | `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/architecture/design/adr_rules.md` |
| API contract or data model | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, then `${CLAUDE_PLUGIN_ROOT}/rules/api/design/openapi_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/api/design/graphql_rules.md` or `${CLAUDE_PLUGIN_ROOT}/rules/api/design/protobuf_rules.md` |

Also read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md` whenever an architecture or a requirement carries commands, queries or events. In the API files, Rules 1 to 16 of the general file cover the contract, Rules 17 to 37 the data model and Rule 38 the notation of both. Each technology file lists its data model rules after its contract rules.

## Step 2: Apply the rules

- **Requirements:** take the documentation folders from the project's `CLAUDE.md` (workflow Rule 1), and run the workflow's six steps in order. If the user has not said who the users are, what the business rules are or what happens on failure, list those as open questions instead of guessing.
- **Architecture:** write the model as a CALM architecture document unless the user names another tool. When a change is an important decision, as architecture Rule 14 defines it, write an ADR for it in the same change.
- **APIs:** write the data model and the contract in the API's own schema language, as `rules/api/design/general_rules.md` Rule 38 requires. If the user has not named the language and the project has no API yet, ask for it.
- Follow every MUST and MUST NOT. Break a SHOULD only with the recorded reason that `rules/general_rules.md` Rule 1 requires.
- To generate an SDK or stubs, or to set up the build and checks for an API, use the `continuous-integration` skill if that plugin is installed.

## Step 3: Check, or report a review

Check the result against each numbered rule in the files you read, and fix every breach. If you can run `calm validate -a <system>.architecture.json --strict`, run it and fix every error and warning.

When the user asks only for a review, change no files. Report a breach only when you can point to the line that breaks it, MUST breaches first, then SHOULD:

| Location | Rule | Level | Finding | Fix |
|----------|------|-------|---------|-----|
| `orders.yaml:42` | `rules/api/design/openapi_rules.md` Rule 3 | MUST | `placeOrderCommand` returns `201` | Return `202` with `CommandAccepted` |

End your reply with the rule files you applied, any SHOULD you broke with its reason, and the open questions.
