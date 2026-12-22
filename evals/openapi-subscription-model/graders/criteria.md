---
type: llm
---

PASS if identifiers use a shared Uuid schema with a pattern; dates use shared Date or DateTime string schemas with patterns; the lifecycle is one status enum with UPPER_SNAKE_CASE values and its transitions in the description; the end date is optional, left out of `required` and not nullable; the price is a Money schema with a Decimal string amount and a currency code; payment variants use oneOf or allOf with a discriminator on an enum property; every schema and property has a description; every schema carries x-classification and every object schema x-data-kind.
FAIL if any of those is missing, or the model is written in TypeSpec instead of OpenAPI.
