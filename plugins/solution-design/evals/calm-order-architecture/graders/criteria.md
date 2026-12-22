---
type: llm
---

PASS if the architecture document sets the CALM 1.4 `$schema` and top-level metadata with a name and description; every node has a kebab-case `unique-id`, a name, a description and a built-in node-type; every container node has technology, owner and bounded-context in an object `metadata`; the database is its own node written only by the Order API; the system holds its containers through `composed-of`; the customer uses the system or the web app through `interacts`; every relationship has a verb-phrase description and every container-to-container `connects` has a protocol and an interaction of sync or async in its metadata, with commands and events marked async; a flow shows the order command, the published event and the billing consumer with ordered sequence numbers that name existing relationships; the top-level `adrs` array lists the ADR; and the ADR has a numbered title, an ISO 8601 date, Status, Context listing the options considered, a Decision starting "We will", and Consequences.
FAIL if any of those is missing.
