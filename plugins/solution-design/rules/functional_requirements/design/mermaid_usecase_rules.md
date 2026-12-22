---
paths:
  - "**/*.mmd"
  - "**/*.mermaid"
  - "**/*use-case*.md"
applyTo: "**/*.mmd,**/*.mermaid,**/*use-case*.md"
---

# Mermaid Use Case Diagram Rules

These rules apply to every use case diagram written in Mermaid, which gives an overview of who does what in a bounded context. `rules/functional_requirements/implementation/general_workflow.md` sets the folders and the steps that produce them. They apply `rules/functional_requirements/design/general_rules.md` to diagrams. That file wins in any conflict, and its rules are not repeated here. A diagram never replaces a Gherkin feature (general Rule 1): it is the map, and the features are the requirements. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/functional_requirements/design/general_rules.md`.

Use Mermaid 12.0.0 or later. The use case diagram is a beta feature, so its syntax may change. Pin the Mermaid version in the tool that renders the diagram.

## Rule 1: Draw one actor diagram and one use case diagram per actor

Each diagram MUST start with `usecase-beta` and cover one bounded context (`rules/api/design/general_rules.md` Rule 24). Save the diagrams next to the context's features, in the folder that `rules/functional_requirements/implementation/general_workflow.md` Rule 1 sets.

- `actors.mmd` MUST show every actor of the context and the generalizations between actors. MUST NOT show a use case or a system boundary.
- `use-cases-<actor>.mmd` MUST exist for each actor that starts a use case. It shows that actor, the use cases it starts, the include and extend links between them, and their supporting actors.

## Rule 2: Declare every actor, and name it by role

- Declare each actor with `actor Id("Label")`, because Mermaid does not infer actors from relationships.
- Name an actor by the role in the user story (general Rule 2), such as `Customer`, not by a person, a screen or a job title.
- Show an external system as an actor with the stereotype `<<System>>`.

## Rule 3: Name a use case with a verb and an object

Write each use case label as a domain verb and object in the glossary's terms (general Rule 7), such as `Place order`. Use the verb of the command or query it triggers (general Rule 15). MUST NOT name a screen, a button or a technical step.

## Rule 4: Draw one system boundary in a use case diagram

Put the use cases of a use case diagram in one `systemBoundary` titled with the context name, such as `Sales`. Mermaid allows one level, and only actors and use cases inside it, so write all relationships after it.

## Rule 5: Use the right relationship

| Relationship | Syntax | Use it when |
|--------------|--------|-------------|
| Association | `Customer --> PlaceOrder` | An actor starts a use case. Point the arrow from the initiator. |
| Supporting actor | `PayOrder -- PaymentProvider` | An actor takes part but does not start the use case. Use a line with no arrow. |
| Include | `PlaceOrder ..> : include PayOrder` | At least two use cases share mandatory behaviour. |
| Extend | `ApplyCoupon ..> : extend PlaceOrder` | The behaviour is optional and has a condition. State the condition in a `note for`. |
| Generalization | `Admin --\|> Customer` | One actor or use case specialises another of the same kind. Draw actor generalizations only in `actors.mmd`. |

MUST NOT use include or extend to show the order of steps. Steps belong in the scenarios.

## Rule 6: Trace each use case to a feature

Put a comment `%% feature: <file>` on the line above each use case, naming the `.feature` file in the same folder that holds its rules and scenarios. A use case with no feature is a gap. A feature with no use case SHOULD be added to the diagram.

## Rule 7: Keep the diagram small

A use case diagram SHOULD hold at most 12 use cases. Split a larger one by business capability (general Rule 19), as `use-cases-<actor>-<capability>.mmd`.

## Rule 8: Write valid Mermaid, not PlantUML

- Give each statement its own line. Use `%%` for comments.
- Use a `PascalCase` ID and a quoted plain-string label, such as `PlaceOrder("Place order")`.
- MUST NOT use PlantUML syntax: `as` aliases, `:Actor:`, `skinparam`, `package` blocks or `left to right` link hints. Mermaid rejects them.
- Add styling, icons, JSON tables and animation only when they carry meaning, such as a `classDef external` for external systems.

## Rule 9: Make the diagram accessible

Each diagram MUST carry `accTitle` and `accDescr` after `usecase-beta`, so a screen reader can describe it.

## Examples

```mermaid
usecase-beta
  accTitle: Sales actors
  accDescr: Customers, business customers and the payment provider system.
  actor Customer("Customer")
  actor BusinessCustomer("Business customer")
  actor PaymentProvider("Payment provider") <<System>>
  BusinessCustomer --|> Customer
```

```mermaid
usecase-beta
  accTitle: Customer use cases in Sales
  accDescr: A customer places and pays for orders. A payment provider takes part in the payment.
  direction LR
  actor Customer("Customer")
  actor PaymentProvider("Payment provider") <<System>>
  systemBoundary Sales["Sales"]
    %% feature: place-order.feature
    PlaceOrder("Place order")
    %% feature: pay-order.feature
    PayOrder("Pay order")
  end
  Customer --> PlaceOrder
  Customer --> PayOrder
  PayOrder -- PaymentProvider
```
