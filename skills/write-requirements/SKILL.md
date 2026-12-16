---
name: write-requirements
description: Apply the shared functional requirements rules when you write, review or change functional requirements, user stories, acceptance criteria, BDD scenarios or use case diagrams. Requirements are written in Gherkin with Mermaid use case diagrams and published as HTML, so use this for any .feature or .mmd file.
paths:
  - "**/*.feature"
  - "**/*.mmd"
  - "**/*.mermaid"
  - "**/.gplintrc"
---

# Write functional requirements

This skill applies the rules in the plugin's `rules/functional_requirements/design/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`, for MUST, SHOULD, MAY and the design principles of Rule 5.
2. `${CLAUDE_PLUGIN_ROOT}/rules/api/design/general_rules.md`, for commands, queries and events.
3. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/general_rules.md`
4. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/gherkin_rules.md`
5. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/design/mermaid_usecase_rules.md`
6. `${CLAUDE_PLUGIN_ROOT}/rules/functional_requirements/implementation/general_workflow.md`

## Step 2: Follow the workflow

Take the documentation folders from the project's `CLAUDE.md` (workflow Rule 1). Run the workflow's six steps in order: features, the actor diagram, one use case diagram per actor, lint, secret scan and HTML. When the user asks only for a review or a single file, do the steps that file needs and say which steps you skipped. If the user has not said who the users are, what the business rules are or what happens on failure, list those as open questions instead of guessing (general Rule 18).

## Step 3: Check before you finish

Check every scenario against each numbered rule in the files you read, and fix every breach. End your reply with the rule files you applied, any SHOULD you broke with its reason, and the open questions.
