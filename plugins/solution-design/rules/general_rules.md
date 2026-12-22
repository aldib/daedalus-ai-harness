---
paths:
  - "**/*.proto"
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
  - "**/*.feature"
  - "**/*.{mmd,mermaid}"
  - "**/*.{architecture,pattern}.json"
  - "**/{adr,decisions}/*.md"
  - "**/{Dockerfile,Containerfile}*"
  - "**/*.{dockerfile,containerfile}"
  - "**/.{dockerignore,containerignore}"
  - "**/{compose,docker-compose}*.{yaml,yml}"
  - "**/Taskfile.yml"
  - "**/*.Taskfile.yml"
applyTo: "**/*.proto,**/*.graphql,**/*.gql,**/*openapi*.yaml,**/*openapi*.yml,**/*openapi*.json,**/*.feature,**/*.mmd,**/*.mermaid,**/*.architecture.json,**/*.pattern.json,**/adr/*.md,**/decisions/*.md,**/Dockerfile*,**/Containerfile*,**/*.dockerfile,**/*.containerfile,**/.dockerignore,**/.containerignore,**/compose*.yaml,**/compose*.yml,**/docker-compose*.yaml,**/docker-compose*.yml,**/Taskfile.yml,**/*.Taskfile.yml"
---

# General Rules for Every Rule File

These rules apply to every file under `rules/`, whatever the artefact: API, data model, architecture, functional requirement or infrastructure as code. This file owns the meaning of MUST, SHOULD and MAY, the exception process and the order of precedence. It wins over every other file under `rules/`.

## Rule 1: MUST, SHOULD and MAY

- MUST and MUST NOT are absolute.
- SHOULD can be broken only for a reason recorded in a comment next to the exception and approved by the owner of the artefact, such as the API's owner for an API.
- MAY is optional.

## Rule 2: Exceptions to a MUST need a change to the rule

Nobody can break a MUST in one artefact. To allow it, change the rule in its file, review the change and record the reason in the commit message.

## Rule 3: Order of precedence

When two files conflict, the earlier one wins:

1. `rules/general_rules.md`.
2. `solution-design:rules/api/design/general_rules.md`, which owns identifiers, dates, money, naming suffixes, commands, queries, events, errors, bounded contexts, ownership and data modelling.
3. The other `general_rules.md` files, then the technology files next to them.
4. Implementation files. They never override a design file.

## Rule 4: Fix a conflict at its source

When you find two rules that disagree, change the lower-ranked file so it points to the higher-ranked one. Do not repeat the higher-ranked rule in the lower file.

## Rule 5: Apply the four design principles

Every artefact MUST apply these four principles. The other files set how each one applies to their artefact, such as `solution-design:rules/api/design/general_rules.md` Rules 23 and 36 for reusable schemas and inheritance.

| Principle | Rule | Check |
|-----------|------|-------|
| Reusability | Define each concept once and reuse it by reference. Before you add an element, look for an existing one that does the job. | The same definition does not appear in two places. |
| Composition | Build a larger element from small, named parts, such as shared schemas, image stages, included Taskfiles or Gherkin steps. | Each part can be used and tested without the whole. |
| Separation of concerns | Give each element one responsibility, owned by one team or bounded context. | You can state its purpose in one sentence without "and". |
| Abstraction | Expose what an element does, and hide how it does it. Name elements after the domain, not the technology. | A consumer can use the element without knowing its internals. |

Apply them in proportion. MUST NOT add a shared part, a layer or an abstraction with only one user and no second user planned, because it adds cost without reuse.
