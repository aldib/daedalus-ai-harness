---
name: design-api
description: Apply the shared API design rules when you design, generate or change an API contract, whether REST with OpenAPI, a GraphQL schema or a gRPC and protobuf service. Use for commands, queries, events, identifiers, dates, money, errors, pagination and versioning in an API.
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

# Design an API

This skill applies the rules in the plugin's `rules/api/design/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

1. Read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`. It wins over every other file.
2. Read the technology file for each format you write:

| Format | Rule file |
|--------|-----------|
| REST and OpenAPI | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/openapi_rules.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/graphql_rules.md` |
| gRPC and protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/protobuf_rules.md` |

3. If the API defines entities or value objects, also follow the `model-data` skill, because every data model is written in TypeSpec.
4. When you build an API from a TypeSpec model, generate its SDK or stubs, or set up its CI, also read `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md` and the workflow for its style, and follow the steps in order:

| Style | Workflow file |
|-------|---------------|
| REST and OpenAPI | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/openapi_workflow.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/graphql_workflow.md` |
| gRPC and protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/protobuf_workflow.md` |

## Step 2: Apply the rules

Follow every MUST and MUST NOT. Break a SHOULD only with the recorded reason that the general file requires. Use the naming and patterns shown in the rule files.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
