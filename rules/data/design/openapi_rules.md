---
paths:
  - "**/*openapi*.{yaml,yml,json}"
---

# OpenAPI Data Model Rules

These rules apply when you express a data model as OpenAPI 3.1 schemas. They apply `rules/data/design/general_rules.md` to OpenAPI, alongside `rules/api/design/openapi_rules.md`. Both of those files win in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`, and "API OpenAPI Rule n" to `rules/api/design/openapi_rules.md`. Rule numbers match across the three data technology files. Data Rules 1, 2, 5, 9 and 16 need no OpenAPI-specific form and apply as written.

## Rule 1: One document per bounded context

- Each bounded context MUST own its OpenAPI document. MUST NOT `$ref` a schema from another context's document (Data Rule 8).
- `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` MUST be defined once, in the shared kernel document `openapi/model/shared.yaml`, and referenced with `$ref` (Data Rule 7). MUST NOT redefine them in a context's document.

## Rule 2: Entities are referenced by ID, components are embedded

OpenAPI cannot navigate a graph, so map it as Data Rule 21 sets out.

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

## Rule 3: A lifecycle is one enum property

A lifecycle MUST be one required `status` property that references an enum schema (Data Rule 4). The enum schema's `description` MUST list the allowed transitions. Record each transition in a history schema (Rule 6).

```yaml
OrderStatus:
  type: string
  enum: [DRAFT, SUBMITTED, APPROVED]
  description: DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned.
```

## Rule 4: Map missing data

- An attribute marked `?` (Data Rule 6) MUST be left out of `required` and MUST NOT be nullable. Leaving the property out states the absence.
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

## Rule 5: Business references carry a pattern

A business reference MUST be its own property with a `pattern` that validates it (Data Rule 10). Each uniqueness rule MUST be stated in the schema's `description`, because JSON Schema cannot express it.

```yaml
Subscription:
  description: "Unique: one ACTIVE Subscription per customerId and planId."
```

## Rule 6: Model time, history and audit

- Validity MUST use `effectiveFrom` and an optional `effectiveTo`, where absence means no end. Recording time MUST use `recordedAt` (Data Rule 11).
- History MUST be its own schema with one entry per change, such as `OrderStatusChange`.
- An audited schema MUST include the shared `Auditable` schema through `allOf` (Rule 14).

## Rule 7: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum schema (Data Rule 12). OpenAPI cannot deprecate one enum value, so keep a retired value and list it with its ISO 8601 retirement date in the enum's `description`. MUST NOT remove it.
- A set the business maintains MUST be an entity schema with an ID, `code`, `name`, `status` and `effectiveTo`. Refer to it by ID (Rule 2).

## Rule 8: Value objects carry units and precision

A value object MUST be a schema with no ID property (Data Rule 13). A measured number MUST pair its value with a unit enum. A decimal string MUST limit its decimal places in its `pattern`, and its `description` MUST state the rounding.

```yaml
Weight:
  type: object
  required: [value, unit]
  properties:
    value: { type: string, pattern: '^[0-9]+([.][0-9]{1,3})?$', description: Rounded half-even. }
    unit: { $ref: "#/components/schemas/WeightUnit" }
```

## Rule 9: No untyped properties

MUST NOT use `type: object` without `properties`, `additionalProperties: true` or a string that holds structured data (Data Rules 2, 14). A map MUST type its values and constrain its keys with `propertyNames`. A derived value MUST be `readOnly: true` and MUST NOT appear in command schemas.

## Rule 10: Express constraints with JSON Schema keywords

Every constraint that JSON Schema can express MUST use its keyword: `minimum`, `maximum`, `minLength`, `maxLength`, `pattern`, `enum`, `multipleOf`, `minItems` or `maxItems` (Data Rule 15). Any other constraint MUST be stated in the `description` with a valid and an invalid example. A reference property's `description` MUST state its removal behaviour: block, cascade or retain.

## Rule 11: Classify and mark the kind with extensions

Every schema MUST carry `x-classification` with a `Classification` level (Data Rule 17). A property with a different level MUST override it. Every object schema MUST carry `x-data-kind` with a `DataKind` value: `ENTITY`, `COMPONENT` or `VALUE_OBJECT` (Data Rule 13).

```yaml
Party:
  type: object
  x-classification: INTERNAL
  x-data-kind: ENTITY
  properties:
    dateOfBirth: { $ref: "#/components/schemas/Date", x-classification: PERSONAL }
```

## Rule 12: New request properties are optional

A new property in a request schema MUST NOT be added to `required`, so existing clients keep working (Data Rule 18). Retire items as API OpenAPI Rule 11 requires.

## Rule 13: Describe every schema and property

Every schema, property and enum MUST have a `description` that gives its business definition (Data Rule 19). Every property SHOULD carry `examples`. The owner is the context that owns the document (Rule 1). The workflow's lint step checks this.

## Rule 14: Map inheritance and attribute sets to allOf

A variant and a schema that uses an attribute set (Data Rule 20) MUST use `allOf` with a `$ref` to the parent or set, plus its own properties. A parent MUST declare a `discriminator` on its required discriminator enum property. MUST NOT `$ref` an entity schema as a property only to borrow its fields.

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
