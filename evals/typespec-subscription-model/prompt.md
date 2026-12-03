---
schema_version: "1.1"
name: typespec-subscription-model
description: model-data applies the data and TypeSpec rules
tags: [model-data, typespec]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Model a customer subscription to a billing plan in TypeSpec. A subscription has a lifecycle, a start date, an optional end date and a monthly price, and is paid by card or bank transfer.

Reply with the complete file in your answer. Do not create or edit files.
