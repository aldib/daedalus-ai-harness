# REST and OpenAPI Rules

These rules apply to every REST API described in OpenAPI 3.1. They apply `api-design-general-principles.md` to REST. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined there.

OpenAPI case: `PascalCase` schemas, `camelCase` properties and `operationId`, `kebab-case` path segments.

## Rule 1: Define shared schemas once

Define `Uuid`, `DateTime`, `Money` and `CommandAccepted` in `components/schemas` and reference them everywhere. `Uuid` is `type: string, format: uuid`. A `DateTime` MUST use a pattern that enforces `±hh:mm`. MUST NOT use bare `format: date-time`.

```yaml
DateTime:
  type: string
  pattern: '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?[+-]\d{2}:\d{2}$'
```

## Rule 2: Queries use GET, commands use POST

Queries MUST use `GET` and be safe. Commands MUST use `POST`. MUST NOT use `PUT`, `PATCH` or `DELETE` for state changes, because they imply a synchronous result.

| Kind | Path | `operationId` |
|------|------|---------------|
| Command | `POST /orders/commands/place-order-command` | `placeOrderCommand` |
| Query | `GET /orders/{orderId}` | `orderByIdQuery` |

## Rule 3: Commands return 202 and CommandAccepted

Every command MUST respond `202` with `CommandAccepted`. MUST NOT use `200`, `201` or `204`. A create command carries the client-supplied ID in the body.

```yaml
responses:
  "202":
    content:
      application/json:
        schema: { $ref: "#/components/schemas/CommandAccepted" }
  "422": { $ref: "#/components/responses/Problem" }
```

## Rule 4: Queries return 200

A query MUST return its data with `200`. A missing entity returns `404`. MUST NOT return `202` or a pending state from a query.

## Rule 5: Describe outcome events

Define a success and a failure event schema for every command, each with `correlationId`. Deliver them by webhook (top-level `webhooks`) or by a Server-Sent Events stream filtered by `correlationId`. Document which one you use.

## Rule 6: Partial update commands

Use `POST` commands for partial updates. MUST NOT use `PATCH`. Every field except the ID is optional, and an update schema MUST require at least one changed field.

```yaml
UpdateOrderDetailsCommand:
  type: object
  required: [orderId]
  minProperties: 2
```

## Rule 7: Required and optional fields

Mark every always-present field `required`. Arrays are never `null`. SHOULD ignore unknown input properties.

## Rule 8: Enums, pagination and money

Fixed value sets MUST be enums in `UPPER_SNAKE_CASE`. Lists that can grow MUST use cursor pagination (`first`, `after`, `nextCursor`). Money MUST be a decimal string with a currency code.

## Rule 9: Errors use Problem Details

Return errors as `application/problem+json` (RFC 9457) with an added `code` and optional `correlationId`.

| Status | Use |
|--------|-----|
| `400` | Malformed request or invalid ID |
| `401`, `403` | Not authenticated or not authorised |
| `404` | Queried entity not found |
| `409` | Conflicts with current state |
| `422` | Valid but changes nothing or breaks a rule |

## Rule 10: Version in the path

Use a major version in the path, such as `/v1/orders`, and set `info.version`. Mark retired items `deprecated: true` with an ISO 8601 date in the description.