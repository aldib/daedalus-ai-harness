---
paths:
  - "**/*openapi*.{yaml,yml,json}"
  - "**/.spectral.yaml"
  - "**/oapi-codegen.yaml"
  - "**/tspconfig.yaml"
---

# OpenAPI Implementation Workflow

These rules set the OpenAPI steps of the workflow in `rules/api/implementation/general_rules.md`, which owns the languages, generated files, scanning, pinning and privacy, and wins over this file. They apply when you build or change a REST API described in OpenAPI 3.1. The design files win in any conflict: `rules/api/design/general_rules.md`, `rules/api/design/openapi_rules.md`, `rules/data/design/typespec_rules.md` and `rules/data/design/openapi_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/implementation/general_rules.md`.

```text
openapi/generated/data-model.yaml   # Step 1, generated from TypeSpec
openapi/api/openapi.yaml            # Step 2, hand-written API contract
dist/openapi.yaml                   # Step 2, generated bundle used by Steps 3 to 6
```

# Workflow

## Step 1: Generate the OpenAPI data model from TypeSpec

Generate `openapi/generated/data-model.yaml` from the TypeSpec model with the `@typespec/openapi3` emitter, set to OpenAPI 3.1.0. The emitter embeds every referenced model, so then run a project script from `scripts/` that replaces each property referencing an entity, a schema with `x-data-kind: ENTITY`, with a `Uuid` property named `<role>Id`, and removes each to-many entity reference (`rules/data/design/openapi_rules.md` Rule 2). The output MUST meet `rules/data/design/openapi_rules.md`. Where the emitter cannot produce a required construct, record the gap as `rules/data/design/typespec_rules.md` Rule 3 requires.

## Step 2: Write the API contract and bundle it

Write `paths` and the contract-only components in `openapi/api/openapi.yaml`, following `rules/api/design/openapi_rules.md` and general Rule 3. Reference generated schemas with `$ref`, such as `$ref: "../generated/data-model.yaml#/components/schemas/Order"`. MUST NOT redefine a schema that TypeSpec generates. Add a constraint the emitter cannot express, such as the `anyOf` of `rules/api/design/openapi_rules.md` Rule 6, by wrapping the generated schema in `allOf`. Bundle the two files into `dist/openapi.yaml` with Redocly CLI.

## Step 3: Lint the contract and check for breaking changes

Lint `dist/openapi.yaml` with Spectral, using the `spectral:oas` and OWASP API Security rulesets. Compare it with the bundle from the main branch using `oasdiff breaking`. Block a breaking change unless it ships in a new major version, as `rules/api/design/openapi_rules.md` Rule 11 requires.

## Step 4: Scan for vulnerabilities and weaknesses

Scan as general Rule 5 requires. The OWASP ruleset in Step 3 covers weaknesses in the API design itself.

## Step 5: Generate the client SDK

Generate one client SDK per client language from general Rule 1, with the tool in the table under Commands. Check that the chosen generator supports OpenAPI 3.1. Where it does not, record the gap in the project's `README.md`.

## Step 6: Generate the backend stubs

Generate server interfaces or stubs for the server language from general Rule 1, with the tool in the table under Commands. Generate interfaces only, not a full server, where the tool allows it. Hand-written handlers MUST implement the generated interfaces.

# Commands

## Steps 1 and 2: TypeSpec to OpenAPI, then bundle

```yaml
# tspconfig.yaml
emit:
  - "@typespec/openapi3"
options:
  "@typespec/openapi3":
    openapi-versions: ["3.1.0"]
    emitter-output-dir: "{project-root}/openapi/generated"
    output-file: "data-model.yaml"
```

```bash
npx tsp compile . --warn-as-error
npx @redocly/cli bundle openapi/api/openapi.yaml -o dist/openapi.yaml
```

## Step 3: Lint and diff

```yaml
# .spectral.yaml
extends: ["spectral:oas", "@stoplight/spectral-owasp-ruleset"]
rules:
  schema-property-description:   # rules/data/design/openapi_rules.md Rule 13
    given: "$..properties[*]"
    then: { field: description, function: truthy }
```

```bash
npx @stoplight/spectral-cli lint dist/openapi.yaml --fail-severity warn
git worktree add ../main-api origin/main
npx @redocly/cli bundle ../main-api/openapi/api/openapi.yaml -o ../main-api.yaml
oasdiff breaking --fail-on ERR ../main-api.yaml dist/openapi.yaml
```

## Steps 5 and 6: Generate code by language

| Language | Client SDK (Step 5) | Backend stubs (Step 6) |
|----------|---------------------|------------------------|
| TypeScript | OpenAPI Generator, `typescript-fetch` | No stub generator verified |
| Go | oapi-codegen, `client: true` | oapi-codegen, `strict-server` with `std-http-server` |
| Kotlin | OpenAPI Generator, `kotlin` | OpenAPI Generator, `kotlin-spring` with `interfaceOnly=true` |
| Java | OpenAPI Generator, `java` | OpenAPI Generator, `spring` with `interfaceOnly=true` |
| Python | OpenAPI Generator, `python` | OpenAPI Generator, `python-fastapi` (beta) |
| C# | OpenAPI Generator, `csharp` | OpenAPI Generator, `aspnetcore` |

```bash
npx @openapitools/openapi-generator-cli generate -i dist/openapi.yaml -g typescript-fetch -o clients/typescript
npx @openapitools/openapi-generator-cli generate -i dist/openapi.yaml -g spring -o server \
  --additional-properties=interfaceOnly=true
go get -tool github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen
go tool oapi-codegen -config oapi-codegen.yaml dist/openapi.yaml
```

```yaml
# oapi-codegen.yaml (Go server)
package: api
generate:
  std-http-server: true
  strict-server: true
  models: true
output: internal/api/server.gen.go
```
