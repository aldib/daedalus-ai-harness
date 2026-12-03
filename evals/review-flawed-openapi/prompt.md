---
schema_version: "1.1"
name: review-flawed-openapi
description: review-against-rules finds known breaches
tags: [review-against-rules, openapi]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

Review this OpenAPI fragment against our design rules.

```yaml
paths:
  /orders/{id}:
    put:
      operationId: updateOrder
      responses:
        "200": { description: Updated order }
components:
  schemas:
    Order:
      type: object
      properties:
        id: { type: integer }
        total: { type: number }
        placedAt: { type: string, format: date-time }
        note: { type: string, nullable: true }
```
