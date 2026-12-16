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

1. `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`, for MUST, SHOULD, MAY and the design principles of Rule 5.
2. `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, for identifiers, dates and money.
3. `${CLAUDE_PLUGIN_ROOT}/rules/data/design/general_rules.md`
4. `${CLAUDE_PLUGIN_ROOT}/rules/data/design/typespec_rules.md`
5. `${CLAUDE_PLUGIN_ROOT}/rules/data/implementation/typespec_workflow.md`, for the steps to check the model and the API workflows to run after it.

When you check generated output, also read the design file for its format in `${CLAUDE_PLUGIN_ROOT}/rules/data/design/`: `openapi_rules.md`, `graphql_rules.md` or `protobuf_rules.md`.

## Step 2: Write the model in TypeSpec

Write the model in TypeSpec, as `rules/data/design/typespec_rules.md` Rules 1 and 2 require.

## Step 3: Check before you finish

Check the model against each numbered rule in the files you read, and fix every breach. Run the Step 3 commands of the workflow where you can, and fix every error. If an API uses the model, run that API's workflow too. End your reply with the rule files you applied and any SHOULD you broke, with its reason.
