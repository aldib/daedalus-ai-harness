---
paths:
  - "**/*.proto"
  - "**/buf.yaml"
applyTo: "**/*.proto,**/buf.yaml"
---

# Protobuf Rules

These rules apply to every proto3 schema used for gRPC or another protobuf transport. They apply `rules/api/design/general_rules.md` to protobuf. That file wins in any conflict. It owns the rules on UUIDs, ISO 8601, suffixes, money, errors and data modelling, so they are not repeated here. Rules 1 to 13 cover the contract, and Rules 14 to 27 the data model. General Rules 17, 18, 21, 25 and 32 need no protobuf-specific form and apply as written. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/design/general_rules.md`.

Protobuf case: `PascalCase` messages, services, RPCs and enums. `snake_case` fields. `UPPER_SNAKE_CASE` enum values, prefixed with the enum name.

## Rule 1: Pass buf lint and buf breaking

Every module MUST pass `buf lint` and `buf breaking` with this configuration. `COMMENTS` enforces the leading comments that Rule 26 requires. The three exceptions allow the command and query message names in Rules 3 and 4.

```yaml
version: v2
lint:
  use: [STANDARD, COMMENTS]
  except: [RPC_REQUEST_STANDARD_NAME, RPC_RESPONSE_STANDARD_NAME, RPC_REQUEST_RESPONSE_UNIQUE]
breaking:
  use: [FILE]
```

## Rule 2: Identifiers are validated UUID strings

Identifiers MUST be `string` fields validated with `buf.validate`, using its built-in `uuid` check (General Rule 16). An ID field MUST NOT be `optional`. The server MUST reject an invalid value with `INVALID_ARGUMENT`.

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

Each command MUST have a success event and a failure event message, each with `correlation_id`. Failure events SHOULD carry a stable `code` and a `message`. Events MUST be delivered by a server-streaming RPC that takes the entity ID (General Rule 6) or by a message broker, named in a comment on the command service (Rule 3).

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

MUST NOT use `google.protobuf.Timestamp`, `google.protobuf.Duration` or `google.type.Date` across the API boundary, because they carry no offset. MUST use `string` fields with the `buf.validate` pattern from General Rule 16, which covers `Date`, `DateTime` and `Duration`. Add the pattern to each field.

```proto
string placed_at = 3 [(buf.validate.field).string.pattern =
  "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$"];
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
  string amount = 1 [(buf.validate.field).string.pattern = "^-?[0-9]+([.][0-9]+)?$"];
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
| `ALREADY_EXISTS` | Create command reuses an ID with different content (General Rule 2) |
| `FAILED_PRECONDITION` | Command breaks a business rule checked before acceptance |

## Rule 13: Evolve safely

- The package MUST end in a version, such as `example.orders.v1`.
- MUST NOT reuse a field number.
- A removed field MUST be marked `reserved`, both number and name.
- A retired field MUST be marked `[deprecated = true]`, with its ISO 8601 retirement date in a comment.

# Data Model Rules

## Rule 14: One package per bounded context

- Each bounded context MUST own its package, such as `example.sales.v1`. MUST NOT import another context's package (General Rule 24).
- The shared kernel (General Rule 23) MUST be one package, such as `example.shared.v1`, imported by every context. It also declares the custom options of Rule 24. `Auditable` is the exception: protobuf has no mixins, so its fields are copied into each message that uses it (Rule 27).

## Rule 15: Entities are referenced by ID, components are embedded

Protobuf cannot navigate a graph, so map it as General Rule 37 sets out.

- A reference to an entity, in any context or message, MUST be a UUID `string` field named `<role>_id`. Its leading comment MUST name the entity, the RPC that reads it and the cardinality of both sides.
- A component or value object MUST be embedded as a message field, such as `lines`.
- MUST NOT carry a to-many entity reference, such as `Party.orders`. Offer a list RPC filtered by the owner's ID instead.

```proto
// The Party that buys, read with PartyQueryService.PartyByIdQuery. One Party buys zero or more Orders.
string buyer_id = 2 [(buf.validate.field).string.uuid = true];
repeated OrderLine lines = 3;  // component
```

## Rule 16: A lifecycle is one enum field

A lifecycle MUST be one required enum field named `status`, validated as Rule 9 requires (General Rule 20). The enum's leading comment MUST list the allowed transitions. Record each transition in a history message (Rule 19).

```proto
// ORDER_STATUS_DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned.
enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED = 0;
  ORDER_STATUS_DRAFT = 1;
  ORDER_STATUS_SUBMITTED = 2;
  ORDER_STATUS_APPROVED = 3;
}
```

## Rule 17: Map missing data

- A scalar attribute marked `?` (General Rule 22) MUST be `optional`. A message field marked `?` needs no keyword.
- A required message field MUST set `(buf.validate.field).required = true`, because message fields can always be unset.
- A required string MUST set `min_len: 1`, because proto3 cannot tell an unset string from `""`.
- A `repeated` or `map` field MUST NOT be marked `?`.
- Where the reason for absence matters, add a `<field>_missing_reason` field of type `MissingReason`.

