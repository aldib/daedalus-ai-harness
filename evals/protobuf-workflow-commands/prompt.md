---
schema_version: "1.1"
name: protobuf-workflow-commands
description: implement-api follows the protobuf implementation workflow
tags: [implement-api, protobuf, workflow]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Our order data model is in TypeSpec. Our project's CLAUDE.md has an `## API implementation` section that says the server language is Go and the client language is TypeScript. Set out how we go from the TypeSpec model to a gRPC API with a client SDK and backend stubs, with the commands for each step.

Reply in your answer. Do not create or edit files.
