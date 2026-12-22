---
paths:
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
---

# Data Modelling Rules

These rules apply to every data model, whatever the storage or notation (relational, document, JSON Schema, OpenAPI, GraphQL, protobuf). Technology files apply them to one notation and never override this file: `rules/data/design/graphql_rules.md`, `rules/data/design/openapi_rules.md`, `rules/data/design/protobuf_rules.md`. Each API style writes its data model in its own schema language and constructs (`rules/api/implementation/general_rules.md` Rule 3). Identifier, date and money rules live in `rules/api/design/general_rules.md` and apply here. That file wins in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "API Rule n" refers to `rules/api/design/general_rules.md`.

## Rule 1: Model the real-world domain

Entities MUST represent business concepts, named in the business's words and agreed with domain experts. Each entity MUST have a clear boundary. MUST NOT model screens, files or batch jobs as entities.

Example: `Order` is a domain concept. `OrderScreenData` is not.

## Rule 2: Give each entity a single responsibility

An entity MUST describe one thing and have one reason to change. If you need "and" to describe it, split it. MUST NOT add catch-all fields such as `type`, `data` or `extra`.

Example: split `Customer` into `Party`, `ContactPoint` and `Account`.

## Rule 3: Model a connected graph, with references named by role

A data model MUST be a highly connected graph that a client can navigate from any entity to the entities related to it.

- Every entity MUST be reachable from another entity of its context, or from a query, by following references. MUST NOT leave an entity with no relationship.
- Name each reference by its role, not its type, such as `buyer` and `approver`.
- Within a bounded context, reference another entity by its type, such as `buyer: Party`, so that a client chooses how far it navigates.
- SHOULD declare the inverse of a reference when clients navigate both ways, such as `Party.orders` for `Order.buyer`.
- A reference to an entity of another context, and every reference inside a command, MUST be an ID named `<role>Id`, such as `buyerId`.
- State the cardinality and optionality of both sides.
- A relationship that carries its own facts MUST be an entity, such as `Ownership` with a `percentage`.

Notations that cannot navigate a graph map it as Rule 21 sets out.

## Rule 4: Prefer explicit states over flags

A lifecycle MUST be one state field with a closed set of values, such as `DRAFT`, `SUBMITTED`, `APPROVED`. MUST NOT use several booleans, which allow impossible combinations. Document the allowed transitions and SHOULD record when and why each happened.

## Rule 5: Question every one-to-one relationship

Before keeping a one-to-one, check four things.

- Are the two sides really one entity?
- Will it become one-to-many, as a person's addresses do?
- Is one side a role or state of the other?
- Is there a real reason to split, such as different owners, lifecycles or access?

Document the reason for every one-to-one that remains.

## Rule 6: Model missing data intentionally

A field MUST be required unless its absence is a documented state. In the design, mark such a field with `?` after its name, such as `note?: string`. A `?` field may be left out, and its absence is the documented state. The technology files map `?` to their own notation. Where the reason for absence matters, model it with a sibling field of the shared `MissingReason` enum: `NOT_APPLICABLE`, `NOT_YET_KNOWN`, `UNKNOWN`, `NOT_PROVIDED`, `KNOWN_NONE`.

- MUST NOT use magic values such as `0`, `-1`, `N/A` or `9999-12-31` for missing.
- MUST NOT use an empty string for `null`.
- A collection is never missing. Use an empty one.

## Rule 7: Make schemas composable and reusable

Define each shared concept once, such as `Money`, `Address` or `Auditable`, and reuse it by reference. MUST NOT copy a definition between schemas. Reuse a part only when the concept is the same, not because the fields match today. Keep parts small and free of domain rules.

## Rule 8: Separate schemas by purpose and bounded context

Group schemas by bounded context, each with its own vocabulary, model and owner. MUST NOT share an entity across contexts. Share an identifier and translate at the boundary. Use separate schemas for commands, queries, events and storage. Keep the shared kernel small. Dependencies between contexts point one way.

Example: `Customer` in sales and `Customer` in billing are different models.

## Rule 9: Use a shared vocabulary

Each bounded context MUST keep one glossary. Use one name per concept and one concept per name. Name entities in the singular. MUST NOT put the storage or technology in a name, such as `TblOrder`.

## Rule 10: Identifiers are stable and meaningless

Identifiers MUST NOT carry meaning, change or be reused. Store a business reference, such as a registration number, as a separate validated attribute. Declare each uniqueness rule, such as "one active `Subscription` per `Customer` and `Plan`".

## Rule 11: Model time and history

