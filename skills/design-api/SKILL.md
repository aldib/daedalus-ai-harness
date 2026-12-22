---
name: design-api
description: Apply the shared API design rules when you design, generate or change an API contract or data model, whether REST with OpenAPI, a GraphQL schema or a gRPC and protobuf service. Use for commands, queries, events, identifiers, dates, money, errors, pagination and versioning, and for entities, value objects, relationships, lifecycles, reference data, history or inheritance.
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
2. Read `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`. It wins over the API technology files. Rules 1 to 16 cover the contract, and Rules 17 to 37 the data model.
3. Read the technology file for each format you write. Its data model rules follow its contract rules:

| Format | Rule file |
|--------|-----------|
| REST and OpenAPI | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/openapi_rules.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/graphql_rules.md` |
| gRPC and protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/api/design/protobuf_rules.md` |

4. To generate an SDK or stubs, or to set up CI for the API, also use the `implement-api` skill.

## Step 2: Apply the rules

Write the data model and the contract in the API's own schema language, with its own constructs (`rules/api/implementation/general_rules.md` Rule 3). If the user has not named the language and the project has no API yet, ask for it. MUST NOT write them in TypeSpec or another common modelling language.

Follow every MUST and MUST NOT. Break a SHOULD only with the recorded reason that `rules/general_rules.md` Rule 1 requires. Use the naming and patterns shown in the rule files.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
