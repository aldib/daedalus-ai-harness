---
paths:
  - "**/*.dsl"
  - "**/docs/architecture/**"
---

# C4 Architecture Rules

These rules apply to every software architecture description written in the C4 style, whatever tool draws it. Use them when you write, review or generate architecture diagrams and their descriptions. `rules/architecture/design/structurizr_rules.md` applies them to the Structurizr DSL, and `rules/architecture/design/adr_rules.md` sets the format of decision records. This file wins over both. Where the architecture describes APIs or data, `rules/api/design/general_rules.md` and `rules/data/design/general_rules.md` also apply and win in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "API Rule n" refers to `rules/api/design/general_rules.md`, and "Data Rule n" to `rules/data/design/general_rules.md`.

## Rule 1: Use the C4 levels for their purpose

Each diagram MUST show one level of detail, for one audience.

| Level | Shows | Audience |
|-------|-------|----------|
| System Context | The system, its users and the external systems it depends on | Everyone |
| Container | The applications and data stores that make up the system | Technical staff |
| Component | The main parts inside one container | Developers and architects |
| Code | Classes or functions inside one component | Developers |

MUST NOT mix levels in one diagram. Zoom in by making a new diagram.

## Rule 2: Start with a System Context diagram

Every system MUST have a System Context diagram. Show the system as one box, with the people who use it and the external systems it talks to. MUST NOT show technology or internal parts at this level.

## Rule 3: Use containers for things that run or store data

A container is a separately deployable or runnable unit, such as a web application, an API, a database or a message broker. It is not the same as a Docker container.

- Every container MUST have a name, a technology and a one-sentence purpose.
- Show every data store as its own container.
- MUST NOT show libraries or modules as containers.

## Rule 4: Draw components only where they help

A component is a group of related functionality behind a clear interface, such as `OrderCommandHandler`. SHOULD draw a Component diagram only for a container that holds business logic and is changed by more than one team, or is named as critical in the supporting text (Rule 15). MUST NOT draw one for a data store or a broker.

## Rule 5: Generate Code diagrams, or skip them

The Code level is optional. SHOULD generate it from the code when it is needed. MUST NOT maintain it by hand, because it goes out of date quickly.

## Rule 6: Use supplementary diagrams where needed

- Use a System Landscape diagram to show how several systems relate across the organisation.
- Use a Dynamic diagram to show the order of interactions in one important flow, with numbered steps (Rule 17).
- Use a Deployment diagram to show where containers run. Draw one per environment where they differ.

## Rule 7: Describe every element the same way

Every element MUST show its name, its type (person, software system, container or component), its technology for containers and components, and a one-sentence description of what it does.

```text
Order API
[Container: Java, Spring Boot]
Accepts order commands and answers order queries.
```

## Rule 8: Label every relationship

Every arrow MUST have a verb-phrase label that says what happens in the direction of the arrow, such as "Sends order commands to". At Container and Component level, add the technology or protocol, such as "HTTPS/JSON" or "AMQP".

- Arrows point one way. If data flows both ways for different reasons, draw two arrows.
- MUST NOT use labels such as "Uses", "Calls" or "Data" alone.

## Rule 9: Make each diagram stand alone

Every diagram MUST have a title that states the level and scope, such as "Container diagram: Order system", a key that explains shapes, colours and line styles, and a one-paragraph description of what it shows.

## Rule 10: Keep notation simple and consistent

- Use the same shapes, colours and line styles for the same kinds of element across all diagrams.
- Show every meaning in text or line style as well as colour, so the diagram works without colour.
- Give external people and systems a different style from those inside the system.
- Draw the system boundary at Container and Component level.

## Rule 11: Keep diagrams readable

- SHOULD keep a diagram to 20 elements or fewer. Split it if it grows beyond that.
- Use the domain's language for names. Define every acronym or leave it out.
- MUST NOT show detail that the audience for that level does not need.

## Rule 12: Model once, draw many views

SHOULD define elements and relationships once in a single model, written as text in version control, and draw each diagram as a view of that model. This keeps names and relationships the same across diagrams.

## Rule 13: Show the real architecture

Diagrams MUST match the system as built, or be labelled as a target or proposed state. MUST NOT mix current and future state in one diagram without marking which is which.

## Rule 14: Record important decisions as ADRs

Record every important decision as an Architecture Decision Record, in the format `rules/architecture/design/adr_rules.md` sets. A decision is important when it adds or removes a container, changes a technology or a relationship's protocol, or changes a quality goal. Link the record to the elements it affects. MUST NOT bury decisions in diagram notes.

## Rule 15: Add the supporting text

Each architecture description SHOULD also state the key quality goals, constraints, main risks and the owning team of each container. Keep this text short and next to the diagrams.

## Rule 16: Keep the architecture under version control

Store models, diagrams and decision records in version control, next to the code where possible, and review changes like code. Update the model in the same change that adds a container or changes a relationship or a technology. Give each architecture description an owner.

## Rule 17: Show how commands, queries and events travel

A relationship that carries commands or events MUST be marked asynchronous, and one that carries queries synchronous (API Rules 4 and 5). Draw a Dynamic diagram for each command whose outcome another container reacts to, showing its acceptance, the outcome event and every consumer (API Rule 6).

```text
1. Web app sends PlaceOrderCommand to Order API [HTTPS/JSON]
2. Order API publishes OrderPlacedEvent to Message broker [AMQP, async]
3. Billing service consumes OrderPlacedEvent from Message broker [AMQP, async]
```

## Rule 18: Align containers with bounded contexts

Each container MUST belong to one bounded context (Data Rule 8), stated in its description or properties. A data store MUST be written by one container only, the owner of its data (Data Rule 16). Other containers read it through that owner's API or events.
