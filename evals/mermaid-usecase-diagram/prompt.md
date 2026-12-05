---
schema_version: "1.1"
name: mermaid-usecase-diagram
description: write-requirements draws a Mermaid use case diagram that follows the rules
tags: [write-requirements, mermaid]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Draw the Mermaid use case diagrams for the Sales context. A customer places an order and pays for it, and a business customer can do everything a customer can. A payment provider takes the payment. The features are `place-order.feature` and `pay-order.feature`. Our `CLAUDE.md` says the documentation source root is `docs` and the generated root is `site`.

Reply in your answer. Do not create or edit files.
