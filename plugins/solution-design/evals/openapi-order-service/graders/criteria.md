---
type: llm
---

PASS if placing an order is a POST that returns 202 with a CommandAccepted body holding only a correlation ID and an acceptance time; fetching is a GET that returns 200 or 404; the order ID is a client-supplied UUID with a pattern; the price is a decimal string with an ISO 4217 currency code; date-times have a pattern that requires a +hh:mm offset; errors use application/problem+json with a code; paths start with /v1.
FAIL if any of those is missing, money is a number, a command returns 200 or 201, or a date-time uses bare format: date-time.
