---
paths:
  - "**/*.proto"
  - "**/buf.yaml"
---

# Protobuf Rules

These rules apply to every proto3 schema used for gRPC or another protobuf transport. They apply `rules/api/design/general_rules.md` to protobuf. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined there. "General Rule n" refers to that file.

Protobuf case: `PascalCase` messages, services, RPCs and enums. `snake_case` fields. `UPPER_SNAKE_CASE` enum values, prefixed with the enum name.

## Rule 1: Pass buf lint and buf breaking

Every module MUST pass `buf lint` and `buf breaking` in CI with this configuration. The three exceptions allow the command and query message names in Rules 3 and 4.

```yaml
version: v2
lint:
  use: [STANDARD]
  except: [RPC_REQUEST_STANDARD_NAME, RPC_RESPONSE_STANDARD_NAME, RPC_REQUEST_RESPONSE_UNIQUE]
breaking:
  use: [FILE]
```

## Rule 2: Identifiers are validated UUID strings

Identifiers MUST be `string` fields validated with `buf.validate`. An ID field MUST NOT be `optional`. The server MUST reject an invalid value with `INVALID_ARGUMENT`.

```proto
string order_id = 1 [(buf.validate.field).string.uuid = true];
```

## Rule 3: Commands and queries use separate services

Commands MUST be in a service named `<Entity>CommandService` and queries in one named `<Entity>QueryService`. The two services MUST NOT share messages.

```proto
service OrderCommandService {
  // Outcome events: OrderEventService.StreamOrderEvents (Rule 6)
  rpc PlaceOrderCommand(PlaceOrderCommand) returns (CommandAccepted);
}
service OrderQueryService {
  rpc OrderByIdQuery(OrderByIdQuery) returns (OrderByIdQueryResponse);
}
```

## Rule 4: Commands return CommandAccepted

Every command RPC MUST return `CommandAccepted` and nothing else. A command refused before acceptance returns a gRPC error (Rule 12).

```proto
message CommandAccepted {
  string correlation_id = 1 [(buf.validate.field).string.uuid = true];
  string accepted_at = 2;  // ISO 8601 date-time pattern, see Rule 8
}
```

## Rule 5: Queries are unary

A query MUST be a unary RPC that returns its data. A missing entity MUST return `NOT_FOUND`.

## Rule 6: Every command has outcome events

Each command MUST have a success event and a failure event message, each with `correlation_id`. Failure events SHOULD carry a stable `code` and a `message`. Events MUST be delivered by a server-streaming RPC that takes the entity ID (general Rule 6) or by a message broker, named in a comment on the command service (Rule 3).

```proto
message OrderPlacedEvent {
  string correlation_id = 1 [(buf.validate.field).string.uuid = true];
  string order_id = 2 [(buf.validate.field).string.uuid = true];
}
message OrderPlacementFailedEvent {
  string correlation_id = 1 [(buf.validate.field).string.uuid = true];
  string order_id = 2 [(buf.validate.field).string.uuid = true];
  string code = 3;  // stable, such as "CUSTOMER_BLOCKED"
  string message = 4;
}
```

## Rule 7: Partial updates use field presence

- Every scalar and message field except the ID MUST be `optional`. Detect what changed by field presence.
- MUST NOT use `0` or `""` to mean "not set".
- Change a `repeated` or `map` field with its own command, such as `AddOrderLineCommand`, because proto3 cannot mark them `optional`.
- MUST NOT use `FieldMask` in commands. Use field presence.

```proto
message UpdateOrderDetailsCommand {
  string order_id = 1 [(buf.validate.field).string.uuid = true];
  optional string title = 2;
  optional int64 expected_version = 3;
}
```

## Rule 8: Dates and times are validated strings

MUST NOT use `google.protobuf.Timestamp`, `google.protobuf.Duration` or `google.type.Date` across the API boundary, because they carry no offset. MUST use `string` fields with a `buf.validate` pattern from this table. Patterns are shown as written in a `.proto` string literal.

| Type | Pattern |
|------|---------|
| Date-time | `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?[+-][0-9]{2}:[0-9]{2}$` |
| Date | `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| Duration | `^P([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T([0-9]+H)?([0-9]+M)?([0-9]+(\\.[0-9]+)?S)?)?$` |

```proto
string placed_at = 3 [(buf.validate.field).string.pattern =
  "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\\.[0-9]+)?[+-][0-9]{2}:[0-9]{2}$"];
```

## Rule 9: Enums reserve 0 as UNSPECIFIED

Value `0` MUST be `<ENUM>_UNSPECIFIED`. A required enum field MUST reject `0` and undefined values. MUST NOT renumber or reuse an enum value.

```proto
OrderStatus status = 4 [(buf.validate.field).enum = {defined_only: true, not_in: [0]}];
```

## Rule 10: Lists use token pagination

A list that can grow MUST take `page_size` and an opaque `page_token`, and return `next_page_token`. An empty `next_page_token` marks the last page. The server MUST clamp `page_size` to a maximum stated in the field's comment.

## Rule 11: Money is a decimal string with a currency

Money MUST be a `Money` message with a validated decimal `amount` and an ISO 4217 `currency_code`. MUST NOT use `float`, `double` or `google.type.Money`.

```proto
message Money {
  string amount = 1 [(buf.validate.field).string.pattern = "^-?[0-9]+(\\.[0-9]+)?$"];
  string currency_code = 2 [(buf.validate.field).string.pattern = "^[A-Z]{3}$"];
}
```

## Rule 12: Refusals use gRPC status codes, failures use events

A refused request MUST return a gRPC status with `google.rpc.Status` and `ErrorInfo`, with the stable code in `ErrorInfo.reason`. A failure after a command is accepted, including a stale `expected_version`, MUST be a failure event (Rule 6), not a gRPC error.

| Status | Use |
|--------|-----|
| `INVALID_ARGUMENT` | Input fails validation, or a command has no changed field |
| `UNAUTHENTICATED` | Caller is not authenticated |
| `PERMISSION_DENIED` | Caller may not perform the operation |
| `NOT_FOUND` | Query entity does not exist |
| `ALREADY_EXISTS` | Create command reuses an ID with different content (general Rule 2) |
| `FAILED_PRECONDITION` | Command breaks a business rule checked before acceptance |

## Rule 13: Evolve safely

- The package MUST end in a version, such as `example.orders.v1`.
- MUST NOT reuse a field number.
- A removed field MUST be marked `reserved`, both number and name.
- A retired field MUST be marked `[deprecated = true]`, with its ISO 8601 retirement date in a comment.
