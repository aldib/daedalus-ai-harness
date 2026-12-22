---
paths:
  - "**/*.{graphql,gql}"
---

# GraphQL Schema Rules

These rules apply to every GraphQL schema. They apply `rules/api/design/general_rules.md` to GraphQL. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/design/general_rules.md`.

GraphQL case: `PascalCase` for types, `camelCase` for fields and arguments, `UPPER_SNAKE_CASE` for enum values.

## Rule 1: Declare custom scalars for identifiers, times and decimals

Declare `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval` and `Decimal` scalars, each with a `@specifiedBy` URL or a description of its format. Define them once, in the shared kernel schema (`rules/data/design/graphql_rules.md` Rule 1), with the formats of `rules/api/design/general_rules.md` Rule 16. Use `Uuid` for every identifier. MUST NOT use the built-in `ID`, because it accepts any string. The server MUST reject a value that breaks its scalar's format, such as a `DateTime` without an offset.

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

Each mutation MUST have a success event type and a failure event type, joined in an outcome union. The subscription field MUST take the entity ID, so a client can subscribe before it sends the mutation (general Rule 6).

```graphql
type OrderPlacedEvent { correlationId: Uuid! orderId: Uuid! }
type OrderPlacementFailedEvent { correlationId: Uuid! orderId: Uuid! code: String! message: String! }
union OrderOutcomeEvent = OrderPlacedEvent | OrderPlacementFailedEvent
type Subscription {
  orderOutcomeEvent(orderId: Uuid!): OrderOutcomeEvent!
}
```

## Rule 6: Partial update fields are nullable but reject null

In an update command, every field except the ID MUST be nullable, so it can be left out. The server MUST reject an explicit `null`, because clearing uses a dedicated command (general Rule 7).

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

MUST NOT version the schema. Add fields, and retire a field with `@deprecated` and an ISO 8601 retirement date. Remove it only after that date (general Rule 15).

```graphql
oldField: String @deprecated(reason: "Use newField. Retires 2027-06-30.")
```
