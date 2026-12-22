---
paths:
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
applyTo: "**/*.proto,**/*.graphql,**/*.gql,**/*openapi*.yaml,**/*openapi*.yml,**/*openapi*.json"
---

# API Design General Principles

These rules apply to every API and its data model, whatever the style (REST, GraphQL, RPC) or stack (HTTP, protobuf, SOAP). Use them when you design, review or generate an API contract or data model. Rules 1 to 16 cover the contract, Rules 17 to 37 the data model, whatever the notation, and Rule 38 the notation of both. Technology files add detail but never override this file: `rules/api/design/graphql_rules.md`, `rules/api/design/openapi_rules.md`, `rules/api/design/protobuf_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`, which wins over this file.

## Rule 1: Identifiers are UUIDs

Every identifier MUST be a UUID. New identifiers SHOULD be UUIDv7, because it is time-ordered and indexes well. MUST NOT use sequential integers or natural keys as identifiers.

## Rule 2: The data supplier generates the ID

The party that supplies the data MUST generate its ID. For a create command, that is the client. The server MUST NOT replace the ID and MUST reject an invalid UUID.

- A retry with the same ID and the same content MUST be accepted again and MUST NOT create a duplicate.
- A command that reuses an existing ID with different content MUST be refused.

## Rule 3: Separate commands from queries (CQRS)

A command changes state and returns no business data. A query reads state and changes nothing. An operation MUST NOT be both. Read and write models MAY differ.

## Rule 4: Commands are asynchronous

A command is accepted, not completed. On acceptance the server MUST return a `CommandAccepted` result holding only a correlation ID (a UUID the server issues) and the acceptance time. The caller MUST NOT depend on the final result in the same exchange.

A command refused before acceptance returns an error (Rule 14) and no correlation ID.

## Rule 5: Queries are synchronous

A query MUST return its result in the same exchange. MUST NOT return a pending state from a query.

- Every entity MUST have a query that reads it by ID, such as `OrderByIdQuery`, so that a client can follow an ID reference (Rule 37).
- Where an API carries no to-many reference, such as `Party.orders` in OpenAPI or protobuf, it MUST offer a list query filtered by the owner's ID, such as `OrdersByBuyerQuery`.

## Rule 6: Every command publishes its outcome

Each command MUST publish a success event or a failure event. Events MUST carry the correlation ID and SHOULD carry the entity ID. Failure events SHOULD carry a stable `code` and a human-readable `message`.

The delivery channel MUST let a caller subscribe by entity ID before it sends the command, so no outcome is missed. The caller matches events by correlation ID.

## Rule 7: State changes support partial updates

A caller MUST be able to change part of an entity without sending all of it. The command carries the entity ID and only the changed fields. An absent field is left unchanged.

- A command with no changed field MUST be refused before acceptance.
- Clearing a field MUST use a dedicated command, such as `ClearOrderNoteCommand`. MUST NOT use `null` to clear, because many stacks cannot tell `null` from absent.
- SHOULD split fields that change for different business reasons into separate commands, such as `ChangeOrderDeliveryDateCommand` and `ReassignOrderCommand`.
- A command that changes a component carries the owning entity's ID and, where needed, the component's ID, such as `orderId` and `orderLineId` in `ChangeOrderLineQuantityCommand`. MUST NOT change a component without its owner (Rule 29).
- Each command is accepted separately with its own correlation ID, and succeeds or fails as a whole.
- Commands SHOULD be safe to retry and independent of each other.
- Where two callers can change the same entity, the command SHOULD accept an optional `expectedVersion`. A stale update fails through a failure event.

## Rule 8: Dates and times follow ISO 8601

Dates, times and timespans MUST follow ISO 8601. A date-time MUST carry a numeric offset `±hh:mm`. MUST NOT use the `Z` suffix, epoch numbers or local times without an offset.

| Type | Example |
|------|---------|
| Date | `2026-12-03` |
| Date-time | `2026-12-03T15:30:00+01:00` |
| UTC date-time | `2026-12-03T14:30:00+00:00` |
| Duration | `PT15M` |
| Interval | `2026-12-01/2026-12-31` |

