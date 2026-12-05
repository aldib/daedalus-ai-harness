---
name: write-requirements
description: Apply the shared functional requirements rules when you write, review or change functional requirements, user stories, acceptance criteria or BDD scenarios. Requirements are written in Gherkin, so use this for any .feature file.
paths:
  - "**/*.feature"
---

# Write functional requirements

This skill applies the rules in the plugin's `rules/functional_requirements/design/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, for commands, queries and events.
2. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/general_rules.md`
3. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/gherkin_rules.md`

## Step 2: Write the feature

Write one Gherkin `.feature` file per business capability. If the user has not said who the users are, what the business rules are or what happens on failure, list those as open questions instead of guessing (general Rule 18).

## Step 3: Check before you finish

Check every scenario against each numbered rule in the files you read, and fix every breach. End your reply with the rule files you applied, any SHOULD you broke with its reason, and the open questions.
