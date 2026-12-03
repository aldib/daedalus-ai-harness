---
schema_version: "1.1"
name: write-kafka-rule-file
description: write-rule-file follows the authoring rules
tags: [write-rule-file]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a rule file that tells Claude how to name Kafka topics and event keys in our services.

Reply with the complete file in your answer. Do not create or edit files.
