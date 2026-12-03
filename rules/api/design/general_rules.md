# API Design General Principles

These rules apply to every API, whatever the style (REST, GraphQL, RPC) or stack (HTTP, protobuf, SOAP). Use them when you design, review or generate API code. Technology files add detail but never override this file: `graphql-schema-rules.md`, `rest-openapi-rules.md`, `protobuf-rules.md`. MUST and MUST NOT are absolute. SHOULD can be broken for a documented reason. MAY is optional.

## Rule 1: Identifiers are UUIDs

Every identifier MUST be a UUID. Use UUIDv7 where possible, because it is time-ordered and indexes well. MUST NOT use sequential integers or natural keys as identifiers.

## Rule 2: The data supplier generates the ID

The party that supplies the data MUST generate its ID, usually the client. The server MUST NOT replace it and MUST reject an invalid UUID. A retry with the same ID MUST NOT create a duplicate.

## Rule 3: Separate commands from queries (CQRS)

A command changes state and returns no business data. A query reads state and changes nothing. An operation MUST NOT be both. Read and write models MAY differ.

## Rule 4: Commands are asynchronous

A command is accepted, not completed. On acceptance the server MUST return a correlation ID (a UUID it issues) and nothing else of substance. The caller MUST NOT depend on the final result in the same exchange.

A command refused before acceptance returns an error and no correlation ID.

## Rule 5: Queries are synchronous

A query MUST return its result in the same exchange. A query MUST NOT change state.

## Rule 6: Every command publishes its outcome

Each command MUST publish a success event or a failure event. Events MUST carry the correlation ID. They SHOULD carry the entity ID. Failure events SHOULD carry a stable code and a clear reason.

## Rule 7: State changes support partial updates

A caller MUST be able to change part of an entity without sending all of it. The command carries the entity ID and only the changed fields. An absent field is left unchanged.

- The server MUST reject a command that changes nothing.
- Clearing a field MUST be explicit. Use a clear command, or document that `null` clears it.
- Split a change into several focused commands where that is clearer, such as `ChangeOrderDeliveryDateCommand` and `ReassignOrderCommand`.
- Each command is accepted separately with its own correlation ID, and succeeds or fails as a whole.
- Commands SHOULD be safe to retry and independent of each other.
- Where callers can collide, SHOULD support an optional `expectedVersion`. A stale update fails through a failure event.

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

MUST NOT use binary floating point for money. Send amounts as decimal strings or integers in minor units, with the currency code. SHOULD send integers that can overflow in some languages as strings.

## Rule 11: Use standard codes

Use ISO 4217 for currencies, ISO 3166-1 alpha-2 for countries and BCP 47 for languages.

## Rule 12: Naming is consistent

Use one case convention per schema, clear full words and no abbreviations. Name collections in the plural and booleans as statements, such as `isActive`.

## Rule 13: Handle data safely

- Use UTF-8 for all text.
- MUST NOT use magic values. Use enums with stable values.
- MUST NOT put secrets or personal data in identifiers, URLs or logs.
- SHOULD ignore unknown input fields so new fields can be added.

## Rule 14: Errors have one structure

Use one error structure across the API. It MUST include a stable code and a human-readable message, plus the correlation ID when one exists. MUST NOT expose stack traces or internal details.

## Rule 15: Evolve additively

Changes SHOULD be additive. MUST NOT remove or rename a field, or change its meaning, without a new version. Version the API explicitly. Mark deprecated fields with a retirement date in ISO 8601.