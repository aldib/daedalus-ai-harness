---
paths:
  - "**/*.feature"
  - "**/*.{mmd,mermaid}"
applyTo: "**/*.feature,**/*.mmd,**/*.mermaid"
---

# Functional Requirements Rules

These rules apply to every functional requirement, written in Behaviour-Driven Development (BDD) style. Use them when you write, review or generate requirements, acceptance criteria or scenarios. `rules/functional_requirements/design/gherkin_rules.md` applies them to Gherkin and `rules/functional_requirements/design/mermaid_usecase_rules.md` to use case diagrams. This file wins over both. Requirements that describe API behaviour must also match `rules/api/design/general_rules.md`, which wins in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "API Rule n" refers to `rules/api/design/general_rules.md`.

## Rule 1: Write functional requirements as Gherkin features

Every functional requirement MUST be written as a Gherkin `.feature` file that follows `rules/functional_requirements/design/gherkin_rules.md`. One format lets the same text serve as the requirement and as an automated acceptance test.

## Rule 2: Start each requirement with a user story

Every requirement MUST open with a story that names the role, the need and the benefit. The benefit MUST state business value, not a technical step.

```text
As a customer
I want to place an order for items in my basket
So that I receive the goods I chose
```

## Rule 3: State the business rules explicitly

List the business rules behind each story, each stated as a fact. Every rule MUST have at least one scenario that illustrates it, grouped under that rule.

```text
Rule: An order needs at least one item
  Scenario: Order is rejected when the basket is empty
```

## Rule 4: Use Given, When, Then for their purpose

- Given sets up the state before the behaviour. It describes facts, not actions.
- When is the single action or event under test.
- Then states the observable outcome.

A scenario MUST have exactly one When. MUST NOT put checks in Given or When.

## Rule 5: Write declaratively, not imperatively

Describe what the system does, not how a user operates it. MUST NOT mention buttons, fields, pages, clicks, URLs or technical calls.

```text
Good: When the customer places the order
Bad:  When the customer clicks "Submit" on the checkout page
```

## Rule 6: Test one behaviour per scenario

Each scenario MUST cover one behaviour of one rule. If it needs a second action to reach a second outcome, split it. A scenario MUST have at most seven steps, and SHOULD have at least three.

## Rule 7: Use the domain's language

Use the terms of the bounded context's glossary (`rules/api/design/general_rules.md` Rule 25), with the same meaning every time. MUST NOT use code, table or class names, or technical terms that are not in the glossary.

## Rule 8: Give each scenario a title that states the behaviour

The title MUST say what happens and when, such as "Order is rejected when the basket is empty". MUST NOT use titles such as "Test 1" or "Happy path".

## Rule 9: Include only details that matter

Include a value only if it affects the outcome. Where values matter, use concrete, realistic ones.

```text
Given the basket is worth €120.00
And orders over €100.00 have free delivery
When the customer places the order
Then the delivery charge is €0.00
```

## Rule 10: Cover failure and edge cases

Every rule MUST have scenarios for the expected path and its main failure paths. SHOULD add boundary cases: at a limit, just below and just above.

## Rule 11: Use example tables for variations of one rule

When the same behaviour varies only by data, write one scenario with a table of examples. MUST NOT use one table to combine different behaviours. Name the columns after the domain values.

```text
Scenario Outline: Delivery charge depends on order value
  Given the order value is <value>
  When the customer places the order
  Then the delivery charge is <charge>

  Examples:
    | value   | charge |
    | €99.99  | €4.95  |
    | €100.00 | €0.00  |
```

## Rule 12: Keep shared context short

Put Given steps that every scenario in a requirement needs in one shared context of four steps or fewer. MUST NOT put When or Then steps in shared context.

## Rule 13: Make scenarios independent

Each scenario MUST hold true on its own and in any order. MUST NOT rely on the state left by another scenario.

## Rule 14: Describe asynchronous outcomes explicitly

A command is accepted, not completed (API Rule 4). Its Then steps MUST say that it was accepted and which outcome follows. Each command MUST have a scenario for its success outcome and for its main failure outcome (API Rule 6).

```text
When the customer places the order
Then the order is accepted for processing
And the customer is notified that the order was placed
```

## Rule 15: Trace actions to commands and queries

Each When SHOULD match one command or query of the API and use its domain verb, such as "places the order" for `PlaceOrderCommand` (API Rule 9). A When that matches no command or query reveals a missing operation or a misnamed step.

## Rule 16: Make every outcome verifiable

Each Then MUST state an outcome that can be checked as true or false. MUST NOT use vague outcomes such as "the system works correctly".

## Rule 17: Keep non-functional requirements separate

Write performance, security and availability targets as separate, measurable requirements, such as "p95 response under 300 ms". Include one in a scenario only when it is part of the behaviour, such as "the customer is told within 2 seconds".

## Rule 18: Agree scenarios before building

A requirement is ready only when business, development and testing have agreed its rules and scenarios, for example in an example mapping session. Record open questions instead of guessing.

## Rule 19: Organise and label requirements

Group requirements by bounded context, then by business capability. Give each requirement a stable identifier for traceability. Use a small, agreed set of labels, such as "smoke" or "work in progress".

## Rule 20: Treat scenarios as living documentation

Keep requirements under version control and link them to automated tests. Update a scenario in the same change as the behaviour, and remove scenarios for retired behaviour. When a scenario fails, decide whether the code or the requirement is wrong before you change either.
