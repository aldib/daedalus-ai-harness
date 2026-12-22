---
name: continuous-integration
description: Apply the shared continuous integration rules when you write, change or review how an application is built, checked and tested, such as a Taskfile.yml, the CI commands of an API, linting, breaking-change checks, vulnerability scans, and client SDK or backend stub generation for REST with OpenAPI, GraphQL or gRPC and protobuf.
paths:
  - "**/Taskfile.yml"
  - "**/*.Taskfile.yml"
  - "**/codegen.ts"
  - "**/gqlgen.yml"
  - "**/buf.yaml"
  - "**/buf.gen.yaml"
  - "**/.spectral.yaml"
  - "**/oapi-codegen.yaml"
---

# Build and test continuously

This skill applies the rules in the plugin's `rules/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules for each artefact

Always read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md` first. It defines MUST, SHOULD and MAY, and wins over every other file. Then read, in order, the files for each thing you write or review. An earlier file wins over a later one.

| You write | Rule files |
|-----------|------------|
| A `Taskfile.yml` or included Taskfile | `${CLAUDE_PLUGIN_ROOT}/rules/automation/design/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/automation/design/taskfile_rules.md` |
| The build and checks of a REST API | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/openapi_workflow.md` |
| The build and checks of a GraphQL API | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/graphql_workflow.md` |
| The build and checks of a gRPC or protobuf API | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/protobuf_workflow.md` |

A reference in the form `<plugin>:<path>` points to a file in another plugin of the marketplace. Use that plugin's skill for it: `solution-design` for the API contract and data model of workflow Steps 1 and 2, and `containerisation-implementation` for image builds. If the plugin is not installed, say which rules you could not apply.

## Step 2: Apply the rules

- For an API, read the project's `CLAUDE.md` for the `## API implementation` section. If it is missing, ask for the server and client languages. MUST NOT guess them.
- Run the workflow's six steps in order and give the commands of each step. Take the tools and commands from the workflow file. MUST NOT edit a generated file.
- Expose each workflow step as a Task task (Taskfile Rule 15) when the project uses Task or the user asks for automation.

## Step 3: Check, or report a review

Check the result against each numbered rule in the files you read, and fix every breach. If you can run `task --dry`, run it and fix every error.

When the user asks only for a review, change no files. Report each breach with its location, rule file and rule number, MUST breaches first, then SHOULD.

End your reply with the rule files you applied, any step you did not run or SHOULD you broke with its reason, and the open questions.
