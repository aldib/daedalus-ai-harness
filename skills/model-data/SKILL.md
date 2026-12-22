---
name: model-data
description: Apply the shared data modelling rules when you design, write or change a data model, such as entities, value objects, relationships, lifecycles, reference data, history or inheritance. A data model is written in the schema language of the API that carries it, so use this for OpenAPI schemas, GraphQL types or protobuf messages.
paths:
  - "**/*openapi*.{yaml,yml,json}"
  - "**/*.{graphql,gql}"
  - "**/*.proto"
---

# Model data

This skill applies the rules in the plugin's `rules/data/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`, for MUST, SHOULD, MAY and the design principles of Rule 5.
2. `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, for identifiers, dates, money and the shared patterns.
3. `${CLAUDE_PLUGIN_ROOT}/rules/data/design/general_rules.md`
4. The data design file for the schema language you write:

| Schema language | Rule file |
|-----------------|-----------|
| OpenAPI 3.1 | `${CLAUDE_PLUGIN_ROOT}/rules/data/design/openapi_rules.md` |
| GraphQL | `${CLAUDE_PLUGIN_ROOT}/rules/data/design/graphql_rules.md` |
| Protobuf | `${CLAUDE_PLUGIN_ROOT}/rules/data/design/protobuf_rules.md` |

5. `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/general_rules.md` Rule 3, and Step 1 of the workflow for the schema language in `${CLAUDE_PLUGIN_ROOT}/rules/api/implementation/`, for where the model lives.

## Step 2: Write the model in the API's own schema language

Write the model in the schema language of the API that carries it, with that language's own constructs. If the user has not named the language and the project has no API yet, ask for it. MUST NOT write the model in TypeSpec or another common modelling language.

## Step 3: Check before you finish

Check the model against each numbered rule in the files you read, and fix every breach. Run the Step 3 lint commands of the API's workflow where you can, and fix every error. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
