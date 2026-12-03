---
paths:
  - "**/*.tsp"
---

# TypeSpec Rules

These rules apply to every `.tsp` file that defines a data model. They implement `rules/data/design/general_rules.md` and the data design technology files in TypeSpec. Those files and `rules/data/implementation/general_rules.md` win in any conflict. MUST, SHOULD and MAY are used as defined in `rules/api/design/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`.

TypeSpec case: `PascalCase` namespaces, models, enums, unions and scalars. `camelCase` properties and enum member names. Enum values are `UPPER_SNAKE_CASE` strings.

## Rule 1: Use the shared scalars, not the built-in date and number types

Every identifier MUST use `Uuid`, every date and time `Date`, `DateTime` or `Duration`, and every exact decimal `Decimal`. All are defined once in the shared kernel (Rule 2) as strings with a `@pattern`. MUST NOT use `utcDateTime`, `offsetDateTime`, `plainDate`, `duration`, `decimal`, `numeric` or any `float` type, because they emit `Z` suffixes, epoch numbers or binary numbers.

```tsp
@format("uuid")
@pattern("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
scalar Uuid extends string;

@pattern("^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$")
scalar DateTime extends string;
```

## Rule 2: One namespace per bounded context

- Each bounded context MUST have its own namespace and folder, such as `Example.Sales` in `sales/` (Data Rule 8).
- A context MUST reference only its own types and those of the shared kernel namespace `Example.Shared`.
- `Example.Shared` MUST hold the shared scalars and `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` (Data Rule 7).
- A namespace that is emitted as protobuf MUST carry `@package`, such as `@package(#{ name: "example.sales.v1" })`.

## Rule 3: Mark optional attributes with `?`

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

## Rule 4: Declare commands, queries and events on their own

Command, query and event models MUST be declared property by property. MUST NOT derive them from an entity model with `is`, a spread or a template such as `OmitProperties`, because a change to the entity would silently change the contract (Data Rule 8).

## Rule 5: Enums carry explicit values

Every enum member MUST have an explicit `UPPER_SNAKE_CASE` string value. The enum's doc comment MUST list a lifecycle's allowed transitions (Data Rule 4). Retire a member with `#deprecated` and its ISO 8601 retirement date. MUST NOT remove it (Data Rule 12).

```tsp
/** DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned. */
enum OrderStatus {
  draft: "DRAFT",
  submitted: "SUBMITTED",
  approved: "APPROVED",
}
```

## Rule 6: Inheritance uses extends, attribute sets use spread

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

## Rule 7: Express constraints with decorators

Every constraint that a decorator can express MUST use it: `@minLength`, `@maxLength`, `@minValue`, `@maxValue`, `@pattern`, `@minItems` or `@maxItems` (Data Rule 15). State any other constraint, and a reference's removal behaviour, in the doc comment with a valid and an invalid example. Express decimal precision with a scalar that extends `Decimal` with its own `@pattern` (Data Rule 13).

## Rule 8: Document and classify every element

- Every namespace, model, property, enum and enum member MUST have a `/** */` doc comment that gives its business definition (Data Rule 19).
- Every model MUST carry `@extension("x-classification", "<LEVEL>")` with a `Classification` level. A property with a different level MUST override it (Data Rule 17).
- Properties SHOULD carry `@example` values.

## Rule 9: Number protobuf fields

Every property of a model emitted as protobuf MUST carry `@field(n)`. Number a model's own properties from 1 to 999, and attribute-set properties from 1000 (protobuf data Rule 12). MUST NOT change a number once released.

## Rule 10: Retire with #deprecated

Retire a property, model or enum member with `#deprecated` and its ISO 8601 retirement date (Data Rule 18). Remove it only when API Rule 15 in `rules/api/design/general_rules.md` allows. Every new property in a command model MUST be optional.
