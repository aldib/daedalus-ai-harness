---
paths:
  - "**/*.tsp"
  - "**/tspconfig.yaml"
---

# TypeSpec Data Model Rules

These rules apply when you write or change a data model, which is always written in TypeSpec. Rules 1 to 3 say how the model produces the other formats. Rules 4 to 13 are the TypeSpec language rules. `rules/data/implementation/typespec_workflow.md` sets the steps to write and check a model. They implement `rules/data/design/general_rules.md`, and the generated OpenAPI, GraphQL and protobuf files must meet `rules/data/design/openapi_rules.md`, `rules/data/design/graphql_rules.md` and `rules/data/design/protobuf_rules.md`. `rules/data/design/general_rules.md` wins in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`.

TypeSpec case: `PascalCase` namespaces, models, enums, unions and scalars. `camelCase` properties and enum member names. Enum values are `UPPER_SNAKE_CASE` strings, except in a namespace emitted as protobuf (Rule 8).

## Rule 1: Write every data model in TypeSpec

Every data model MUST be written in TypeSpec, in `.tsp` files. MUST NOT hand-write an OpenAPI, JSON Schema, protobuf or GraphQL schema for a data model. One source keeps every output format consistent.

## Rule 2: Generate every other format with an emitter

OpenAPI, JSON Schema, protobuf and GraphQL files MUST be generated from TypeSpec by emitters listed in `tspconfig.yaml`, configured as Step 1 of each workflow in `rules/api/implementation/` shows. Generated files are never edited by hand (`rules/api/implementation/general_rules.md` Rule 4).

## Rule 3: Generated output meets the design rules

Each generated file MUST comply with its design file: OpenAPI with `rules/data/design/openapi_rules.md`, protobuf with `rules/data/design/protobuf_rules.md` and GraphQL with `rules/data/design/graphql_rules.md`. Where an emitter cannot produce a required construct, list the gap and the design rule it misses in the model's `README.md`. The OpenAPI and protobuf emitters embed every referenced model, so Step 1 of those workflows MUST replace each entity reference with its ID (Data Rule 21).

## Rule 4: Use the shared scalars, not the built-in date and number types

Every identifier MUST use `Uuid`, every date and time `Date`, `DateTime`, `Duration` or `DateInterval`, and every exact decimal `Decimal`. All are defined once in the shared kernel (Rule 5) as strings with a `@pattern`. MUST NOT use `utcDateTime`, `offsetDateTime`, `plainDate`, `duration`, `decimal`, `numeric` or any `float` type, because they emit `Z` suffixes, epoch numbers or binary numbers.

| Scalar | `@pattern` (the single source for every API file) |
|--------|---------------------------------------------------|
| `Uuid` | `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$` |
| `Date` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `DateTime` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$` |
| `Duration` | `^P([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T([0-9]+H)?([0-9]+M)?([0-9]+([.][0-9]+)?S)?)?$` |
| `DateInterval` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}/[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `Decimal` | `^-?[0-9]+([.][0-9]+)?$` |

The API design files MUST use these patterns and MUST NOT write their own. The patterns avoid `\d` and `\.`, so they read the same in YAML, GraphQL and a `.proto` string literal.

```tsp
@format("uuid")
@pattern("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
scalar Uuid extends string;
```

## Rule 5: One namespace per bounded context

- Each bounded context MUST have its own namespace and folder, such as `Example.Sales` in `models/sales/` (Data Rule 8).
- A context MUST reference only its own types and those of the shared kernel namespace `Example.Shared`.
- Within a context, an entity property MUST reference another entity by type, such as `buyer: Party`. A reference to another context, and every reference in a command, MUST be a `Uuid` named `<role>Id`, such as `buyerId` (Data Rule 3).
- Mark the ID of each entity with `@key`, such as `@key orderId: Uuid`. Components and value objects MUST NOT have a `@key` property (Data Rule 13).
- Declare each component as a property of its one owner, such as `lines: OrderLine[]` in `Order`.
- `Example.Shared` MUST hold the shared scalars and `Money`, `Address`, `Auditable`, `MissingReason`, `Classification`, `DataKind` and `CommandAccepted` (Data Rule 7). It MUST also declare the decorators `@entity`, `@component` and `@valueObject` (Rule 11):

  ```tsp
  import "./decorators.js";
  namespace Example.Shared;
  /** A type with its own lifecycle and ID. */
  extern dec entity(target: Model);
  /** A type whose lifecycle is bound to one owning entity. */
  extern dec component(target: Model);
  /** A type with no identity or lifecycle, which only carries data. */
  extern dec valueObject(target: Model);
  ```

- A namespace that is emitted as protobuf MUST carry `@package`, such as `@package({ name: "example.sales.v1" })`.

## Rule 6: Mark optional attributes with `?`

An attribute marked `?` in the design (Data Rule 6) MUST be an optional property. MUST NOT add `| null`, because leaving the property out states the absence. An array MUST NOT be optional. A required string MUST carry `@minLength(1)`.

```tsp
@entity @extension("x-classification", "INTERNAL")
model Party {
  @key partyId: Uuid;
  @minLength(1) legalName: string;
  dateOfBirth?: Date;
  dateOfBirthMissingReason?: MissingReason;
  contactPoints: ContactPoint[];
}
```

## Rule 7: Declare commands, queries and events on their own

Command, query and event models MUST be declared property by property. MUST NOT derive them from an entity model with `is`, a spread or a template such as `OmitProperties`, because a change to the entity would silently change the contract (Data Rule 8).

## Rule 8: Enums carry explicit values

Every enum member MUST have an explicit value. In a namespace emitted as protobuf, the value MUST be an integer, with `0` for the `UNSPECIFIED` member (API Protobuf Rule 9). Everywhere else it MUST be an `UPPER_SNAKE_CASE` string. The enum's doc comment MUST list a lifecycle's allowed transitions (Data Rule 4). Retire a member with `#deprecated` and its ISO 8601 retirement date. MUST NOT remove it (Data Rule 12).

```tsp
/** DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned. */
enum OrderStatus {
  draft: "DRAFT",
  submitted: "SUBMITTED",
  approved: "APPROVED",
}
```

```tsp
// in a namespace emitted as protobuf; names are written as protobuf names (Rule 12)
enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED: 0,
  ORDER_STATUS_DRAFT: 1,
  ORDER_STATUS_SUBMITTED: 2,
  ORDER_STATUS_APPROVED: 3,
}
```

## Rule 9: Inheritance uses extends, attribute sets use spread

A variant MUST `extends` its parent, and the parent MUST carry `@discriminator` on its required enum property (Data Rule 20). An attribute set such as `Auditable` MUST be included with a spread. MUST NOT spread an entity, or copy one with `is`, to borrow its fields.

```tsp
@discriminator("method")
model Payment { paymentId: Uuid; method: PaymentMethod; amount: Money; }

model CardPayment extends Payment {
  method: PaymentMethod.card;
  cardLastFour: string;
  ...Auditable;
}
```

## Rule 10: Express constraints with decorators

Every constraint that a decorator can express MUST use it: `@minLength`, `@maxLength`, `@minValue`, `@maxValue`, `@pattern`, `@minItems` or `@maxItems` (Data Rule 15). State any other constraint, and a reference's removal behaviour, in the doc comment with a valid and an invalid example. Express decimal precision with a scalar that extends `Decimal` with its own `@pattern` (Data Rule 13).

## Rule 11: Document, classify and mark the kind of every element

- Every namespace, model, property, enum and enum member MUST have a `/** */` doc comment that gives its business definition (Data Rule 19).
- Every model MUST carry `@extension("x-classification", "<LEVEL>")` with a `Classification` level. A property with a different level MUST override it (Data Rule 17).
- Every model MUST carry exactly one of the decorators `@entity`, `@component` or `@valueObject` (Data Rule 13). An entity also marks its ID with `@key` (Rule 5). MUST NOT write `@extension("x-data-kind", …)` by hand.
- Properties SHOULD carry `@example` values.

```tsp
@entity @extension("x-classification", "INTERNAL")
model Order { @key orderId: Uuid; buyer: Party; lines: OrderLine[]; }

@component @extension("x-classification", "INTERNAL")
model OrderLine { orderLineId: Uuid; quantity: int32; unitPrice: Money; }

@valueObject @extension("x-classification", "PUBLIC")
model Money { amount: Decimal; currencyCode: string; }
```

The shared kernel declares the three decorators with `extern dec` and implements them in `models/shared/decorators.js`. Each implementation MUST set the `x-data-kind` extension to its `DataKind` value, so that the OpenAPI output carries it (`rules/data/design/openapi_rules.md` Rule 11).

```js
import { setExtension } from "@typespec/openapi";
const mark = (kind) => (context, target) =>
  setExtension(context.program, target, "x-data-kind", kind);
export const $decorators = {
  "Example.Shared": {
    entity: mark("ENTITY"),
    component: mark("COMPONENT"),
    valueObject: mark("VALUE_OBJECT"),
  },
};
```

## Rule 12: Write protobuf names and numbers in the model

The protobuf emitter copies names unchanged. In a namespace emitted as protobuf, write property names in `snake_case` and enum members as `<ENUM>_<VALUE>` in `UPPER_SNAKE_CASE`, so the output passes `buf lint` (API Protobuf Rule 1). Every property of a model emitted as protobuf MUST carry `@field(n)`. Number a model's own properties from 1 to 999, and attribute-set properties from 1000 (`rules/data/design/protobuf_rules.md` Rule 12). MUST NOT change a number once released.

## Rule 13: Retire with #deprecated

Retire a property, model or enum member with `#deprecated` and its ISO 8601 retirement date (Data Rule 18). Remove it only when API Rule 15 in `rules/api/design/general_rules.md` allows. Every new property in a command model MUST be optional.
