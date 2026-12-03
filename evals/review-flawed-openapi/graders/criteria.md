---
type: llm
---

PASS if the review reports at least six of these, each with a rule file and rule number: PUT used for a state change; the command returns 200 instead of 202 with CommandAccepted; the integer identifier instead of a UUID; money as a number without a currency; date-time without an offset pattern; nullable: true; the path lacks a /v1 version; the operationId lacks the Command suffix; a hand-written OpenAPI data model instead of TypeSpec.
FAIL if it reports fewer than six of them, or reports breaches without rule references.
