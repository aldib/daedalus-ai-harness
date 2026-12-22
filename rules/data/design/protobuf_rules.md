---
paths:
  - "**/*.proto"
---

# Protobuf Data Model Rules

These rules apply when you express a data model as proto3 messages. They apply `rules/data/design/general_rules.md` to protobuf, alongside `rules/api/design/protobuf_rules.md`. Both of those files win in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Data Rule n" refers to `rules/data/design/general_rules.md`, and "API Protobuf Rule n" to `rules/api/design/protobuf_rules.md`. Rule numbers match across the three data technology files. Data Rules 1, 2, 5, 9 and 16 need no protobuf-specific form and apply as written.

## Rule 1: One package per bounded context

- Each bounded context MUST own its package, such as `example.sales.v1`. MUST NOT import another context's package (Data Rule 8).
- `Money`, `Address`, `Auditable`, `MissingReason` and `Classification` MUST be defined once, in a shared kernel package such as `example.shared.v1`, and be imported (Data Rule 7). MUST NOT redefine them in a context's package.

## Rule 2: Entities are referenced by ID, components are embedded

Protobuf cannot navigate a graph, so map it as Data Rule 21 sets out.

- A reference to an entity, in any context or message, MUST be a UUID `string` field named `<role>_id`. Its leading comment MUST name the entity, the RPC that reads it and the cardinality of both sides.
- A component or value object MUST be embedded as a message field, such as `lines`.
- MUST NOT carry a to-many entity reference, such as `Party.orders`. Offer a list RPC filtered by the owner's ID instead.

```proto
// The Party that buys, read with PartyQueryService.PartyByIdQuery. One Party buys zero or more Orders.
string buyer_id = 2 [(buf.validate.field).string.uuid = true];
repeated OrderLine lines = 3;  // component
```

## Rule 3: A lifecycle is one enum field

A lifecycle MUST be one required enum field named `status`, validated as API Protobuf Rule 9 requires (Data Rule 4). The enum's leading comment MUST list the allowed transitions. Record each transition in a history message (Rule 6).

```proto
// ORDER_STATUS_DRAFT -> SUBMITTED -> APPROVED. SUBMITTED -> DRAFT when returned.
enum OrderStatus {
  ORDER_STATUS_UNSPECIFIED = 0;
  ORDER_STATUS_DRAFT = 1;
  ORDER_STATUS_SUBMITTED = 2;
  ORDER_STATUS_APPROVED = 3;
}
```

## Rule 4: Map missing data

- A scalar attribute marked `?` (Data Rule 6) MUST be `optional`. A message field marked `?` needs no keyword.
- A required message field MUST set `(buf.validate.field).required = true`, because message fields can always be unset.
- A required string MUST set `min_len: 1`, because proto3 cannot tell an unset string from `""`.
- A `repeated` or `map` field MUST NOT be marked `?`.
- Where the reason for absence matters, add a `<field>_missing_reason` field of type `MissingReason`.

```proto
optional string date_of_birth = 3;  // model: dateOfBirth?: Date
example.shared.v1.MissingReason date_of_birth_missing_reason = 4;
string legal_name = 5 [(buf.validate.field).string.min_len = 1];
```

## Rule 5: Business references carry a pattern

A business reference MUST be its own field with a `buf.validate` pattern (Data Rule 10). Each uniqueness rule MUST be stated in the message's leading comment, because protobuf cannot express it.

```proto
// Unique: one ACTIVE Subscription per customer_id and plan_id.
message Subscription { ... }
```

## Rule 6: Model time, history and audit

- Validity MUST use `effective_from` and an `optional` `effective_to`, where unset means no end. Recording time MUST use `recorded_at` (Data Rule 11). All are strings as API Protobuf Rule 8 requires.
- History MUST be its own message with one entry per change, such as `OrderStatusChange`.
- An audited message MUST include the shared `Auditable` fields, numbered from 1000 (Rule 12).

## Rule 7: Reference data is an enum or an entity

- A set that changes only with the code MUST be an enum (Data Rule 12). Retire a value with `[deprecated = true]` and its ISO 8601 retirement date in a comment. MUST NOT remove it or reuse its number.
- A set the business maintains MUST be an entity message with an ID, `code`, `name`, `status` and `effective_to`. Refer to it by ID (Rule 2).

## Rule 8: Value objects carry units and precision

A value object MUST be a message with no ID field (Data Rule 13). A measured number MUST pair its value with a unit enum. A decimal string MUST limit its decimal places in its pattern, and its comment MUST state the rounding.

```proto
message Weight {
  // Rounded half-even.
  string value = 1 [(buf.validate.field).string.pattern = "^[0-9]+([.][0-9]{1,3})?$"];
  WeightUnit unit = 2 [(buf.validate.field).enum = {defined_only: true, not_in: [0]}];
}
```

## Rule 9: No untyped fields

MUST NOT use `google.protobuf.Struct`, `Value` or `Any`, or a `string` or `bytes` field that holds structured data (Data Rules 2, 14). A `map` MUST use a typed value, and SHOULD constrain its keys with `(buf.validate.field).map.keys`. MUST NOT add a field for a derived value unless its comment gives a reason to store it.

## Rule 10: Express constraints with buf.validate

Every constraint that `buf.validate` can express MUST use it, including a CEL rule for a cross-field constraint (Data Rule 15). Any other constraint MUST be stated in a comment with a valid and an invalid example. A reference field's comment MUST state its removal behaviour: block, cascade or retain.

```proto
message Subscription {
  option (buf.validate.message).cel = {
    id: "effective_range"
    message: "effective_to must not be before effective_from"
    expression: "!has(this.effective_to) || this.effective_to >= this.effective_from"
  };
}
```

## Rule 11: Classify and mark the kind with custom options

Every message MUST set `(example.shared.v1.default_classification)` (Data Rule 17). A field with a different level MUST set `(example.shared.v1.classification)`. Every message MUST set `(example.shared.v1.data_kind)` with a `DataKind` value (Data Rule 13).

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

## Rule 12: Number new fields in order

Number a message's own fields from 1 to 999, in the order the attributes appear in the model (Data Rule 18). Number attribute-set fields from 1000, so they never collide with a message's own fields. Give a new field the next unused number. MUST NOT renumber an existing field. Retire and reserve fields as API Protobuf Rule 13 requires.

## Rule 13: Comment every element

Every message, field, enum, enum value, service and RPC MUST have a leading comment that gives its business definition (Data Rule 19). The owner is the context that owns the package (Rule 1). The `COMMENTS` lint rules in API Protobuf Rule 1 check this.

## Rule 14: Map inheritance to a required oneof

A parent type (Data Rule 20) MUST be a message that holds the shared fields and a `oneof` of variant messages. The `oneof` case replaces the discriminator enum and MUST be required. An attribute set's fields are copied into each message that uses it, numbered from 1000 (Rule 12). MUST NOT hold an entity message in a field only to borrow its fields.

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
