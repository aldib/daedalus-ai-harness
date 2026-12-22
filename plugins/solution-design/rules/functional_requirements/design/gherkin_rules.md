---
paths:
  - "**/*.feature"
applyTo: "**/*.feature"
---

# Gherkin BDD Rules

These rules apply to every requirement written in Gherkin, in `.feature` files. They apply `rules/functional_requirements/design/general_rules.md` to Gherkin. That file wins in any conflict, and its rules are not repeated here. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/functional_requirements/design/general_rules.md`.

Use Gherkin 6 or later, so that the `Rule` keyword is available.

## Rule 1: One feature per file

Each `.feature` file MUST hold exactly one `Feature`, covering one business capability. Name the file after the feature in `kebab-case`, in a folder per bounded context (general Rule 19), under the source root that `rules/functional_requirements/implementation/general_workflow.md` Rule 1 sets.

```text
<doc_src_root_folder>/requirements/functional/sales/place-order.feature
<doc_src_root_folder>/requirements/functional/billing/issue-invoice.feature
```

## Rule 2: Put the user story in the feature description

The text under `Feature` MUST be the user story (general Rule 2). The feature title names the capability, not a screen or a component.

```gherkin
Feature: Place an order
  As a customer
  I want to place an order for items in my basket
  So that I receive the goods I chose
```

## Rule 3: Group scenarios under the Rule keyword

Each business rule MUST be a `Rule` block with its scenarios inside it (general Rule 3). The `Rule` title states the rule as a fact. MUST NOT leave scenarios outside a `Rule` when the feature has more than one rule.

```gherkin
Rule: An order needs at least one item

  Scenario: Order is rejected when the basket is empty
    Given the customer's basket is empty
    When the customer places the order
    Then the order is rejected because it has no items
```

## Rule 4: Use step keywords strictly

- Use `And` and `But` only to continue the keyword above them. MUST NOT start a scenario with `And` or `But`.
- MUST NOT use `*` in place of a keyword.
- Write steps in the present tense and the third person, such as "the customer places the order".

## Rule 5: Name scenarios uniquely

Scenario titles MUST be unique within a feature. Use `Scenario` throughout the project. MUST NOT mix in its synonym `Example`.

## Rule 6: Use Scenario Outline only for data variations

Use `Scenario Outline` with `Examples` for the case general Rule 11 describes.

- Placeholders MUST use `<name>` and match the column headers exactly.
- SHOULD keep each table to ten rows or fewer.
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

`Background` is the shared context of general Rule 12, so it MUST contain only `Given` steps that every scenario below it needs. Put a `Background` inside a `Rule` when only that rule's scenarios need it.

## Rule 8: Use data tables and doc strings sparingly

- Use a data table when a step needs a small set of structured values, such as the items in a basket.
- Use a doc string (`"""`) only for text that matters to the outcome, such as a message shown to the customer.
- MUST NOT paste technical payloads such as JSON or XML into a step (general Rule 5).

```gherkin
Given the basket contains:
  | item       | quantity | price  |
  | Desk lamp  | 1        | €45.00 |
  | Light bulb | 4        | €5.00  |
```

## Rule 9: Write reusable, parameterised steps

Write each step so one step definition serves many scenarios. Put changing values in quotes or as numbers, such as `Given the order value is €120.00`. Use the same wording for the same step everywhere. MUST NOT write near-duplicate steps that differ only in phrasing.

## Rule 10: Tag consistently

- Keep the agreed tags, each with its meaning, in `<doc_src_root_folder>/requirements/functional/README.md`. MUST NOT use a tag that is not listed there.
- Write tags in `kebab-case`, such as `@smoke` or `@work-in-progress`.
- Tag each feature with its requirement identifier, such as `@req-123` (general Rule 19).
- Put tags for the whole feature on `Feature`, and tags for one scenario on that scenario.
- Remove `@work-in-progress` once the feature is agreed (general Rule 18).

## Rule 11: Use comments only for notes

Use `#` comments only for brief notes, such as an open question. MUST NOT use comments to hold requirements or disabled scenarios. Tag the scenario `@pending` instead, or remove it.

## Rule 12: Format and lint in CI

- Indent with two spaces per level, and align table columns with pipes.
- Leave one blank line between scenarios, and between a `Rule` and its first scenario.
- Use one spoken language per file. Add a `# language:` header if it is not English.
- CI MUST lint every feature with gplint, configured as Step 4 of `rules/functional_requirements/implementation/general_workflow.md` sets out.
