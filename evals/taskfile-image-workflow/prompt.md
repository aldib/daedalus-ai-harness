---
schema_version: "1.1"
name: taskfile-image-workflow
description: write-iac follows the image build workflow and the Taskfile rules
tags: [write-iac, taskfile, workflow]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Our order-api already has a Dockerfile in `order-api/`. Write a Taskfile.yml that CI and developers use to lint, scan, build and release the image to `registry.example.com/order-api`.

Reply with the complete file in your answer. Do not create or edit files.
