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

1. Read `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`. It defines MUST, SHOULD and MAY, and wins over every other file.
2. Read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`. It wins over the API technology files.
3. Read the technology file for each format you write:

| Format | Rule file |
|--------|-----------|
| REST and OpenAPI | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/openapi_rules.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/graphql_rules.md` |
| gRPC and protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/protobuf_rules.md` |

4. If the API defines entities or value objects, also follow the `model-data` skill, and write them in the API's own schema language.
5. To generate an SDK or stubs, or to set up CI for the API, also use the `implement-api` skill.

## Step 2: Apply the rules

Follow every MUST and MUST NOT. Break a SHOULD only with the recorded reason that `rules/general_rules.md` Rule 1 requires. Use the naming and patterns shown in the rule files.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
