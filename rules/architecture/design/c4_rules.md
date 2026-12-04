# C4 Architecture Rules

These rules apply to every software architecture description written in the C4 style. They hold whatever tool or notation draws the diagrams. Use them when you write, review or generate architecture diagrams and their descriptions. Where the architecture describes APIs, it must also match `api-design-general-principles.md`. MUST and MUST NOT are absolute. SHOULD can be broken for a documented reason. MAY is optional.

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

Draw a Component diagram only for a container that is complex or important to understand. A component is a group of related functionality behind a clear interface, such as `OrderCommandHandler`. SHOULD NOT draw Component diagrams for every container.

## Rule 5: Generate Code diagrams, or skip them

The Code level is optional. SHOULD generate it from the code when it is needed. MUST NOT maintain it by hand, because it goes out of date quickly.

## Rule 6: Use supplementary diagrams where needed

- Use a System Landscape diagram to show how several systems relate across the organisation.
- Use a Dynamic diagram to show the order of interactions in one important flow, with numbered steps.
- Use a Deployment diagram to show where containers run, such as environments, nodes and regions. Draw one per environment where they differ.

## Rule 7: Describe every element the same way

Every element MUST show:

- its name
- its type (person, software system, container or component)
- its technology, for containers and components
- a short description of what it does.

```text
Order API
[Container: Java, Spring Boot]
Accepts order commands and answers order queries.
```

## Rule 8: Label every relationship

Every arrow MUST have a label that says what happens, in the direction of the arrow. Use a verb phrase, such as "Sends order commands to". At Container and Component level, add the technology or protocol, such as "HTTPS/JSON" or "AMQP".

- Arrows point one way. If data flows both ways for different reasons, draw two arrows.
- MUST NOT use labels such as "Uses", "Calls" or "Data" alone.
- Say whether a relationship is synchronous or asynchronous where it matters, such as commands sent through a broker.

## Rule 9: Make each diagram stand alone

Every diagram MUST have:

- a title that states the level and scope, such as "Container diagram: Order system"
- a key that explains shapes, colours, line styles and borders
- a short description of what the diagram shows.

A reader MUST be able to understand the diagram without anyone explaining it.

## Rule 10: Keep notation simple and consistent

- Use the same shapes, colours and line styles for the same kinds of element across all diagrams.
- Do not rely on colour alone. Every meaning must also show in text or line style.
- Mark external systems and people clearly, with a different style from those inside the system.
- Draw the system boundary at Container and Component level.

## Rule 11: Keep diagrams readable

- SHOULD keep a diagram to about 20 elements. Split it if it grows beyond that.
- Avoid crossing lines where possible.
- Use the domain's language for names. Define every acronym or leave it out.
- MUST NOT show detail that the audience for that level does not need.

## Rule 12: Model once, draw many views

SHOULD define elements and relationships once in a single model, and draw each diagram as a view of that model. This keeps names and relationships the same across diagrams. Prefer diagrams as code, in a text format that can be versioned and reviewed.

## Rule 13: Show the real architecture

Diagrams MUST match the system as built, or be labelled as a target or proposed state. MUST NOT mix current and future state in one diagram without marking which is which.

## Rule 14: Record decisions separately

Record important architecture decisions as Architecture Decision Records. Each one covers the context, the decision, the options considered and the consequences. Link the record to the elements it affects. MUST NOT bury decisions in diagram notes.

## Rule 15: Add the supporting text

Each architecture description SHOULD also cover the key quality goals, constraints, main risks and the ownership of each container. Keep this text short and next to the diagrams.

## Rule 16: Keep the architecture under version control

Store diagrams, models and decision records in version control, close to the code where possible. Review changes like code. Update the diagrams whenever a container, a relationship or a technology changes. Give each architecture description an owner and review it regularly.