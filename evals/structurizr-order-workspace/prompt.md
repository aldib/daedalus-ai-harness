---
schema_version: "1.1"
name: structurizr-order-workspace
description: design-architecture applies the C4, Structurizr and ADR rules
tags: [design-architecture, structurizr]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a Structurizr workspace for our order system. Customers use a web app, which sends orders to an Order API. The API stores orders in PostgreSQL and publishes order events to RabbitMQ, which a billing service consumes. Also write the ADR for publishing order events asynchronously.

Reply with the complete files in your answer. Do not create or edit files.
