# Gherkin BDD Rules

These rules apply to every requirement written in Gherkin, in `.feature` files. They put `bdd-functional-requirements-rules.md` into Gherkin terms. That file wins in any conflict, and its rules are not repeated here. MUST and MUST NOT are absolute. SHOULD can be broken for a documented reason. MAY is optional.

Use Gherkin 6 or later, so that the `Rule` keyword is available.

## Rule 1: One feature per file

Each `.feature` file MUST hold exactly one `Feature`, covering one business capability. Name the file after the feature in `kebab-case`, such as `place-order.feature`. Put files in a folder per domain or bounded context.

## Rule 2: Put the user story in the feature description

The text under `Feature` MUST be the user story (general Rule 1). The feature title names the capability, not a screen or a component.

```gherkin
Feature: Place an order
  As a customer
  I want to place an order for items in my basket
  So that I receive the goods I chose
```

## Rule 3: Group scenarios under the Rule keyword

Each business rule MUST be a `Rule` block, with its scenarios inside it (general Rule 2). The `Rule` title states the rule as a fact. MUST NOT leave scenarios outside a `Rule` when the feature has more than one rule.

```gherkin
Rule: An order needs at least one item

  Scenario: Order is rejected when the basket is empty
    Given the customer's basket is empty
    When the customer places the order
    Then the order is rejected because it has no items
```

## Rule 4: Use step keywords strictly

- Each scenario MUST have exactly one `When` (general Rule 3).
- Use `And` and `But` only to continue the keyword above them.
- MUST NOT start a scenario with `And` or `But`.
- MUST NOT use `*` in place of a keyword.
- Write steps in the present tense and the third person, such as "the customer places the order".

## Rule 5: Name scenarios by behaviour

The `Scenario` title MUST state the behaviour and its condition (general Rule 7). Titles MUST be unique within a feature. `Example` MAY be used as a synonym for `Scenario`, but use one of them consistently across the project.

## Rule 6: Use Scenario Outline only for data variations

Use `Scenario Outline` with `Examples` when one behaviour varies only by data (general Rule 10).

- Placeholders MUST use `<name>` and match the column headers exactly.
- Each `Examples` row MUST illustrate the same behaviour.
- SHOULD keep tables under about ten rows.
- Several `Examples` blocks MAY be used, each with a title, to separate valid and invalid cases.

```gherkin
Scenario Outline: Delivery charge depends on order value
  Given the order value is <value>
  When the customer places the order
  Then the delivery charge is <charge>

  Examples: Around the free delivery limit
    | value   | charge |
    | €99.99  | €4.95  |
    | €100.00 | €0.00  |
```

## Rule 7: Keep Background to shared Given steps

`Background` MUST contain only `Given` steps that every scenario below it needs (general Rule 11). Keep it to about four steps. A `Background` inside a `Rule` applies only to that rule. Prefer that to a feature-wide `Background` when only some scenarios need it.

## Rule 8: Use data tables and doc strings sparingly

- Use a data table when a step needs a small set of structured values, such as the items in a basket.
- Use a doc string (`"""`) only for a block of text that matters to the outcome, such as a message shown to the customer.
- MUST NOT paste technical payloads such as JSON or XML into a step (general Rule 4).

```gherkin
Given the basket contains:
  | item       | quantity | price  |
  | Desk lamp  | 1        | €45.00 |
  | Light bulb | 4        | €5.00  |
```

## Rule 9: Write reusable, parameterised steps

Write steps so that one step definition can serve many scenarios. Put values that change in quotes or numbers, such as `Given the order value is €120.00`. Use the same wording for the same step everywhere. MUST NOT write near-duplicate steps that differ only in phrasing.

## Rule 10: Tag consistently

- Keep an agreed list of tags in one place. MUST NOT invent tags ad hoc.
- Use `kebab-case` for tags, such as `@smoke` or `@work-in-progress`.
- Link each feature or scenario to its requirement with an ID tag, such as `@req-123`.
- Put tags that apply to the whole feature on `Feature`. Put tags that apply to one scenario on that scenario.
- Remove `@work-in-progress` before a feature is treated as agreed.

## Rule 11: Use comments only for notes

Use `#` comments only for brief notes, such as an open question. MUST NOT use comments to hold requirements or disabled scenarios. Use a tag such as `@pending` instead, or remove the scenario.

## Rule 12: Format files consistently

- Indent with two spaces per level.
- Leave one blank line between scenarios, and between a `Rule` and its first scenario.
- Align table columns with pipes.
- Use one spoken language per file. Add a `# language:` header if it is not English.
- Run a Gherkin linter in CI to check structure, duplicate titles and tag use.