---
type: llm
---

PASS if identifiers use a shared Uuid scalar; dates use shared Date or DateTime string scalars with patterns; the lifecycle is one status enum with explicit UPPER_SNAKE_CASE values and its transitions in a doc comment; the end date is optional with ?; the price is a Money model with a Decimal string amount and a currency code; payment variants use extends with @discriminator on an enum property; elements have /** */ doc comments; models carry an x-classification extension.
FAIL if any of those is missing, or the model is written as OpenAPI, protobuf or GraphQL instead of TypeSpec.