## Rule 9: Name commands, queries and events with suffixes

Every command, query and event name MUST end in `Command`, `Query` or `Event`. The suffix follows the schema's case convention. Commands are imperative, events are past tense, and a failure event names the failure. Entities carry no suffix.

| Case | Command | Query | Event |
|------|---------|-------|-------|
| PascalCase | `PlaceOrderCommand` | `OrderByIdQuery` | `OrderPlacedEvent` |
| snake_case | `place_order_command` | `order_by_id_query` | `order_placed_event` |

## Rule 10: Money and numbers are exact

MUST NOT use binary floating point for money. Send an amount as a decimal string or as an integer in minor units, always with its currency code. SHOULD send an integer that can exceed ±2^53 (the JavaScript safe range) as a string.

## Rule 11: Use standard codes

MUST use ISO 4217 for currencies, ISO 3166-1 alpha-2 for countries and BCP 47 for languages.

## Rule 12: Naming is consistent

Each schema MUST use one case convention. Name collections in the plural and booleans as statements, such as `isActive`. SHOULD use full words, except widely known abbreviations such as `id` and `url`.

## Rule 13: Handle data safely

- Text MUST be UTF-8.
- MUST NOT put secrets or personal data in identifiers, URLs or logs.
- Readers SHOULD ignore unknown input fields, so new fields can be added.

## Rule 14: Errors have one structure

Use one error structure across the API. It MUST include a stable code and a human-readable message, plus the correlation ID when one exists. MUST NOT expose stack traces or internal details.

## Rule 15: Evolve additively

Changes SHOULD be additive. MUST NOT remove or rename a field, or change its meaning, unless a new major version is published or the field was deprecated with an ISO 8601 retirement date that has passed. Each technology file states how versions and deprecations are marked.

## Rule 16: Validate identifiers, dates and decimals with the shared patterns

Every API MUST define `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval` and `Decimal` once, as strings, and MUST validate each with the pattern below. This table is the single source of the patterns. MUST NOT write other patterns for these types. A technology's built-in check for the same format, such as protovalidate's `string.uuid`, MAY replace a pattern. The patterns avoid `\d` and `\.`, so they read the same in YAML, GraphQL and a `.proto` string literal.

