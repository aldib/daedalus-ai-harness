# Structurizr C4 Rules

These rules apply to every C4 architecture written in the Structurizr DSL. They put `c4-architecture-rules.md` into Structurizr terms. That file wins in any conflict, and its rules are not repeated here. MUST and MUST NOT are absolute. SHOULD can be broken for a documented reason. MAY is optional.

## Rule 1: One workspace per system

Each software system MUST have one `workspace.dsl` file in version control, next to the code. Give the workspace a name and a description. Split a large model into files with `!include`. Use `extends` to build on a shared landscape workspace.

```text
docs/architecture/workspace.dsl
docs/architecture/model/*.dsl
docs/architecture/decisions/
```

## Rule 2: Define the model once

Every person, system, container, component and relationship MUST be defined once in `model`. Views only select from the model (general Rule 12). MUST NOT draw elements by hand in another tool.

## Rule 3: Use hierarchical identifiers

Put `!identifiers hierarchical` at the top of the workspace. Identifiers use `camelCase`, such as `orderSystem.orderApi`. Element names use the domain's language.

## Rule 4: Describe every element in full

Every element MUST have a name and a description. Containers and components MUST also have a technology (general Rule 7). Mark external people and systems with a tag, such as `"External"`.

```text
orderSystem = softwareSystem "Order system" "Lets customers place and track orders." {
  orderApi = container "Order API" "Accepts order commands and answers order queries." "Java, Spring Boot"
  orderDb = container "Order database" "Stores orders." "PostgreSQL" "Database"
}
```

## Rule 5: Label every relationship with a description and technology

Every `->` relationship MUST have a verb-phrase description. At container and component level it MUST also have a technology (general Rule 8). Tag asynchronous relationships `"Async"` and style them with a dashed line.

```text
customer -> orderSystem.webApp "Places orders using"
orderSystem.webApp -> orderSystem.orderApi "Sends order commands to" "HTTPS/JSON"
orderSystem.orderApi -> orderSystem.broker "Publishes order events to" "AMQP" "Async"
```

## Rule 6: Define one view per level and scope

- Every system MUST have a `systemContext` view and a `container` view.
- Add `component` views only for complex containers (general Rule 4).
- Use `systemLandscape`, `dynamic` and `deployment` views as general Rule 6 describes.
- Every view MUST have a unique key in `kebab-case`, a title and a description.
- MUST NOT write Code-level views. Generate them from code if they are needed.

```text
container orderSystem "order-system-containers" "Container diagram: Order system" {
  include *
  autoLayout lr
}
```

## Rule 7: Keep views focused

Use `include` and `exclude` to show only what the audience needs. SHOULD use `autoLayout` so the layout stays correct as the model changes. Where manual layout is required, document the reason.

## Rule 8: Model deployment per environment

Define one `deploymentEnvironment` per environment that differs, such as `"Development"` and `"Production"`. Use `deploymentNode`, `infrastructureNode` and `containerInstance`. Name environments the same way across all workspaces.

## Rule 9: Use dynamic views for key flows

Use a `dynamic` view for each important flow, such as placing an order. Steps are listed in order and MUST match relationships in the model. Show asynchronous steps with the `"Async"` tag.

## Rule 10: Style through tags in one place

Define all styles in one `styles` block or a shared theme. Style by tag, not by single element. Every view shows the automatic key, so every style MUST map to a clear meaning (general Rule 10).

```text
styles {
  element "Person"   { shape Person }
  element "Database" { shape Cylinder }
  element "External" { background #999999 }
  relationship "Async" { dashed true }
}
```

## Rule 11: Mark current and target state

Use the tag `"Proposed"` for elements and relationships that don't exist yet, and style them so they stand out. MUST NOT show proposed elements in a current-state view without that tag (general Rule 13).

## Rule 12: Add documentation with !docs

Put supporting text (general Rule 15) in Markdown files and attach it with `!docs`. Keep each file short and link it to the system it describes.

## Rule 13: Write ADRs in adr-tools format

Architecture decisions MUST be written in the format used by adr-tools (https://github.com/npryce/adr-tools), so the `adr` command can create and link them.

- Store ADRs in one folder, recorded in the `.adr-dir` file at the repository root.
- Name each file `NNNN-title-in-kebab-case.md`, with a four-digit sequence number, such as `0002-publish-order-events-asynchronously.md`.
- MUST NOT renumber, rename or delete an ADR. Supersede it instead.
- Create ADRs with `adr new`, and supersede them with `adr new -s <number>`.
- The first ADR records the decision to use ADRs.

Each ADR MUST use this structure:

```markdown
# 2. Publish order events asynchronously

Date: 2026-12-04

## Status

Accepted

## Context

Why the decision is needed.

## Decision

What was decided.

## Consequences

What follows, good and bad.
```

- The title line is `# <number>. <Title>`.
- The date is ISO 8601 (`YYYY-MM-DD`).
- Status is `Proposed`, `Accepted`, `Deprecated` or `Superseded`, with links such as `Superseded by [3. Use event streaming](0003-use-event-streaming.md)`.

## Rule 14: Import ADRs into the workspace

Attach the ADR folder with `!adrs`, using the adr-tools importer. Link each ADR to the elements it affects in the ADR text. MUST NOT copy ADR content into the DSL.

```text
!adrs ../decisions adrtools
```

## Rule 15: Validate in CI

Check every change in CI by parsing the workspace with the Structurizr CLI or an equivalent tool. A change MUST NOT be merged if the workspace fails to parse, a view is empty, or an ADR is missing a required section.