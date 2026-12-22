---
paths:
  - "**/decisions/*.md"
  - "**/adr/*.md"
  - "**/.adr-dir"
applyTo: "**/decisions/*.md,**/adr/*.md,**/.adr-dir"
---

# Architecture Decision Record Rules

These rules apply to every Architecture Decision Record (ADR). They set the format that `rules/architecture/design/general_rules.md` Rule 14 requires. That file decides which decisions need an ADR, and wins in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`.

## Rule 1: Use the adr-tools layout

ADRs MUST follow the conventions of adr-tools (https://github.com/npryce/adr-tools), so the `adr` command can create and link them.

- Store ADRs in one folder, named in the `.adr-dir` file at the repository root.
- Name each file `NNNN-title-in-kebab-case.md`, with a four-digit sequence number, such as `0002-publish-order-events-asynchronously.md`.
- Create an ADR with `adr new`. The first ADR records the decision to use ADRs.

## Rule 2: Use the standard sections

Each ADR MUST have a `# <number>. <Title>` line, an ISO 8601 date, and the sections `Status`, `Context`, `Decision` and `Consequences`, in that order.

```markdown
# 2. Publish order events asynchronously

Date: 2026-12-04

## Status

Accepted

## Context

Billing must react to placed orders. Options: call Billing synchronously, or publish an event.

## Decision

We will publish `OrderPlacedEvent` to the message broker.

## Consequences

Billing is decoupled from the Order API. Billing sees orders a few seconds later.
```

## Rule 3: Fill each section with what it is for

- Context MUST state the forces behind the decision and list every option considered, with its main trade-off.
- Decision MUST state the choice in the active voice, starting "We will".
- Consequences MUST state what becomes easier and what becomes harder.
- Name every affected element with its `unique-id` from the CALM architecture, such as `order-api` (`rules/architecture/design/calm_rules.md` Rule 3).

## Rule 4: Record one decision per ADR

Each ADR MUST record one decision. SHOULD keep it under 60 lines. Split a decision that needs "and" in its title.

## Rule 5: Supersede, never rewrite

Status MUST be `Proposed`, `Accepted`, `Deprecated` or `Superseded`. Change an accepted decision with a new ADR created by `adr new -s <number>`, which links both records, such as `Superseded by [3. Use event streaming](0003-use-event-streaming.md)`. MUST NOT renumber, rename, delete or rewrite the decision of an accepted ADR.
