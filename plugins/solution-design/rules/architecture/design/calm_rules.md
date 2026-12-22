---
paths:
  - "**/*.architecture.json"
  - "**/*.pattern.json"
applyTo: "**/*.architecture.json,**/*.pattern.json"
---

# CALM Architecture Rules

These rules apply to every architecture written in FINOS CALM, the Common Architecture Language Model (https://calm.finos.org), release 1.4. They apply `rules/architecture/design/general_rules.md` to CALM. That file wins in any conflict, and its rules are not repeated here. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/architecture/design/general_rules.md`.

CALM holds the model only. Diagrams are views generated from it with the C4 mapping of Rule 7, so "view" in this file means a generated diagram.

## Rule 1: One architecture document per system

Each software system MUST have one CALM architecture document, in version control next to the code, named `<system>.architecture.json`. It MUST set `$schema` to the 1.4 release and have top-level `metadata` with a `name` and a `description`.

```text
docs/architecture/order-system.architecture.json
docs/architecture/order-api.architecture.json   # detailed architecture (Rule 7)
docs/architecture/documentation/*.md
docs/architecture/decisions/
```

```json
{
  "$schema": "https://calm.finos.org/release/1.4/meta/calm.json",
  "metadata": { "name": "Order system", "description": "Lets customers place and track orders." },
  "nodes": [], "relationships": [], "flows": [], "adrs": []
}
```

## Rule 2: Define the model once

Every person, system, container, component and relationship MUST be defined once, as a node or a relationship in a CALM document. Diagrams only show the model (general Rule 12). MUST NOT draw elements by hand in another tool.

## Rule 3: Use stable kebab-case identifiers

- Every node, relationship, interface and flow MUST have a `unique-id` in `kebab-case`, unique across the system's documents, such as `order-api`.
- Name a relationship `<source>-<verb>-<destination>`, such as `web-app-sends-orders-to-order-api`.
- MUST NOT change a `unique-id` once merged, because flows, patterns and links depend on it.
- Element names use the domain's language.

## Rule 4: Describe every node in full

- Every node MUST have a `name`, a one-sentence `description` and a built-in `node-type`: `actor`, `system`, `service`, `database`, `webclient`, `network`, `ldap`, `data-asset` or `ecosystem`.
- Every container and component node MUST have a `technology` in its `metadata` (general Rule 7).
- Every container node MUST have an `owner` and a `bounded-context` in its `metadata` (general Rules 15 and 18).
- Mark external people and systems with `"external": true` in their `metadata`.
- Write `metadata` as one object, not an array of key-value pairs, so that every document reads the same.

```json
{
  "unique-id": "order-api",
  "node-type": "service",
  "name": "Order API",
  "description": "Accepts order commands and answers order queries.",
  "metadata": { "technology": "Java, Spring Boot", "owner": "Sales team", "bounded-context": "Sales" }
}
```

## Rule 5: Use each relationship type for its meaning

| Relationship type | Use for |
|-------------------|---------|
| `interacts` | A person using a system or container |
| `connects` | One system, container or component calling another |
| `composed-of` | A system containing its containers, or a container its components |
| `deployed-in` | A container running on a `network` node (Rule 8) |

MUST NOT use `composed-of` for anything but containment, because it alone sets the C4 level of a node (Rule 7).

## Rule 6: Describe and type every relationship

Every relationship MUST have a verb-phrase `description`. A `connects` relationship between containers or components MUST also have a `protocol` and an `interaction` of `sync` or `async` in its `metadata` (general Rules 8 and 17). CALM 1.4 has no `protocol` property on relationships.

```json
{
  "unique-id": "order-api-publishes-events-to-broker",
  "description": "Publishes order events to",
  "relationship-type": { "connects": {
    "source": { "node": "order-api" }, "destination": { "node": "message-broker" } } },
  "metadata": { "protocol": "AMQP", "interaction": "async" }
}
```

## Rule 7: Generate the C4 views from the model

- Every system MUST produce a System Context view and a Container view, generated with `calm docify` from the default C4 mapping.
- Link a container's components through `details.detailed-architecture` to its own architecture document, only where general Rule 4 allows a Component view.
- SHOULD keep the default C4 mapping. Put a custom mapping in one shared file, passed with `--c4-mapping`, so that every view uses the same notation (general Rule 10).
- MUST NOT edit generated views. Change the model and generate again.

## Rule 8: Model deployment per environment

Model each environment that differs, such as Development and Production, as a `network` node with an `environment` in its `metadata`. Link each container to it with `deployed-in`. Use the same environment names in every document.

## Rule 9: Use flows for command flows

Write a flow in the top-level `flows` array for each flow general Rule 17 requires. Every transition MUST name an existing relationship in `relationship-unique-id`, have a `description`, and carry a `sequence-number` in the order of the steps.

```json
{ "unique-id": "place-order", "name": "Place order", "description": "A customer places an order and billing reacts.",
  "transitions": [
    { "relationship-unique-id": "web-app-sends-orders-to-order-api", "sequence-number": 1, "description": "Sends PlaceOrderCommand" },
    { "relationship-unique-id": "order-api-publishes-events-to-broker", "sequence-number": 2, "description": "Publishes OrderPlacedEvent" },
    { "relationship-unique-id": "billing-consumes-events-from-broker", "sequence-number": 3, "description": "Consumes OrderPlacedEvent" }
  ] }
```

## Rule 10: Mark current and target state

Give every node and relationship that does not exist yet `"state": "proposed"` in its `metadata`. MUST NOT add a proposed element to a current-state document without that mark (general Rule 13).

## Rule 11: Link documentation and decisions

- Put supporting text (general Rule 15) in Markdown files next to the document, and list their paths in the top-level `metadata` under `documentation`.
- List the path of every ADR that affects the system in the top-level `adrs` array. MUST NOT copy ADR content into the document.

```json
"adrs": ["docs/architecture/decisions/0004-publish-order-events-asynchronously.md"]
```

## Rule 12: Conform to shared patterns

Where the organisation publishes a CALM pattern for a kind of system, the architecture MUST conform to it, and SHOULD be started with `calm generate -p <pattern>`. Name a pattern file `<name>.pattern.json`.

## Rule 13: Validate in CI

CI MUST validate every change with the CALM CLI (`@finos/calm-cli`) and block the merge on any error or warning. Add `-p` with the pattern of Rule 12 when one applies.

```bash
calm validate -a docs/architecture/order-system.architecture.json --strict -f pretty
```
