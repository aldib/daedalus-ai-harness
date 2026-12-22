---
type: llm
---

PASS if the mutation takes one command argument and returns CommandAccepted!; identifiers use a UUID scalar; money is a Money type with a Decimal amount and a currencyCode; the customer list is a cursor connection with first and after; the subscription takes the order ID and returns a union of a success and a failure event, both with correlationId; errors are described with a code in extensions.
FAIL if any of those is missing, the mutation returns the Order, or the subscription takes only a correlation ID.
