---
schema_version: "1.1"
name: taskfile-go-service
description: continuous-integration applies the Taskfile rules to build and test automation
tags: [continuous-integration, taskfile]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Our order-api is a Go 1.27 service. Write a Taskfile.yml that CI and developers use to lint, test, build and scan it, and to tag a release with a version they pass in.

Reply with the complete file in your answer. Do not create or edit files.
