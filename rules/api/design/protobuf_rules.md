# Protobuf Rules

These rules apply to every proto3 schema used for gRPC or another protobuf transport. They apply `api-design-general-principles.md` to protobuf. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money and errors, so they are not repeated here. MUST, SHOULD and MAY are used as defined there.

Protobuf case: `PascalCase` messages, services, RPCs and enums. `snake_case` fields. `UPPER_SNAKE_CASE` enum values, prefixed with the enum name. Use `buf` for linting and breaking-change checks.

## Rule 1: Validate UUID strings

Identifiers MUST be `string` fields validated with `buf.validate`. The server MUST reject an invalid value with `INVALID_ARGUMENT`.

```proto
string order_id = 1 [(buf.validate.field).string.uuid = true];
```

## Rule 2: Separate command and query services

Commands and queries MUST be in separate services and MUST NOT share messages. Create commands carry the client-supplied ID.

```proto
service OrderCommands {
  rpc PlaceOrderCommand(PlaceOrderCommand) returns (CommandAccepted);
}
service OrderQueries {
  rpc OrderByIdQuery(OrderByIdQuery) returns (OrderByIdQueryResponse);
}
```

## Rule 3: Commands return CommandAccepted

Every command RPC MUST return `CommandAccepted` and nothing else. A command refused before acceptance returns a gRPC error.

```proto
message CommandAccepted {
  string correlation_id = 1 [(buf.validate.field).string.uuid = true];
  string accepted_at = 2;  // ISO 8601 with offset, see Rule 7
}
```

## Rule 4: Queries are unary

A query MUST be a unary RPC that returns its data. A missing entity returns `NOT_FOUND`.

## Rule 5: Define outcome events

Define a success and a failure event message for every command, each with `correlation_id`. Deliver them by a server-streaming RPC or a message broker. Document which one you use.

```proto
message OrderPlacedEvent {
  string correlation_id = 1;
  string order_id = 2;
}
```

## Rule 6: Partial update commands

Every field except the ID MUST be `optional`. Use field presence to detect what changed. MUST NOT use `0` or `""` to mean "not set". To clear a field, use an explicit command. MUST NOT use `FieldMask` on a synchronous update RPC.

```proto
message UpdateOrderDetailsCommand {
  string order_id = 1;
  optional string title = 2;
  optional int64 expected_version = 3;
}
```

## Rule 7: Dates are strings

MUST NOT use `google.protobuf.Timestamp` or `Duration` across the API boundary. They carry no offset. Use `string` fields validated with a `buf.validate` pattern for ISO 8601 with `±hh:mm`.

## Rule 8: Enums

Reserve `0` as `<ENUM>_UNSPECIFIED` and reject it where a value is required. Treat existing values as stable.

## Rule 9: Pagination and money

Lists that can grow MUST use `page_size` and an opaque `page_token`. Money MUST be a `Money` message with a decimal string `amount` and a `currency_code`. MUST NOT use `float`, `double` or `google.type.Money`.

## Rule 10: Errors

Use gRPC status codes with `google.rpc.Status` and `ErrorInfo`. Put the stable code in `ErrorInfo.reason`. Use `INVALID_ARGUMENT`, `NOT_FOUND`, `ABORTED` for conflicts and `FAILED_PRECONDITION` for a command that changes nothing.

## Rule 11: Evolve safely

Version the package, such as `example.orders.v1`. Never reuse a field number. Mark removed fields `reserved`, both number and name. Run `buf breaking` in CI. Mark retired fields `[deprecated = true]` with an ISO 8601 date in a comment.