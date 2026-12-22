---
paths:
  - "**/*.{graphql,gql}"
---

# GraphQL Data Model Rules

These rules apply when you express a data model as a GraphQL schema. They apply `rules/data/design/general_rules.md` to GraphQL, alongside `rules/api/design/graphql_rules.md`. Both of those files win in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`, and "API GraphQL Rule n" to `rules/api/design/graphql_rules.md`. Rule numbers match across the three data technology files. Data Rules 1, 2, 5, 9 and 16 need no GraphQL-specific form and apply as written.

## Rule 1: One schema module per bounded context

- Each bounded context MUST own its schema files. A type MUST NOT be defined in two contexts (Data Rule 8).
- Refer to an entity of another context by an ID field named `<role>Id`, such as `buyerId: Uuid!`, never by its type (Data Rule 3).
- `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` MUST be defined once, in the shared kernel schema `schema/model/shared.graphql` (Data Rule 7). MUST NOT redefine them in a context's files.

## Rule 2: References are named by role, with cardinality

GraphQL navigates a graph, so it keeps the graph of Data Rule 3. Within a context, an entity reference MUST be a field of the referenced type, named by its role, such as `buyer: Party!`. A component is a field of its type too, such as `lines: [OrderLine!]!`. A to-many inverse reference, such as `Party.orders`, MUST be a connection (API GraphQL Rule 8). A reference inside a command `input` MUST be an ID named `<role>Id`. The description MUST state the cardinality of both sides.

```graphql
type Order { "The party that buys. One Party buys zero or more Orders." buyer: Party! }
input PlaceOrderCommand { buyerId: Uuid! }
```

## Rule 3: A lifecycle is one enum field

A lifecycle MUST be one non-null enum field named `status` (Data Rule 4). The enum's description MUST list the allowed transitions. Record each transition in a history type (Rule 6).

```graphql
"DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned."
enum OrderStatus { DRAFT SUBMITTED APPROVED }
```

## Rule 4: Map missing data

- An attribute marked `?` (Data Rule 6) MUST be a nullable field. Every other attribute MUST be non-null.
- A collection MUST NOT be marked `?`, and MUST be `[Item!]!`.
- The server MUST reject an empty string for a non-null `String`.
- Where the reason for absence matters, add a nullable `<field>MissingReason: MissingReason` field.

```graphql
type Party {
  dateOfBirth: Date                       # model: dateOfBirth?: Date
  dateOfBirthMissingReason: MissingReason
  contactPoints: [ContactPoint!]!
}
```

## Rule 5: Business references are validated scalars

A business reference MUST be its own field, typed with a custom scalar that validates it, such as `CompanyRegistrationNumber` (Data Rule 10). Each uniqueness rule MUST be stated in the type's description.

```graphql
"Unique: one ACTIVE Subscription per customerId and planId."
type Subscription { subscriptionId: Uuid! customerId: Uuid! planId: Uuid! status: SubscriptionStatus! }
```

## Rule 6: Model time, history and audit

- Validity MUST use `effectiveFrom` and a nullable `effectiveTo`, where absence means no end. Recording time MUST use `recordedAt` (Data Rule 11).
- History MUST be its own type with one entry per change, such as `OrderStatusChange`.
- An audited type MUST implement the shared `Auditable` interface.

```graphql
interface Auditable { createdAt: DateTime! createdBy: Uuid! lastChangedAt: DateTime! lastChangedBy: Uuid! }
type OrderStatusChange {
  toStatus: OrderStatus! reason: String! changedBy: Uuid! effectiveAt: DateTime! recordedAt: DateTime!
}
```

## Rule 7: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum (Data Rule 12). Retire a value with `@deprecated` and an ISO 8601 date. MUST NOT remove it.
- A set the business maintains MUST be an entity type with an ID, `code`, `name`, `status` and `effectiveTo`. Refer to it by role (Rule 2).

```graphql
enum OrderChannel { WEB PHONE FAX @deprecated(reason: "Retired 2026-06-30.") }
```

## Rule 8: Value objects carry units and precision

A value object MUST be a type with no ID field (Data Rule 13). A measured number MUST pair its value with a unit enum. The description of every `Decimal` field MUST state its precision and rounding.

```graphql
type Weight {
  "Three decimal places, rounded half-even."
  value: Decimal!
  unit: WeightUnit!
}
```

## Rule 9: No untyped fields

MUST NOT use a `JSON`, `Object` or `Any` scalar, or a `String` that holds structured data (Data Rules 2, 14). Model the structure as types. A derived value MUST be computed by its resolver, unless the field's description gives a reason to store it.

## Rule 10: State constraints in descriptions and enforce them in the server

GraphQL has no constraint keywords. The server MUST enforce every constraint, and custom scalars SHOULD carry the format checks (Data Rule 15). The field description MUST state each constraint with a valid and an invalid example. A reference field's description MUST state its removal behaviour: block, cascade or retain.

```graphql
"Quantity ordered, 1 to 999. Valid: 3. Invalid: 0."
quantity: Int!
```

## Rule 11: Classify and mark the kind with directives

Every type MUST carry `@classification` (Data Rule 17). A field with a different level MUST override it. Every object, interface and input type MUST carry `@dataKind` with a `DataKind` value (Data Rule 13).

```graphql
directive @classification(level: Classification!)
  on OBJECT | INPUT_OBJECT | FIELD_DEFINITION | INPUT_FIELD_DEFINITION
directive @dataKind(kind: DataKind!) on OBJECT | INTERFACE | INPUT_OBJECT
type Party @classification(level: INTERNAL) @dataKind(kind: ENTITY) {
  dateOfBirth: Date @classification(level: PERSONAL)
}
```

## Rule 12: New input fields are optional

A new field on an `input` type MUST be nullable or have a default value, so existing clients keep working (Data Rule 18). Retire fields as API GraphQL Rule 11 requires.

## Rule 13: Describe every element

Every type, field, argument, enum and enum value MUST have a description that gives its business definition (Data Rule 19). The owner is the context that owns the file (Rule 1). The workflow's lint step checks this.

## Rule 14: Map inheritance and attribute sets to interfaces

A parent type and an attribute set (Data Rule 20) MUST each be an `interface`. Each variant MUST implement its parent and expose the discriminator enum as a non-null field. MUST NOT add a field of an entity type only to borrow its fields.

```graphql
interface Payment { paymentId: Uuid! method: PaymentMethod! amount: Money! }
type CardPayment implements Payment & Auditable {
  paymentId: Uuid! method: PaymentMethod! amount: Money! cardLastFour: String!
  createdAt: DateTime! createdBy: Uuid! lastChangedAt: DateTime! lastChangedBy: Uuid!
}
```
