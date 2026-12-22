---
schema_version: "1.1"
name: openapi-subscription-model
description: model-data applies the data and OpenAPI data rules
tags: [model-data, openapi]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Model a customer subscription to a billing plan as OpenAPI 3.1 schemas. A subscription has a lifecycle, a start date, an optional end date and a monthly price, and is paid by card or bank transfer.

Reply with the complete file in your answer. Do not create or edit files.
