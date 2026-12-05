---
paths:
  - "**/*.tsp"
  - "**/tspconfig.yaml"
---

# TypeSpec Data Model Rules

These rules apply when you write or change a data model, which is always written in TypeSpec. Rules 1 to 5 say how to produce and check the model. Rules 6 to 15 are the TypeSpec language rules. They implement `rules/data/design/general_rules.md`, and the generated OpenAPI, GraphQL and protobuf files must meet `rules/data/design/openapi_rules.md`, `rules/data/design/graphql_rules.md` and `rules/data/design/protobuf_rules.md`. `rules/data/design/general_rules.md` wins in any conflict. MUST, SHOULD and MAY are used as defined in `rules/api/design/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`.

TypeSpec case: `PascalCase` namespaces, models, enums, unions and scalars. `camelCase` properties and enum member names. Enum values are `UPPER_SNAKE_CASE` strings.

## Rule 1: Write every data model in TypeSpec

Every data model MUST be written in TypeSpec, in `.tsp` files. MUST NOT hand-write an OpenAPI, JSON Schema, protobuf or GraphQL schema for a data model. One source keeps every output format consistent.

## Rule 2: Generate every other format with an emitter

OpenAPI, JSON Schema, protobuf and GraphQL files MUST be generated from TypeSpec by emitters listed in `tspconfig.yaml`. MUST NOT edit a generated file. Change the TypeSpec and generate again.

```yaml
emit:
  - "@typespec/openapi3"
  - "@typespec/protobuf"
options:
  "@typespec/openapi3":
    openapi-versions: ["3.1.0"]
```

## Rule 3: Generated output meets the design rules

Each generated file MUST comply with its design file: OpenAPI with `rules/data/design/openapi_rules.md`, protobuf with `rules/data/design/protobuf_rules.md` and GraphQL with `rules/data/design/graphql_rules.md`. Where an emitter cannot produce a required construct, list the gap and the design rule it misses in the model's `README.md`.

## Rule 4: Compile and format cleanly in CI

CI MUST run `tsp compile . --warn-as-error` and `tsp format --check "**/*.tsp"`, and fail on any error. If generated files are committed, CI MUST generate them again and fail on any difference.

## Rule 5: Pin the TypeSpec toolchain

Every `@typespec/*` package MUST be pinned to an exact version in `package.json`, with a committed lock file. Emitter output can change between versions, so upgrade on purpose and review the generated difference.

## Rule 6: Use the shared scalars, not the built-in date and number types

Every identifier MUST use `Uuid`, every date and time `Date`, `DateTime` or `Duration`, and every exact decimal `Decimal`. All are defined once in the shared kernel (Rule 7) as strings with a `@pattern`. MUST NOT use `utcDateTime`, `offsetDateTime`, `plainDate`, `duration`, `decimal`, `numeric` or any `float` type, because they emit `Z` suffixes, epoch numbers or binary numbers.

```tsp
@format("uuid")
@pattern("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
scalar Uuid extends string;

@pattern("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$")
scalar DateTime extends string;
```

## Rule 7: One namespace per bounded context

- Each bounded context MUST have its own namespace and folder, such as `Example.Sales` in `sales/` (Data Rule 8).
- A context MUST reference only its own types and those of the shared kernel namespace `Example.Shared`.
- `Example.Shared` MUST hold the shared scalars and `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` (Data Rule 7).
- A namespace that is emitted as protobuf MUST carry `@package`, such as `@package(#{ name: "example.sales.v1" })`.

## Rule 8: Mark optional attributes with `?`

An attribute marked `?` in the design (Data Rule 6) MUST be an optional property. MUST NOT add `| null`, because leaving the property out states the absence. An array MUST NOT be optional. A required string MUST carry `@minLength(1)`.

```tsp
model Party {
  partyId: Uuid;
  @minLength(1) legalName: string;
  dateOfBirth?: Date;
  dateOfBirthMissingReason?: MissingReason;
  contactPoints: ContactPoint[];
}
```

## Rule 9: Declare commands, queries and events on their own

Command, query and event models MUST be declared property by property. MUST NOT derive them from an entity model with `is`, a spread or a template such as `OmitProperties`, because a change to the entity would silently change the contract (Data Rule 8).

## Rule 10: Enums carry explicit values

Every enum member MUST have an explicit `UPPER_SNAKE_CASE` string value. The enum's doc comment MUST list a lifecycle's allowed transitions (Data Rule 4). Retire a member with `#deprecated` and its ISO 8601 retirement date. MUST NOT remove it (Data Rule 12).

```tsp
/** DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned. */
enum OrderStatus {
  draft: "DRAFT",
  submitted: "SUBMITTED",
  approved: "APPROVED",
}
```

## Rule 11: Inheritance uses extends, attribute sets use spread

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

## Rule 12: Express constraints with decorators

Every constraint that a decorator can express MUST use it: `@minLength`, `@maxLength`, `@minValue`, `@maxValue`, `@pattern`, `@minItems` or `@maxItems` (Data Rule 15). State any other constraint, and a reference's removal behaviour, in the doc comment with a valid and an invalid example. Express decimal precision with a scalar that extends `Decimal` with its own `@pattern` (Data Rule 13).

## Rule 13: Document and classify every element

- Every namespace, model, property, enum and enum member MUST have a `/** */` doc comment that gives its business definition (Data Rule 19).
- Every model MUST carry `@extension("x-classification", "<LEVEL>")` with a `Classification` level. A property with a different level MUST override it (Data Rule 17).
- Properties SHOULD carry `@example` values.

## Rule 14: Number protobuf fields

Every property of a model emitted as protobuf MUST carry `@field(n)`. Number a model's own properties from 1 to 999, and attribute-set properties from 1000 (`rules/data/design/protobuf_rules.md` Rule 12). MUST NOT change a number once released.

## Rule 15: Retire with #deprecated

Retire a property, model or enum member with `#deprecated` and its ISO 8601 retirement date (Data Rule 18). Remove it only when API Rule 15 in `rules/api/design/general_rules.md` allows. Every new property in a command model MUST be optional.
