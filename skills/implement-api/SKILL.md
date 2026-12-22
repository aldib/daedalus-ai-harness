---
name: implement-api
description: Follow the six-step workflow that takes an API contract, written in its own schema language, through a lint and breaking-change check, a vulnerability scan, a client SDK and backend stubs. Use it for REST with OpenAPI, GraphQL or gRPC and protobuf when you set up code generation, CI commands or the tools for an API.
paths:
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
  - "**/codegen.ts"
  - "**/gqlgen.yml"
  - "**/buf.gen.yaml"
  - "**/.spectral.yaml"
  - "**/oapi-codegen.yaml"
---

# Implement an API

This skill applies the workflows in the plugin's `rules/api/implementation/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

1. Read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`. It defines MUST, SHOULD and MAY, and wins over every other file.
2. Read `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md`. It owns the languages, generated files, scanning, pinning and privacy.
3. Read the workflow for the API style:

| Style | Workflow file |
|-------|---------------|
| REST and OpenAPI | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/openapi_workflow.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/graphql_workflow.md` |
| gRPC and protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/protobuf_workflow.md` |

4. Use the `model-data` skill for the data model you write in Step 1 of the workflow, and the `design-api` skill for the contract you write in Step 2. The design rules win over the workflows.
5. Read the project's `CLAUDE.md` for the `## API implementation` section. If it is missing, ask for the server and client languages. MUST NOT guess them.

## Step 2: Follow the six steps in order

Run the workflow's steps in order and give the commands of each step. Take the tools and commands from the workflow file. Do not edit a generated file.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. End your reply with the files you applied and any step you did not run, with its reason.
