---
paths:
  - "**/*openapi*.{yaml,yml,json}"
---

# REST and OpenAPI Rules

These rules apply to every REST API described in OpenAPI 3.1. They apply `rules/api/design/general_rules.md` to REST. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money, errors and data modelling, so they are not repeated here. Rules 1 to 11 cover the contract, and Rules 12 to 25 the data model. General Rules 17, 18, 21, 25 and 32 need no OpenAPI-specific form and apply as written. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/design/general_rules.md`.

OpenAPI case: `PascalCase` schemas, `camelCase` properties and `operationId`, `kebab-case` path segments, `UPPER_SNAKE_CASE` enum values.

## Rule 1: Define shared schemas once

Define `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval`, `Money`, `CommandAccepted` and `Problem` in `components` and reference them everywhere. All but `Problem` belong to the shared kernel document (Rule 12). Each string schema MUST carry the `pattern` from General Rule 16, because OpenAPI 3.1 treats `format` as an annotation that validators may ignore. MUST NOT use bare `format: date-time`, because it allows `Z`.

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

Define a success and a failure event schema for every command. Deliver them by webhook (top-level `webhooks`) or by a Server-Sent Events stream filtered by entity ID (General Rule 6). State the delivery method in the command operation's `description`.

## Rule 6: Partial update commands require one changed field

Every field except the ID MUST be optional and MUST NOT allow `null` (General Rule 7). The schema MUST require at least one changed field with `anyOf`. MUST NOT use `minProperties` for this, because `expectedVersion` alone would pass it.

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
- A property MUST NOT be nullable. Show absence by leaving the property out (General Rules 7 and 22). MUST NOT use `nullable: true` or a `"null"` type.
- Request schemas SHOULD NOT set `additionalProperties: false`, so new fields can be added (General Rule 13).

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
| `409` | Create command reuses an ID with different content (General Rule 2) |
| `422` | Command breaks a business rule checked before acceptance |

## Rule 11: Version in the path

The path MUST start with the major version, such as `/v1/orders`, and `info.version` MUST be set. Mark a retired item `deprecated: true`, with its ISO 8601 retirement date in the description.

# Data Model Rules

## Rule 12: One document per bounded context

- Each bounded context MUST own its OpenAPI document. MUST NOT `$ref` a schema from another context's document (General Rule 24).
- `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` MUST be defined once, in the shared kernel document `openapi/model/shared.yaml`, and referenced with `$ref` (General Rule 23). MUST NOT redefine them in a context's document.

## Rule 13: Entities are referenced by ID, components are embedded

OpenAPI cannot navigate a graph, so map it as General Rule 37 sets out.

- A reference to an entity, in any context or schema, MUST be a `Uuid` property named `<role>Id`. Its `description` MUST name the entity, the query that reads it and the cardinality of both sides.
- A component or value object MUST be embedded with `$ref`, such as `lines`.
- MUST NOT carry a to-many entity reference, such as `Party.orders`. Offer a list query filtered by the owner's ID instead.

```yaml
buyerId:  # entity reference
  $ref: "#/components/schemas/Uuid"
  description: The Party that buys, read with GET /v1/parties/{partyId}. One Party buys zero or more Orders.
lines:    # component
  type: array
  items: { $ref: "#/components/schemas/OrderLine" }
```

## Rule 14: A lifecycle is one enum property

A lifecycle MUST be one required `status` property that references an enum schema (General Rule 20). The enum schema's `description` MUST list the allowed transitions. Record each transition in a history schema (Rule 17).

```yaml
OrderStatus:
  type: string
  enum: [DRAFT, SUBMITTED, APPROVED]
  description: DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned.
```

## Rule 15: Map missing data

- An attribute marked `?` (General Rule 22) MUST be left out of `required` and MUST NOT be nullable. Leaving the property out states the absence.
- A collection MUST NOT be marked `?`. It MUST be required and not nullable.
- A required string MUST set `minLength: 1`.
- Where the reason for absence matters, add a `<property>MissingReason` property that references `MissingReason`.

```yaml
required: [contactPoints]
properties:
  dateOfBirth: { $ref: "#/components/schemas/Date" }   # model: dateOfBirth?: Date
  dateOfBirthMissingReason: { $ref: "#/components/schemas/MissingReason" }
  contactPoints: { type: array, items: { $ref: "#/components/schemas/ContactPoint" } }
