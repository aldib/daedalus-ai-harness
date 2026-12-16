---
paths:
  - "**/*openapi*.{yaml,yml,json}"
---

# REST and OpenAPI Rules

These rules apply to every REST API described in OpenAPI 3.1. They apply `rules/api/design/general_rules.md` to REST. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/design/general_rules.md`.

OpenAPI case: `PascalCase` schemas, `camelCase` properties and `operationId`, `kebab-case` path segments, `UPPER_SNAKE_CASE` enum values.

## Rule 1: Define shared schemas once

Define `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval`, `Money`, `CommandAccepted` and `Problem` in `components` and reference them everywhere. All but `Problem` are generated from the TypeSpec shared kernel (`rules/data/design/typespec_rules.md` Rule 5). Each string schema MUST carry the `pattern` from `rules/data/design/typespec_rules.md` Rule 4, because OpenAPI 3.1 treats `format` as an annotation that validators may ignore. MUST NOT use bare `format: date-time`, because it allows `Z`.

```yaml
Uuid:
  type: string
  format: uuid
  pattern: '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
DateTime:
  type: string
  pattern: '^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$'
```

## Rule 2: Queries use GET, commands use POST

Queries MUST use `GET`. Commands MUST use `POST`. MUST NOT use `PUT`, `PATCH` or `DELETE` for state changes, because they imply a synchronous result.

| Kind | Path | `operationId` |
|------|------|---------------|
| Command | `POST /v1/orders/commands/place-order-command` | `placeOrderCommand` |
| Query | `GET /v1/orders/{orderId}` | `orderByIdQuery` |

## Rule 3: Commands return 202 and CommandAccepted

Every command MUST respond `202` with `CommandAccepted`. MUST NOT use `200`, `201` or `204`.

```yaml
responses:
  "202":
    content:
      application/json:
        schema: { $ref: "#/components/schemas/CommandAccepted" }
  "400": { $ref: "#/components/responses/Problem" }
  "422": { $ref: "#/components/responses/Problem" }
```

## Rule 4: Queries return 200 or 404

A query MUST return its data with `200`. A missing entity MUST return `404`.

## Rule 5: Describe outcome events

Define a success and a failure event schema for every command. Deliver them by webhook (top-level `webhooks`) or by a Server-Sent Events stream filtered by entity ID (general Rule 6). State the delivery method in the command operation's `description`.

## Rule 6: Partial update commands require one changed field

Every field except the ID MUST be optional and MUST NOT allow `null` (general Rule 7). The schema MUST require at least one changed field with `anyOf`. MUST NOT use `minProperties` for this, because `expectedVersion` alone would pass it.

```yaml
UpdateOrderDetailsCommand:
  type: object
  required: [orderId]
  properties:
    orderId: { $ref: "#/components/schemas/Uuid" }
    title: { type: string }
    note: { type: string }
    expectedVersion: { type: integer }
  anyOf: [{ required: [title] }, { required: [note] }]
```

## Rule 7: Required, absent and unknown properties

- Every always-present property MUST be listed in `required`.
- A property MUST NOT be nullable. Show absence by leaving the property out (general Rule 7, `rules/data/design/general_rules.md` Rule 6). MUST NOT use `nullable: true` or a `"null"` type.
- Request schemas SHOULD NOT set `additionalProperties: false`, so new fields can be added (general Rule 13).

## Rule 8: Lists use cursor pagination

A list that can grow MUST take `first` and `after` query parameters and return `nextCursor`, absent on the last page. The `first` parameter schema MUST set a `maximum`. MUST NOT use offset pagination, because it skips or repeats items when data changes.

## Rule 9: Money uses the shared Money schema

Money MUST be the shared `Money` schema from Rule 1.

```yaml
Money:
  type: object
  required: [amount, currencyCode]
  properties:
    amount: { type: string, pattern: '^-?[0-9]+([.][0-9]+)?$' }
    currencyCode: { type: string, pattern: '^[A-Z]{3}$' }
```

## Rule 10: Refusals use Problem Details, failures use events

A refused request MUST return `application/problem+json` (RFC 9457) with an added stable `code`. A failure after a command is accepted, including a stale `expectedVersion`, MUST be a failure event (Rule 5), not an HTTP error.

| Status | Use |
|--------|-----|
| `400` | Malformed request, invalid ID or failed schema validation |
| `401`, `403` | Not authenticated or not authorised |
| `404` | Queried entity not found |
| `409` | Create command reuses an ID with different content (general Rule 2) |
| `422` | Command breaks a business rule checked before acceptance |

## Rule 11: Version in the path

The path MUST start with the major version, such as `/v1/orders`, and `info.version` MUST be set. Mark a retired item `deprecated: true`, with its ISO 8601 retirement date in the description.