```proto
optional string date_of_birth = 3;  // model: dateOfBirth?: Date
example.shared.v1.MissingReason date_of_birth_missing_reason = 4;
string legal_name = 5 [(buf.validate.field).string.min_len = 1];
```

## Rule 18: Business references carry a pattern

A business reference MUST be its own field with a `buf.validate` pattern (General Rule 26). Each uniqueness rule MUST be stated in the message's leading comment, because protobuf cannot express it.

```proto
// Unique: one ACTIVE Subscription per customer_id and plan_id.
message Subscription { ... }
```

## Rule 19: Model time, history and audit

- Validity MUST use `effective_from` and an `optional` `effective_to`, where unset means no end. Recording time MUST use `recorded_at` (General Rule 27). All are strings as Rule 8 requires.
- History MUST be its own message with one entry per change, such as `OrderStatusChange`.
- An audited message MUST include the shared `Auditable` fields, numbered from 1000 (Rule 25).

## Rule 20: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum (General Rule 28). Retire a value with `[deprecated = true]` and its ISO 8601 retirement date in a comment. MUST NOT remove it or reuse its number.
- A set the business maintains MUST be an entity message with an ID, `code`, `name`, `status` and `effective_to`. Refer to it by ID (Rule 15).

## Rule 21: Value objects carry units and precision

A value object MUST be a message with no ID field (General Rule 29). A measured number MUST pair its value with a unit enum. A decimal string MUST limit its decimal places in its pattern, and its comment MUST state the rounding.

```proto
message Weight {
  // Rounded half-even.
  string value = 1 [(buf.validate.field).string.pattern = "^[0-9]+([.][0-9]{1,3})?$"];
  WeightUnit unit = 2 [(buf.validate.field).enum = {defined_only: true, not_in: [0]}];
}
```

## Rule 22: No untyped fields

MUST NOT use `google.protobuf.Struct`, `Value` or `Any`, or a `string` or `bytes` field that holds structured data (General Rules 18, 30). A `map` MUST use a typed value, and SHOULD constrain its keys with `(buf.validate.field).map.keys`. MUST NOT add a field for a derived value unless its comment gives a reason to store it.

## Rule 23: Express constraints with buf.validate

Every constraint that `buf.validate` can express MUST use it, including a CEL rule for a cross-field constraint (General Rule 31). Any other constraint MUST be stated in a comment with a valid and an invalid example. A reference field's comment MUST state its removal behaviour: block, cascade or retain.

```proto
message Subscription {
  option (buf.validate.message).cel = {
    id: "effective_range"
    message: "effective_to must not be before effective_from"
    expression: "!has(this.effective_to) || this.effective_to >= this.effective_from"
  };
}
```

## Rule 24: Classify and mark the kind with custom options

Every message MUST set `(example.shared.v1.default_classification)` (General Rule 33). A field with a different level MUST set `(example.shared.v1.classification)`. Every message MUST set `(example.shared.v1.data_kind)` with a `DataKind` value (General Rule 29).

```proto
extend google.protobuf.MessageOptions { Classification default_classification = 50001; }
extend google.protobuf.MessageOptions { DataKind data_kind = 50002; }
extend google.protobuf.FieldOptions { Classification classification = 50001; }

message Party {
  option (example.shared.v1.default_classification) = CLASSIFICATION_INTERNAL;
  option (example.shared.v1.data_kind) = DATA_KIND_ENTITY;
  optional string date_of_birth = 3 [(example.shared.v1.classification) = CLASSIFICATION_PERSONAL];
}
```

## Rule 25: Number new fields in order

Number a message's own fields from 1 to 999, in the order the attributes appear in the model (General Rule 34). Number attribute-set fields from 1000, so they never collide with a message's own fields. Give a new field the next unused number. MUST NOT renumber an existing field. Retire and reserve fields as Rule 13 requires.

## Rule 26: Comment every element

Every message, field, enum, enum value, service and RPC MUST have a leading comment that gives its business definition (General Rule 35). The owner is the context that owns the package (Rule 14). The `COMMENTS` lint rules in Rule 1 check this.

## Rule 27: Map inheritance to a required oneof

A parent type (General Rule 36) MUST be a message that holds the shared fields and a `oneof` of variant messages. The `oneof` case replaces the discriminator enum and MUST be required. An attribute set's fields are copied into each message that uses it, numbered from 1000 (Rule 25). MUST NOT hold an entity message in a field only to borrow its fields.

```proto
message Payment {
  string payment_id = 1 [(buf.validate.field).string.uuid = true];
  example.shared.v1.Money amount = 2 [(buf.validate.field).required = true];
  oneof method {
    option (buf.validate.oneof).required = true;
    CardPayment card = 3;
    BankTransferPayment bank_transfer = 4;
  }
}
```
