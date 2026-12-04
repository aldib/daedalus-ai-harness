# Functional Requirements Rules

These rules apply to functional requirements that SHOULD be written in Behaviour-Driven Development (BDD) style. Use them when you write, review or generate requirements, acceptance criteria or scenarios. Requirements that describe API behaviour must also match `api-design-general-principles.md`. MUST and MUST NOT are absolute. SHOULD can be broken for a documented reason. MAY is optional.

## Rule 1: Start each requirement with a user story

Every requirement MUST open with a story that names the role, the need and the benefit. The benefit MUST state business value, not a technical step.

```text
As a customer
I want to place an order for items in my basket
So that I receive the goods I chose
```

## Rule 2: State the business rules explicitly

List the business rules behind each story. Each rule MUST have one meaning and at least one scenario that illustrates it. Group scenarios under the rule they illustrate.

```text
Rule: An order needs at least one item
  Scenario: Order is rejected when the basket is empty
```

## Rule 3: Use Given, When, Then for their purpose

- Given sets up the state before the behaviour. It describes facts, not actions.
- When is the single action or event under test.
- Then states the observable outcome.

A scenario MUST have exactly one When. MUST NOT put checks in Given or When.

## Rule 4: Write declaratively, not imperatively

Describe what the system does, not how a user operates it. MUST NOT mention buttons, fields, pages, clicks, URLs or technical calls.

```text
Good: When the customer places the order
Bad:  When the customer clicks "Submit" on the checkout page
```

## Rule 5: Test one behaviour per scenario

Each scenario MUST cover one behaviour of one rule. If it needs a second action to reach a second outcome, split it. Keep scenarios to about three to seven steps.

## Rule 6: Use the domain's language

Use the terms from the domain glossary, with the same meaning every time. A business expert MUST be able to read and confirm every scenario. MUST NOT use code, table or class names.

## Rule 7: Give each scenario a title that states the behaviour

The title MUST say what happens and when, such as "Order is rejected when the basket is empty". MUST NOT use titles such as "Test 1" or "Happy path".

## Rule 8: Include only details that matter

Include data only if it affects the outcome. Leave out incidental values unless the rule depends on them. Where values matter, use concrete, realistic ones.

```text
Given the basket is worth €120.00
And orders over €100.00 have free delivery
When the customer places the order
Then the delivery charge is €0.00
```

## Rule 9: Cover failure and edge cases

Every rule MUST have scenarios for the expected path and the main failure paths. SHOULD add boundary cases: at a limit, just below and just above.

## Rule 10: Use example tables for variations of one rule

When the same behaviour varies only by data, write one scenario with a table of examples. MUST NOT use one table to combine different behaviours. Keep tables short and name the columns clearly.

```text
Scenario: Delivery charge depends on order value
  Given the order value is <value>
  When the customer places the order
  Then the delivery charge is <charge>

  | value   | charge |
  | €99.99  | €4.95  |
  | €100.00 | €0.00  |
```

## Rule 11: Keep shared context short

Put Given steps that every scenario in a requirement needs in one shared context. Keep it to a few lines. MUST NOT put When or Then steps in shared context.

## Rule 12: Make scenarios independent

Each scenario MUST hold true on its own and in any order. MUST NOT rely on the state left by another scenario.

## Rule 13: Describe asynchronous outcomes explicitly

Where an action is asynchronous, the Then steps MUST say that it was accepted and which outcome follows. MUST NOT assume the change is complete as soon as it is accepted.

```text
When the customer places the order
Then the order is accepted for processing
And the customer is notified that the order was placed
```

## Rule 14: Make every outcome verifiable

Each Then MUST state an outcome that can be checked as true or false. MUST NOT use vague outcomes such as "the system works correctly".

## Rule 15: Keep non-functional requirements separate

SHOULD write performance, security and availability targets as separate, measurable requirements. Include them in a scenario only when they are part of the behaviour, such as "the customer is told within 2 seconds".

## Rule 16: Agree scenarios before building

Business, development and testing SHOULD write scenarios together, for example in an example mapping session. Record open questions instead of guessing. A requirement is ready only when its rules and scenarios are agreed.

## Rule 17: Organise and label requirements

Group requirements by business capability, then by domain or bounded context. Give each requirement a stable identifier for traceability. Use a small, agreed set of labels, such as "smoke" or "in progress".

## Rule 18: Treat scenarios as living documentation

Keep requirements under version control and SHOULD link them to automated tests. Update a scenario when the behaviour changes, and remove scenarios for retired behaviour. When a scenario fails, find out whether the code or the requirement is wrong before you change either.