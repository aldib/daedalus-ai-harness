---
paths:
  - "**/*.tsp"
  - "**/tspconfig.yaml"
---

# Data Implementation General Rules

These rules apply when you write or change the source files of a data model. They say how to implement the design rules in `rules/data/design/`. Every design file wins over this file in any conflict, and this file wins over `rules/data/implementation/typespec_rules.md`, which holds the TypeSpec language rules. MUST, SHOULD and MAY are used as defined in `rules/api/design/general_rules.md`.

## Rule 1: Write every data model in TypeSpec

Every data model MUST be written in TypeSpec, in `.tsp` files. MUST NOT hand-write an OpenAPI, JSON Schema, protobuf or GraphQL schema for a data model. One source keeps every output format consistent.

## Rule 2: Generate every other format with an emitter

OpenAPI, JSON Schema, protobuf and GraphQL files MUST be generated from TypeSpec by emitters listed in `tspconfig.yaml`. MUST NOT edit a generated file. Change the TypeSpec and generate again.

```yaml
emit:
  - "@typespec/openapi3"
  - "@typespec/protobuf"
options:
  "@typespec/openapi3":
    openapi-versions: ["3.1.0"]
```

## Rule 3: Generated output meets the design rules

Each generated file MUST comply with its design file: OpenAPI with `rules/data/design/openapi_rules.md`, protobuf with `rules/data/design/protobuf_rules.md` and GraphQL with `rules/data/design/graphql_rules.md`. Where an emitter cannot produce a required construct, list the gap and the design rule it misses in the model's `README.md`.

## Rule 4: Compile and format cleanly in CI

CI MUST run `tsp compile . --warn-as-error` and `tsp format --check "**/*.tsp"`, and fail on any error. If generated files are committed, CI MUST generate them again and fail on any difference.

## Rule 5: Pin the TypeSpec toolchain

Every `@typespec/*` package MUST be pinned to an exact version in `package.json`, with a committed lock file. Emitter output can change between versions, so upgrade on purpose and review the generated difference.