```

## Rule 16: Business references carry a pattern

A business reference MUST be its own property with a `pattern` that validates it (General Rule 26). Each uniqueness rule MUST be stated in the schema's `description`, because JSON Schema cannot express it.

```yaml
Subscription:
  description: "Unique: one ACTIVE Subscription per customerId and planId."
```

## Rule 17: Model time, history and audit

- Validity MUST use `effectiveFrom` and an optional `effectiveTo`, where absence means no end. Recording time MUST use `recordedAt` (General Rule 27).
- History MUST be its own schema with one entry per change, such as `OrderStatusChange`.
- An audited schema MUST include the shared `Auditable` schema through `allOf` (Rule 25).

## Rule 18: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum schema (General Rule 28). OpenAPI cannot deprecate one enum value, so keep a retired value and list it with its ISO 8601 retirement date in the enum's `description`. MUST NOT remove it.
- A set the business maintains MUST be an entity schema with an ID, `code`, `name`, `status` and `effectiveTo`. Refer to it by ID (Rule 13).

## Rule 19: Value objects carry units and precision

A value object MUST be a schema with no ID property (General Rule 29). A measured number MUST pair its value with a unit enum. A decimal string MUST limit its decimal places in its `pattern`, and its `description` MUST state the rounding.

```yaml
Weight:
  type: object
  required: [value, unit]
  properties:
    value: { type: string, pattern: '^[0-9]+([.][0-9]{1,3})?$', description: Rounded half-even. }
    unit: { $ref: "#/components/schemas/WeightUnit" }
```

## Rule 20: No untyped properties

MUST NOT use `type: object` without `properties`, `additionalProperties: true` or a string that holds structured data (General Rules 18, 30). A map MUST type its values and constrain its keys with `propertyNames`. A derived value MUST be `readOnly: true` and MUST NOT appear in command schemas.

## Rule 21: Express constraints with JSON Schema keywords

Every constraint that JSON Schema can express MUST use its keyword: `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, `enum`, `multipleOf`, `minItems` or `maxItems` (General Rule 31). Any other constraint MUST be stated in the `description` with a valid and an invalid example. A reference property's `description` MUST state its removal behaviour: block, cascade or retain.

## Rule 22: Classify and mark the kind with extensions

Every schema MUST carry `x-classification` with a `Classification` level (General Rule 33). A property with a different level MUST override it. Every object schema MUST carry `x-data-kind` with a `DataKind` value: `ENTITY`, `COMPONENT` or `VALUE_OBJECT` (General Rule 29).

```yaml
Party:
  type: object
  x-classification: INTERNAL
  x-data-kind: ENTITY
  properties:
    dateOfBirth: { $ref: "#/components/schemas/Date", x-classification: PERSONAL }
```

## Rule 23: New request properties are optional

A new property in a request schema MUST NOT be added to `required`, so existing clients keep working (General Rule 34). Retire items as Rule 11 requires.

## Rule 24: Describe every schema and property

Every schema, property and enum MUST have a `description` that gives its business definition (General Rule 35). Every property SHOULD carry `examples`. The owner is the context that owns the document (Rule 12). The workflow's lint step checks this.

## Rule 25: Map inheritance and attribute sets to allOf

A variant and a schema that uses an attribute set (General Rule 36) MUST use `allOf` with a `$ref` to the parent or set, plus its own properties. A parent MUST declare a `discriminator` on its required discriminator enum property. MUST NOT `$ref` an entity schema as a property only to borrow its fields.

```yaml
Payment:
  type: object
  required: [paymentId, method]
  properties:
    paymentId: { $ref: "#/components/schemas/Uuid" }
    method: { $ref: "#/components/schemas/PaymentMethod" }
  discriminator: { propertyName: method }
CardPayment:
  allOf:
    - $ref: "#/components/schemas/Payment"
    - $ref: "#/components/schemas/Auditable"
    - { type: object, required: [cardLastFour], properties: { cardLastFour: { type: string } } }
```
