---
schema_version: "1.1"
name: gherkin-place-order
description: write-requirements applies the BDD and Gherkin rules
tags: [write-requirements, gherkin]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Write the functional requirements for placing an order. An order needs at least one item. Orders worth €100.00 or more get free delivery; otherwise delivery costs €4.95. Placing an order is processed asynchronously and the customer is told whether it succeeded.

Reply with the complete files in your answer. Do not create or edit files.
