---
schema_version: "1.1"
name: dockerfile-order-api
description: containerisation-implementation applies the container and Docker rules to a service image
tags: [containerisation-implementation, docker]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a Dockerfile and a .dockerignore for our order-api. It is a Go 1.27 service in `cmd/order-api` that listens on port 8080. It depends on a private Go module, so the build needs a GitHub token.

Reply with the complete files in your answer. Do not create or edit files.
