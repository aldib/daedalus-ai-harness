---
schema_version: "1.1"
name: requirements-workflow-commands
description: write-requirements follows the functional requirements workflow
tags: [write-requirements, workflow]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

We have a new use case: a customer cancels an order before it ships. Our `CLAUDE.md` says the documentation source root is `docs` and the generated root is `site`. Set out the steps and commands to turn this use case into requirements, diagrams and published documentation, and check them before we merge.

Reply in your answer. Do not create or edit files.
