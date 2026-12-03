# GraphQL Schema Rules

These rules apply to every GraphQL schema. They apply `api-design-general-principles.md` to GraphQL. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined there.

GraphQL case: `PascalCase` for types, `camelCase` for fields and arguments, `UPPER_SNAKE_CASE` for enum values.

## Rule 1: Use scalars for identifiers and times

Declare a `UUID` scalar and use it for every identifier. MUST NOT use the built-in `ID`. Declare `Date`, `DateTime`, `Duration` and `DateInterval` scalars. The server MUST reject a `DateTime` without an offset.

```graphql
scalar UUID
scalar DateTime   # 2026-12-03T15:30:00+01:00
```

## Rule 2: Keep Query and Mutation apart

`Query` holds queries only. `Mutation` holds commands only. A `Query` resolver MUST NOT change state.

## Rule 3: Mutations take a command and return CommandAccepted

Each mutation takes one `command` argument and MUST return `CommandAccepted!`. It MUST NOT return the entity or wait for the change.

```graphql
type CommandAccepted {
  correlationId: UUID!
  acceptedAt: DateTime!
}
type Mutation {
  placeOrderCommand(command: PlaceOrderCommand!): CommandAccepted!
}
```

Create commands MUST carry the client-supplied entity ID, as in `orderId: UUID!`.

## Rule 4: Queries return data

Query fields end in `Query` and return data in the same response. Fetch by ID with a `UUID!` argument.

```graphql
type Query {
  orderByIdQuery(orderId: UUID!): Order
}
```

## Rule 5: Subscriptions deliver outcome events

Each mutation MUST have a success event type and a failure event type, both with `correlationId`. Clients subscribe by correlation ID.

```graphql
type OrderPlacedEvent { correlationId: UUID! orderId: UUID! }
type OrderPlacementFailedEvent { correlationId: UUID! code: String! message: String! }
union OrderPlacementOutcomeEvent = OrderPlacedEvent | OrderPlacementFailedEvent
type Subscription {
  orderPlacementOutcomeEvent(correlationId: UUID!): OrderPlacementOutcomeEvent!
}
```

## Rule 6: Partial update commands

In an update command, every field except the ID MUST be optional. An absent field is unchanged. To clear a field, use an explicit command such as `ClearOrderNoteCommand`.

```graphql
input UpdateOrderDetailsCommand {
  orderId: UUID!
  title: String
  expectedVersion: Int
}
```

## Rule 7: Nullability is deliberate

Fields are non-null by default. Make a field nullable only when its absence is a documented state. Lists SHOULD be `[Item!]!`.

## Rule 8: Enums and pagination

Fixed value sets MUST be enums. Lists that can grow MUST use cursor connections (`first`, `after`, `edges`, `node`, `pageInfo`). MUST NOT use offset pagination.

## Rule 9: Money type

Use a `Money` type with a `Decimal` amount and a currency code. MUST NOT use `Float` for money.

## Rule 10: Errors and evolution

Put a stable `code` in the error `extensions`. MUST NOT version the schema. Add fields, and retire them with `@deprecated` and an ISO 8601 date.

```graphql
oldField: String @deprecated(reason: "Use newField. Retires 2027-06-30.")
```