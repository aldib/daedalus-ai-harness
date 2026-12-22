---
paths:
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
---

# API Design General Principles

These rules apply to every API, whatever the style (REST, GraphQL, RPC) or stack (HTTP, protobuf, SOAP). Use them when you design, review or generate API code. Technology files add detail but never override this file: `rules/api/design/graphql_rules.md`, `rules/api/design/openapi_rules.md`, `rules/api/design/protobuf_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`, which wins over this file.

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

- Every entity MUST have a query that reads it by ID, such as `OrderByIdQuery`, so that a client can follow an ID reference (`rules/data/design/general_rules.md` Rule 21).
- Where an API carries no to-many reference, such as `Party.orders` in OpenAPI or protobuf, it MUST offer a list query filtered by the owner's ID, such as `OrdersByBuyerQuery`.

## Rule 6: Every command publishes its outcome

Each command MUST publish a success event or a failure event. Events MUST carry the correlation ID and SHOULD carry the entity ID. Failure events SHOULD carry a stable `code` and a human-readable `message`.

The delivery channel MUST let a caller subscribe by entity ID before it sends the command, so no outcome is missed. The caller matches events by correlation ID.

## Rule 7: State changes support partial updates

A caller MUST be able to change part of an entity without sending all of it. The command carries the entity ID and only the changed fields. An absent field is left unchanged.

- A command with no changed field MUST be refused before acceptance.
- Clearing a field MUST use a dedicated command, such as `ClearOrderNoteCommand`. MUST NOT use `null` to clear, because many stacks cannot tell `null` from absent.
- SHOULD split fields that change for different business reasons into separate commands, such as `ChangeOrderDeliveryDateCommand` and `ReassignOrderCommand`.
- A command that changes a component carries the owning entity's ID and, where needed, the component's ID, such as `orderId` and `orderLineId` in `ChangeOrderLineQuantityCommand`. MUST NOT change a component without its owner (`rules/data/design/general_rules.md` Rule 13).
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
- MUST NOT use magic values. Use enums with stable values.
- MUST NOT put secrets or personal data in identifiers, URLs or logs.
- Readers SHOULD ignore unknown input fields, so new fields can be added.

## Rule 14: Errors have one structure

Use one error structure across the API. It MUST include a stable code and a human-readable message, plus the correlation ID when one exists. MUST NOT expose stack traces or internal details.

## Rule 15: Evolve additively

Changes SHOULD be additive. MUST NOT remove or rename a field, or change its meaning, unless a new major version is published or the field was deprecated with an ISO 8601 retirement date that has passed. Each technology file states how versions and deprecations are marked.

## Rule 16: Validate identifiers, dates and decimals with the shared patterns

Every API MUST define `Uuid`, `Date`, `DateTime`, `Duration`, `DateInterval` and `Decimal` once, as strings, and MUST validate each with the pattern below. This table is the single source of the patterns. MUST NOT write other patterns for these types. The patterns avoid `\d` and `\.`, so they read the same in YAML, GraphQL and a `.proto` string literal.

| Type | Pattern |
|------|---------|
| `Uuid` | `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$` |
| `Date` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `DateTime` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}([.][0-9]+)?[+-][0-9]{2}:[0-9]{2}$` |
| `Duration` | `^P([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T([0-9]+H)?([0-9]+M)?([0-9]+([.][0-9]+)?S)?)?$` |
| `DateInterval` | `^[0-9]{4}-[0-9]{2}-[0-9]{2}/[0-9]{4}-[0-9]{2}-[0-9]{2}$` |
| `Decimal` | `^-?[0-9]+([.][0-9]+)?$` |
