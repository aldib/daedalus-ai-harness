---
paths:
  - "**/*.dsl"
---

# Structurizr C4 Rules

These rules apply to every C4 architecture written in the Structurizr DSL. They apply `rules/architecture/design/general_rules.md` to Structurizr. That file wins in any conflict, and its rules are not repeated here. MUST, SHOULD and MAY are used as defined in `rules/api/design/general_rules.md`. "General Rule n" refers to `rules/architecture/design/general_rules.md`.

## Rule 1: One workspace per system

Each software system MUST have one `workspace.dsl` with a name and a description, in version control next to the code. Split a large model into files with `!include`. Use `workspace extends` to build on a shared landscape workspace.

```text
docs/architecture/workspace.dsl
docs/architecture/model/*.dsl
docs/architecture/documentation/*.md
docs/architecture/decisions/
```

## Rule 2: Define the model once

Every person, system, container, component and relationship MUST be defined once in `model`. Views only select from the model (general Rule 12). MUST NOT draw elements by hand in another tool.

## Rule 3: Use hierarchical identifiers

The workspace MUST start with `!identifiers hierarchical`. Identifiers use `camelCase`, such as `orderSystem.orderApi`. Element names use the domain's language.

## Rule 4: Describe every element in full

- Every element MUST have a name and a description. Containers and components MUST also have a technology (general Rule 7).
- Tag external people and systems `"External"`.
- Give every container an `owner` and a `boundedContext` property (general Rules 15 and 18).
- Wrap the containers of one bounded context in a `group` named after it.

```text
orderSystem = softwareSystem "Order system" "Lets customers place and track orders." {
  group "Sales" {
    orderApi = container "Order API" "Accepts order commands and answers order queries." "Java, Spring Boot" {
      properties {
        "owner" "Sales team"
        "boundedContext" "Sales"
      }
    }
  }
}
```

## Rule 5: Label every relationship with a description and technology

Every `->` relationship MUST have a verb-phrase description. At container and component level it MUST also have a technology (general Rule 8). Tag a relationship that carries commands or events `"Async"` (general Rule 17).

```text
customer -> orderSystem.webApp "Places orders using"
orderSystem.webApp -> orderSystem.orderApi "Sends order commands to" "HTTPS/JSON" "Async"
orderSystem.orderApi -> orderSystem.broker "Publishes order events to" "AMQP" "Async"
```

## Rule 6: Define one view per level and scope

- Every system MUST have a `systemContext` view and a `container` view.
- Add `component` views only as general Rule 4 allows.
- Add `systemLandscape`, `dynamic` and `deployment` views as general Rule 6 describes.
- Every view MUST have a unique key in `kebab-case`, a title and a description.

```text
container orderSystem "order-system-containers" "Container diagram: Order system" {
  include *
  autoLayout lr
}
```

## Rule 7: Keep views focused

Use `include` and `exclude` to show only what the view's audience needs. SHOULD use `autoLayout`, so the layout stays correct as the model changes. Where manual layout is required, state the reason in the view's description.

## Rule 8: Model deployment per environment

Define one `deploymentEnvironment` per environment that differs, such as `"Development"` and `"Production"`, with `deploymentNode`, `infrastructureNode` and `containerInstance`. Use the same environment names in every workspace.

## Rule 9: Use dynamic views for command flows

Write a `dynamic` view for each flow general Rule 17 requires. Its steps MUST be in order and MUST match relationships in the model.

## Rule 10: Style through tags in one place

Define all styles in one `styles` block or a shared theme, and style by tag, not by single element. Every style MUST stand for one meaning, which the automatic key then explains (general Rule 10).

```text
styles {
  element "Person"   { shape Person }
  element "Database" { shape Cylinder }
  element "External" { background #999999 }
  relationship "Async" { dashed true }
}
```

## Rule 11: Mark current and target state

Tag elements and relationships that don't exist yet `"Proposed"`, and give the tag a distinct style. MUST NOT show a proposed element in a current-state view without that tag (general Rule 13).

## Rule 12: Attach documentation and decisions

- Put supporting text (general Rule 15) in Markdown files, and attach it with `!docs`.
- Attach the ADR folder with `!adrs`, using the adr-tools importer. MUST NOT copy ADR content into the DSL.

```text
!docs documentation
!adrs decisions adrtools
```

## Rule 13: Validate in CI

CI MUST parse every change with `structurizr-cli validate -workspace workspace.dsl`, or an equivalent tool, and block the merge on any error. CI SHOULD also fail when a view is empty.
