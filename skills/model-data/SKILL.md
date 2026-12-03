---
name: model-data
description: Apply the shared data modelling rules when you design, write or change a data model, such as entities, value objects, relationships, lifecycles, reference data, history or inheritance. Every data model is written in TypeSpec, so use this for any .tsp file or tspconfig.yaml.
paths:
  - "**/*.tsp"
  - "**/tspconfig.yaml"
---

# Model data

This skill applies the rules in the plugin's `rules/data/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, for identifiers, dates, money and the meaning of MUST, SHOULD and MAY.
2. `${CLAUDE_PLUGIN_ROOT}/rules/data/design/general_rules.md`
3. `${CLAUDE_PLUGIN_ROOT}/rules/data/implementation/general_rules.md`
4. `${CLAUDE_PLUGIN_ROOT}/rules/data/implementation/typespec_rules.md`

When you check generated output, also read the design file for its format in `${CLAUDE_PLUGIN_ROOT}/rules/data/design/`: `openapi_rules.md`, `graphql_rules.md` or `protobuf_rules.md`.

## Step 2: Write the model in TypeSpec

Write every data model in TypeSpec. Do not hand-write OpenAPI, JSON Schema, protobuf or GraphQL for a data model. Generate them with the emitters instead.

## Step 3: Check before you finish

Check the model against each numbered rule in the files you read, and fix every breach. If you can run `tsp compile . --warn-as-error`, run it and fix every error. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
