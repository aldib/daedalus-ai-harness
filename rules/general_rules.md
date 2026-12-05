---
paths:
  - "**/*.tsp"
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
  - "**/*.feature"
  - "**/*.dsl"
  - "**/adr/**/*.md"
---

# General Rules for Every Rule File

These rules apply to every file under `rules/`, whatever the artefact: API, data model, architecture or functional requirement. This file owns the meaning of MUST, SHOULD and MAY, the exception process and the order of precedence. It wins over every other file under `rules/`.

## Rule 1: MUST, SHOULD and MAY

- MUST and MUST NOT are absolute.
- SHOULD can be broken only for a reason recorded in a comment next to the exception and approved by the owner of the artefact, such as the API's owner for an API.
- MAY is optional.

## Rule 2: Exceptions to a MUST need a change to the rule

Nobody can break a MUST in one artefact. To allow it, change the rule in its file, review the change and record the reason in the commit message.

## Rule 3: Order of precedence

When two files conflict, the earlier one wins:

1. `rules/general_rules.md`.
2. `rules/api/design/general_rules.md`, which owns identifiers, dates, money, naming suffixes, commands, queries, events and errors.
3. `rules/data/design/general_rules.md`, which owns bounded contexts, ownership, and data modelling.
4. The other `general_rules.md` files, then the technology files next to them.
5. Implementation files. They never override a design file.

## Rule 4: Fix a conflict at its source

When you find two rules that disagree, change the lower-ranked file so it points to the higher-ranked one. Do not repeat the higher-ranked rule in the lower file.
