---
paths:
  - "**/*.{graphql,gql}"
---

# GraphQL Schema Rules

These rules apply to every GraphQL schema. They apply `rules/api/design/general_rules.md` to GraphQL. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money, errors and data modelling, so they are not repeated here. Rules 1 to 11 cover the contract, and Rules 12 to 25 the data model. General Rules 17, 18, 21, 25 and 32 need no GraphQL-specific form and apply as written. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/design/general_rules.md`.

GraphQL case: `PascalCase` for types, `camelCase` for fields and arguments, `UPPER_SNAKE_CASE` for enum values.

## Rule 1: Declare custom scalars for identifiers, times and decimals

Declare `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval` and `Decimal` scalars, each with a `@specifiedBy` URL or a description of its format. Define them once, in the shared kernel schema (Rule 12), with the formats of General Rule 16. Use `Uuid` for every identifier. MUST NOT use the built-in `ID`, because it accepts any string. The server MUST reject a value that breaks its scalar's format, such as a `DateTime` without an offset.

```graphql
scalar Uuid @specifiedBy(url: "https://www.rfc-editor.org/rfc/rfc9562")
"ISO 8601 date-time with a ±hh:mm offset, such as 2026-12-03T15:30:00+01:00"
scalar DateTime
"Decimal number serialised as a string, such as \"19.99\""
scalar Decimal
```

## Rule 2: Keep Query and Mutation apart

`Query` MUST hold only queries, and `Mutation` MUST hold only commands.

## Rule 3: Mutations take a command and return CommandAccepted

Each mutation MUST take one `command` argument and return `CommandAccepted!`. It MUST NOT return the entity or wait for the change.

```graphql
type CommandAccepted {
  correlationId: Uuid!
  acceptedAt: DateTime!
}
type Mutation {
  placeOrderCommand(command: PlaceOrderCommand!): CommandAccepted!
}
```

## Rule 4: Queries fetch by ID and return null when missing

Fetch by ID with a `Uuid!` argument. A missing entity MUST return `null`, not an error.

```graphql
type Query {
  orderByIdQuery(orderId: Uuid!): Order
}
```

## Rule 5: Subscriptions deliver outcome events by entity ID

Each mutation MUST have a success event type and a failure event type, joined in an outcome union. The subscription field MUST take the entity ID, so a client can subscribe before it sends the mutation (General Rule 6).

```graphql
type OrderPlacedEvent { correlationId: Uuid! orderId: Uuid! }
type OrderPlacementFailedEvent { correlationId: Uuid! orderId: Uuid! code: String! message: String! }
union OrderOutcomeEvent = OrderPlacedEvent | OrderPlacementFailedEvent
type Subscription {
  orderOutcomeEvent(orderId: Uuid!): OrderOutcomeEvent!
}
```

## Rule 6: Partial update fields are nullable but reject null

In an update command, every field except the ID MUST be nullable, so it can be left out. The server MUST reject an explicit `null`, because clearing uses a dedicated command (General Rule 7).

```graphql
input UpdateOrderDetailsCommand {
  orderId: Uuid!
  title: String
  expectedVersion: Int
}
```

## Rule 7: Output fields are non-null by default

An output field MUST be non-null unless its absence is a documented state, described in the field's description. Lists MUST be `[Item!]!`.

## Rule 8: Lists use cursor connections

A list that can grow MUST be a connection with `first`, `after`, `edges { cursor node }` and `pageInfo { hasNextPage endCursor }`. The server MUST cap `first` at a maximum stated in the field's description. MUST NOT use offset pagination, because it skips or repeats items when data changes.

```graphql
type Query {
  "Returns at most 100 orders per page."
  ordersByCustomerQuery(customerId: Uuid!, first: Int = 20, after: String): OrderConnection!
}
```

## Rule 9: Money uses a Money type

Money MUST be a `Money` type with a `Decimal` amount and a `currencyCode`. MUST NOT use `Float` for money.

```graphql
type Money { amount: Decimal! currencyCode: String! }
```

## Rule 10: Errors carry a code in extensions

Every error MUST carry a stable `code` in `extensions`, next to GraphQL's `message`. A refused mutation returns an error and no `CommandAccepted`.

```json
{ "errors": [{ "message": "orderId is not a valid UUID.", "extensions": { "code": "INVALID_ORDER_ID" } }] }
```

## Rule 11: Evolve without versions

MUST NOT version the schema. Add fields, and retire a field with `@deprecated` and an ISO 8601 retirement date. Remove it only after that date (General Rule 15).

```graphql
oldField: String @deprecated(reason: "Use newField. Retires 2027-06-30.")
```

# Data Model Rules

## Rule 12: One schema module per bounded context

- Each bounded context MUST own its schema files. A type MUST NOT be defined in two contexts (General Rule 24).
- Refer to an entity of another context by an ID field named `<role>Id`, such as `buyerId: Uuid!`, never by its type (General Rule 19).
- `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` MUST be defined once, in the shared kernel schema `schema/model/shared.graphql` (General Rule 23). MUST NOT redefine them in a context's files.

## Rule 13: References are named by role, with cardinality

GraphQL navigates a graph, so it keeps the graph of General Rule 19. Within a context, an entity reference MUST be a field of the referenced type, named by its role, such as `buyer: Party!`. A component is a field of its type too, such as `lines: [OrderLine!]!`. A to-many inverse reference, such as `Party.orders`, MUST be a connection (Rule 8). A reference inside a command `input` MUST be an ID named `<role>Id`. The description MUST state the cardinality of both sides.

```graphql
type Order { "The party that buys. One Party buys zero or more Orders." buyer: Party! }
input PlaceOrderCommand { buyerId: Uuid! }
```

## Rule 14: A lifecycle is one enum field

A lifecycle MUST be one non-null enum field named `status` (General Rule 20). The enum's description MUST list the allowed transitions. Record each transition in a history type (Rule 17).

```graphql
"DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned."
enum OrderStatus { DRAFT SUBMITTED APPROVED }
```

## Rule 15: Map missing data

- An attribute marked `?` (General Rule 22) MUST be a nullable field. Every other attribute MUST be non-null.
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

## Rule 16: Business references are validated scalars

A business reference MUST be its own field, typed with a custom scalar that validates it, such as `CompanyRegistrationNumber` (General Rule 26). Each uniqueness rule MUST be stated in the type's description.

```graphql
"Unique: one ACTIVE Subscription per customerId and planId."
type Subscription { subscriptionId: Uuid! customerId: Uuid! planId: Uuid! status: SubscriptionStatus! }
```

## Rule 17: Model time, history and audit

- Validity MUST use `effectiveFrom` and a nullable `effectiveTo`, where absence means no end. Recording time MUST use `recordedAt` (General Rule 27).
- History MUST be its own type with one entry per change, such as `OrderStatusChange`.
- An audited type MUST implement the shared `Auditable` interface.

```graphql
interface Auditable { createdAt: DateTime! createdBy: Uuid! lastChangedAt: DateTime! lastChangedBy: Uuid! }
type OrderStatusChange {
  toStatus: OrderStatus! reason: String! changedBy: Uuid! effectiveAt: DateTime! recordedAt: DateTime!
}
```

## Rule 18: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum (General Rule 28). Retire a value with `@deprecated` and an ISO 8601 date. MUST NOT remove it.
- A set the business maintains MUST be an entity type with an ID, `code`, `name`, `status` and `effectiveTo`. Refer to it by role (Rule 13).

```graphql
enum OrderChannel { WEB PHONE FAX @deprecated(reason: "Retired 2026-06-30.") }
```

## Rule 19: Value objects carry units and precision

A value object MUST be a type with no ID field (General Rule 29). A measured number MUST pair its value with a unit enum. The description of every `Decimal` field MUST state its precision and rounding.

```graphql
type Weight {
  "Three decimal places, rounded half-even."
  value: Decimal!
  unit: WeightUnit!
}
```

## Rule 20: No untyped fields

MUST NOT use a `JSON`, `Object` or `Any` scalar, or a `String` that holds structured data (General Rules 18, 30). Model the structure as types. A derived value MUST be computed by its resolver, unless the field's description gives a reason to store it.

## Rule 21: State constraints in descriptions and enforce them in the server

GraphQL has no constraint keywords. The server MUST enforce every constraint, and custom scalars SHOULD carry the format checks (General Rule 31). The field description MUST state each constraint with a valid and an invalid example. A reference field's description MUST state its removal behaviour: block, cascade or retain.

```graphql
"Quantity ordered, 1 to 999. Valid: 3. Invalid: 0."
quantity: Int!
```

## Rule 22: Classify and mark the kind with directives

Every type MUST carry `@classification` (General Rule 33). A field with a different level MUST override it. Every object, interface and input type MUST carry `@dataKind` with a `DataKind` value (General Rule 29).

```graphql
directive @classification(level: Classification!)
  on OBJECT | INPUT_OBJECT | FIELD_DEFINITION | INPUT_FIELD_DEFINITION
directive @dataKind(kind: DataKind!) on OBJECT | INTERFACE | INPUT_OBJECT
type Party @classification(level: INTERNAL) @dataKind(kind: ENTITY) {
  dateOfBirth: Date @classification(level: PERSONAL)
}
```

## Rule 23: New input fields are optional

A new field on an `input` type MUST be nullable or have a default value, so existing clients keep working (General Rule 34). Retire fields as Rule 11 requires.

## Rule 24: Describe every element

Every type, field, argument, enum and enum value MUST have a description that gives its business definition (General Rule 35). The owner is the context that owns the file (Rule 12). The workflow's lint step checks this.

## Rule 25: Map inheritance and attribute sets to interfaces

A parent type and an attribute set (General Rule 36) MUST each be an `interface`. Each variant MUST implement its parent and expose the discriminator enum as a non-null field. MUST NOT add a field of an entity type only to borrow its fields.

```graphql
interface Payment { paymentId: Uuid! method: PaymentMethod! amount: Money! }
type CardPayment implements Payment & Auditable {
  paymentId: Uuid! method: PaymentMethod! amount: Money! cardLastFour: String!
  createdAt: DateTime! createdBy: Uuid! lastChangedAt: DateTime! lastChangedBy: Uuid!
}
```
