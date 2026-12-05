---
type: llm
---

PASS if the workspace has a systemContext view and a container view with kebab-case keys, titles and descriptions; every container has a description and a technology and an owner and boundedContext property; the database is its own container written only by the Order API; every relationship has a verb-phrase description and, at container level, a technology; relationships carrying commands or events are tagged Async; a dynamic view shows the order command, the published event and the billing consumer; styles are defined by tag; and the ADR has a numbered title, an ISO 8601 date, Status, Context listing the options considered, a Decision starting "We will", and Consequences.
FAIL if any of those is missing.
