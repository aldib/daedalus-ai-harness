---
name: review-against-rules
description: Review an API contract, data model, TypeSpec file, architecture model, ADR, Gherkin feature, Dockerfile, Taskfile or diff against the shared design rules, and report every rule it breaks with the rule file and rule number. Use when asked to review, audit or check a schema, spec or model for compliance.
argument-hint: "[path, glob or 'diff']"
allowed-tools: Read Grep Glob
---

# Review against the rules

This skill checks work against the rules in the plugin's `rules/` folder and reports what breaks them. It does not change files unless the user asks.

## Step 1: Find the target

Review the files named in `$ARGUMENTS`. If it is `diff` or empty, review the changed lines from `git diff`, using the surrounding file for context.

## Step 2: Read the rules that apply

Always read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`. Also read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, except for a target that is only a Dockerfile or Taskfile. Then read the files for each target:

| Target | Rule files under `${CLAUDE_PLUGIN_ROOT}/rules/` |
|--------|------------------|
| `*.tsp`, `tspconfig.yaml` | `data/design/general_rules.md`, `data/design/typespec_rules.md`, `data/implementation/typespec_workflow.md` |
| OpenAPI file, `.spectral.yaml`, `oapi-codegen.yaml` | `api/implementation/general_rules.md`, `api/implementation/openapi_workflow.md`, `api/design/openapi_rules.md`, `data/design/general_rules.md`, `data/design/openapi_rules.md` |
| `*.graphql`, `*.gql`, `codegen.ts`, `gqlgen.yml` | `api/implementation/general_rules.md`, `api/implementation/graphql_workflow.md`, `api/design/graphql_rules.md`, `data/design/general_rules.md`, `data/design/graphql_rules.md` |
| `*.proto`, `buf.yaml`, `buf.gen.yaml` | `api/implementation/general_rules.md`, `api/implementation/protobuf_workflow.md`, `api/design/protobuf_rules.md`, `data/design/general_rules.md`, `data/design/protobuf_rules.md` |
| `*.dsl` | `architecture/design/general_rules.md`, `architecture/design/structurizr_rules.md` |
| ADR (`decisions/*.md`, `adr/*.md`) | `architecture/design/general_rules.md`, `architecture/design/adr_rules.md` |
| `*.feature`, `.gplintrc` | `functional_requirements/design/general_rules.md`, `functional_requirements/design/gherkin_rules.md`, `functional_requirements/implementation/general_workflow.md` |
| `*.mmd` use case diagram | `functional_requirements/design/general_rules.md`, `functional_requirements/design/mermaid_usecase_rules.md`, `functional_requirements/implementation/general_workflow.md` |
| `Dockerfile`, `Containerfile`, `.dockerignore`, Compose file | `iac/design/general_rules.md`, `iac/design/container_rules.md`, `iac/design/docker_rules.md`, `iac/implementation/container_workflow.md` |
| `Taskfile.yml`, `*.Taskfile.yml` | `iac/design/general_rules.md`, `iac/design/taskfile_rules.md`, plus `iac/implementation/container_workflow.md` when it builds images |

A hand-written OpenAPI, GraphQL or protobuf data model breaks `data/design/typespec_rules.md` Rule 1. Report it once per file.

## Step 3: Check every numbered rule

Check the target against each numbered rule in the files you read. Report a breach only when you can point to the line that breaks it.

## Step 4: Report

List the findings in a table, MUST breaches first, then SHOULD.

| Location | Rule | Level | Finding | Fix |
|----------|------|-------|---------|-----|
| `orders.yaml:42` | `api/design/openapi_rules.md` Rule 3 | MUST | `placeOrderCommand` returns `201` | Return `202` with `CommandAccepted` |

End with the number of breaches at each level. If there are none, say which rule files you checked.