| Type | Pattern |
|------|---------|
| `Uuid` | `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$` |
| `Date` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `DateTime` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$` |
| `Duration` | `^P([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T([0-9]+H)?([0-9]+M)?([0-9]+([.][0-9]+)?S)?)?$` |
| `DateInterval` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}/[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `Decimal` | `^-?[0-9]+([.][0-9]+)?$` |

# Data Model Rules

## Rule 17: Model the real-world domain

Entities MUST represent business concepts, named in the business's words and agreed with domain experts. Each entity MUST have a clear boundary. MUST NOT model screens, files or batch jobs as entities.

Example: `Order` is a domain concept. `OrderScreenData` is not.

## Rule 18: Give each entity a single responsibility

An entity MUST describe one thing and have one reason to change. If you need "and" to describe it, split it. MUST NOT add catch-all fields such as `type`, `data` or `extra`.

Example: split `Customer` into `Party`, `ContactPoint` and `Account`.

## Rule 19: Model a connected graph, with references named by role

A data model MUST be a highly connected graph that a client can navigate from any entity to the entities related to it.

- Every entity MUST be reachable from another entity of its context, or from a query, by following references. MUST NOT leave an entity with no relationship.
- Name each reference by its role, not its type, such as `buyer` and `approver`.
- Within a bounded context, reference another entity by its type, such as `buyer: Party`, so that a client chooses how far it navigates.
- SHOULD declare the inverse of a reference when clients navigate both ways, such as `Party.orders` for `Order.buyer`.
- A reference to an entity of another context, and every reference inside a command, MUST be an ID named `<role>Id`, such as `buyerId`.
- State the cardinality and optionality of both sides.
- A relationship that carries its own facts MUST be an entity, such as `Ownership` with a `percentage`.

Notations that cannot navigate a graph map it as Rule 37 sets out.

## Rule 20: Prefer explicit states over flags

A lifecycle MUST be one state field with a closed set of values, such as `DRAFT`, `SUBMITTED`, `APPROVED`. MUST NOT use several booleans, which allow impossible combinations. Document the allowed transitions and SHOULD record when and why each happened.

## Rule 21: Question every one-to-one relationship

Before keeping a one-to-one, check four things.

- Are the two sides really one entity?
- Will it become one-to-many, as a person's addresses do?
- Is one side a role or state of the other?
- Is there a real reason to split, such as different owners, lifecycles or access?

Document the reason for every one-to-one that remains.

## Rule 22: Model missing data intentionally

A field MUST be required unless its absence is a documented state. In the design, mark such a field with `?` after its name, such as `note?: string`. A `?` field may be left out, and its absence is the documented state. The technology files map `?` to their own notation. Where the reason for absence matters, model it with a sibling field of the shared `MissingReason` enum: `NOT_APPLICABLE`, `NOT_YET_KNOWN`, `UNKNOWN`, `NOT_PROVIDED`, `KNOWN_NONE`.

- MUST NOT use magic values such as `0`, `-1`, `N/A` or `9999-12-31` for missing.
- MUST NOT use an empty string to mean missing.
- A collection is never missing. Use an empty one.

## Rule 23: Make schemas composable and reusable

Define each shared concept once, such as `Money`, `Address` or `Auditable`, and reuse it by reference. MUST NOT copy a definition between schemas. Reuse a part only when the concept is the same, not because the fields match today. Keep parts small and free of domain rules.

The shared kernel holds the types every bounded context reuses: `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval` and `Decimal` (Rule 16), `Money`, `Address`, `Auditable`, `MissingReason`, `Classification`, `DataKind` and `CommandAccepted`. Each technology file says where the shared kernel lives. MUST NOT redefine a shared kernel type in a context.

## Rule 24: Separate schemas by purpose and bounded context

Group schemas by bounded context, each with its own vocabulary, model and owner. MUST NOT share an entity across contexts. Share an identifier and translate at the boundary. Use separate schemas for commands, queries, events and storage. Keep the shared kernel small. Dependencies between contexts point one way.

Example: `Customer` in sales and `Customer` in billing are different models.

## Rule 25: Use a shared vocabulary

Each bounded context MUST keep one glossary. Use one name per concept and one concept per name. Name entities in the singular. MUST NOT put the storage or technology in a name, such as `TblOrder`.

## Rule 26: Identifiers are stable and meaningless

Identifiers MUST NOT carry meaning, change or be reused. Store a business reference, such as a registration number, as a separate validated attribute. Declare each uniqueness rule, such as "one active `Subscription` per `Customer` and `Plan`".

## Rule 27: Model time and history

Keep real-world time apart from recording time, such as `effectiveFrom` and `recordedAt`. Where history matters, add a record. MUST NOT overwrite it. MUST NOT use far-future dates for "no end". Leave the end absent. Record who changed what and when, using the shared `Auditable` attribute set (Rule 36): `createdAt`, `createdBy`, `lastChangedAt`, `lastChangedBy`.

## Rule 28: Model reference data explicitly

Use an enum for a small set that changes only with the code. Use a reference entity for a set the business maintains. Retire a code with a status and end date. MUST NOT delete it or reuse it with a new meaning.

## Rule 29: Classify every type as entity, component or value object

Every type in the model MUST be exactly one of these three kinds. Mark each type with its kind, as a value of the shared `DataKind` enum: `ENTITY`, `COMPONENT` or `VALUE_OBJECT`. Each modelling language MUST carry the mark in its own annotation, as its technology file sets out, so that people and tools can tell the kinds apart.

| Kind | Lifecycle | Identity | Example |
|------|-----------|----------|---------|
| Entity | Its own: created, changed and removed on its own | An ID (Rule 1), named `<entity>Id`, such as `orderId` | `Order`, `Party` |
| Component | Bound to one owning entity: created and removed only with it | None outside its owner. MAY have an ID when commands must address it, such as `orderLineId` | `OrderLine` in `Order` |
| Value object | None: it only carries data, in transit or as an attribute value | None | `Money`, `Address`, a command, query or event |

- A component MUST belong to exactly one owner. MUST NOT reference a component from outside its owner, or share it between owners.
- A value object MUST be immutable. Replace it as a whole. MUST NOT give it an ID.
- MUST NOT store a number without its unit or currency. Document precision and rounding for each numeric field.

## Rule 30: Normalise first

Store each fact once. SHOULD denormalise only for a measured need or a query read model (Rule 3), and then name the source of truth and the refresh rule. Calculate derived values unless a documented reason says otherwise. MUST NOT store structured data in one text field.

## Rule 31: Put business rules in the model

MUST enforce rules in the model with required fields, types, ranges, uniqueness and referential integrity. Write each constraint in words with a valid and an invalid example. Define what happens to related records on removal: block, cascade or retain. Reject invalid data at the boundary.

## Rule 32: One owner, one source of truth

Each entity MUST have one owning context, which alone creates and changes it. Other contexts hold references or read-only copies. Where sources disagree, the model says which wins.

## Rule 33: Classify and protect sensitive data

Mark each field with one shared `Classification` level: `PUBLIC`, `INTERNAL`, `CONFIDENTIAL` or `PERSONAL`. Collect only what the business needs. Define retention and deletion. Keep sensitive data out of identifiers, names, URLs and logs (Rule 13). A model with personal fields SHOULD be reviewed by the data protection and legal teams before it is released.

## Rule 34: Evolve the model safely

Follow Rule 15, with new attributes optional. In addition, every change MUST have a planned and tested data migration. Mark retired attributes with a reason and an ISO 8601 date.

## Rule 35: Document the model

Every entity and attribute MUST have a business definition, an owner and a classification. Give examples of valid values. Keep a diagram per context, generated or checked against the model. Record the reason for any exception to these rules.

## Rule 36: Prefer inheritance and attribute sets to entity composition

Share structure through inheritance and attribute sets. MUST NOT embed a whole entity inside another to borrow its fields.

- Use an interface or parent type for shared definitions, such as `Payment` with `BankTransferPayment` and `CardPayment`.
- Use an attribute set (mixin or trait) for fields that travel together, such as `Auditable`.
- Each variant holds only its own attributes. Its discriminator MUST be a required enum.
- SHOULD keep inheritance to one level. A subclass MUST work wherever its parent does.
- MUST NOT use inheritance for variants that differ only in value. Use an enum or reference entity (Rule 28).
- Where the technology lacks inheritance, use the closest equivalent, such as `oneof` or `allOf`.

## Rule 37: Map the graph to notations that cannot navigate it

GraphQL navigates a graph, so its schema keeps entity references by type. OpenAPI and protobuf cannot, so their schemas map the graph this way:

- Embed each component and value object in its owner, such as `lines: OrderLine[]` in `Order`.
- Replace each reference to an entity with its ID, named `<role>Id`, such as `buyerId`. The client reads the entity with that entity's query by ID (Rule 5).
- Replace each to-many entity reference with a list query filtered by the owner's ID, such as `GET /v1/orders?buyerId=…`. MUST NOT carry an array of IDs, because it has no bound.
- MUST NOT embed an entity in another entity (Rule 36).

# Notation Rules

## Rule 38: Write each API in its own schema language

Write the data model and the contract of each API directly in its style's schema language, so that they can use the style's own features, such as OpenAPI `discriminator`, GraphQL interfaces and unions, or protobuf `oneof` and `buf.validate`.

- MUST NOT generate a contract or a data model from a common modelling language, such as TypeSpec, or from another style's contract, because the common subset loses each style's features.
- Where one bounded context is exposed in two styles, write each contract on its own and check both against Rules 17 to 37.