Keep real-world time apart from recording time, such as `effectiveFrom` and `recordedAt`. Where history matters, add a record. MUST NOT overwrite it. MUST NOT use far-future dates for "no end". Leave the end absent. Record who changed what and when, using the shared `Auditable` attribute set (Rule 20): `createdAt`, `createdBy`, `lastChangedAt`, `lastChangedBy`.

## Rule 12: Model reference data explicitly

Use an enum for a small set that changes only with the code. Use a reference entity for a set the business maintains. Retire a code with a status and end date. MUST NOT delete it or reuse it with a new meaning.

## Rule 13: Classify every type as entity, component or value object

Every type in the model MUST be exactly one of these three kinds. Mark each type with its kind, as a value of the shared `DataKind` enum: `ENTITY`, `COMPONENT` or `VALUE_OBJECT`. Each modelling language MUST carry the mark in its own annotation, as its technology file sets out, so that people and tools can tell the kinds apart.

| Kind | Lifecycle | Identity | Example |
|------|-----------|----------|---------|
| Entity | Its own: created, changed and removed on its own | An ID (API Rule 1), named `<entity>Id`, such as `orderId` | `Order`, `Party` |
| Component | Bound to one owning entity: created and removed only with it | None outside its owner. MAY have an ID when commands must address it, such as `orderLineId` | `OrderLine` in `Order` |
| Value object | None: it only carries data, in transit or as an attribute value | None | `Money`, `Address`, a command, query or event |

- A component MUST belong to exactly one owner. MUST NOT reference a component from outside its owner, or share it between owners.
- A value object MUST be immutable. Replace it as a whole. MUST NOT give it an ID.
- MUST NOT store a number without its unit or currency. Document precision and rounding for each numeric field.

## Rule 14: Normalise first

Store each fact once. SHOULD denormalise only for a measured need or a query read model (API Rule 3), and then name the source of truth and the refresh rule. Calculate derived values unless a documented reason says otherwise. MUST NOT store structured data in one text field.

## Rule 15: Put business rules in the model

MUST enforce rules in the model with required fields, types, ranges, uniqueness and referential integrity. Write each constraint in words with a valid and an invalid example. Define what happens to related records on removal: block, cascade or retain. Reject invalid data at the boundary.

## Rule 16: One owner, one source of truth

Each entity MUST have one owning context, which alone creates and changes it. Other contexts hold references or read-only copies. Where sources disagree, the model says which wins.

## Rule 17: Classify and protect sensitive data

Mark each field with one shared `Classification` level: `PUBLIC`, `INTERNAL`, `CONFIDENTIAL` or `PERSONAL`. Collect only what the business needs. Define retention and deletion. MUST NOT put sensitive data in identifiers, names or logs. A model with personal fields SHOULD be reviewed by the data protection and legal teams before it is released.

## Rule 18: Evolve the model safely

Follow API Rule 15, with new attributes optional. In addition, every change MUST have a planned and tested data migration. Mark retired attributes with a reason and an ISO 8601 date.

## Rule 19: Document the model

Every entity and attribute MUST have a business definition, an owner and a classification. Give examples of valid values. Keep a diagram per context, generated or checked against the model. Record the reason for any exception to these rules.

## Rule 20: Prefer inheritance and attribute sets to entity composition

Share structure through inheritance and attribute sets. MUST NOT embed a whole entity inside another to borrow its fields.

- Use an interface or parent type for shared definitions, such as `Payment` with `BankTransferPayment` and `CardPayment`.
- Use an attribute set (mixin or trait) for fields that travel together, such as `Auditable`.
- Each variant holds only its own attributes. Its discriminator MUST be a required enum.
- SHOULD keep inheritance to one level. A subclass MUST work wherever its parent does.
- MUST NOT use inheritance for variants that differ only in value. Use an enum or reference entity (Rule 12).
- Where the technology lacks inheritance, use the closest equivalent, such as `oneof` or `allOf`.

## Rule 21: Map the graph to notations that cannot navigate it

GraphQL navigates a graph, so its schema keeps entity references by type. OpenAPI and protobuf cannot, so their schemas map the graph this way:

- Embed each component and value object in its owner, such as `lines: OrderLine[]` in `Order`.
- Replace each reference to an entity with its ID, named `<role>Id`, such as `buyerId`. The client reads the entity with that entity's query by ID (API Rule 5).
- Replace each to-many entity reference with a list query filtered by the owner's ID, such as `GET /v1/orders?buyerId=…`. MUST NOT carry an array of IDs, because it has no bound.
- MUST NOT embed an entity in another entity (Rule 20).
