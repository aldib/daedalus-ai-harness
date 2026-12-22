---
paths:
  - "**/*.{graphql,gql}"
  - "**/*openapi*.{yaml,yml,json}"
  - "**/*.proto"
  - "**/buf.yaml"
  - "**/buf.gen.yaml"
  - "**/codegen.ts"
  - "**/gqlgen.yml"
  - "**/.spectral.yaml"
  - "**/oapi-codegen.yaml"
---

# API Implementation General Rules

These rules apply to every API implementation workflow: `rules/api/implementation/graphql_workflow.md`, `rules/api/implementation/openapi_workflow.md` and `rules/api/implementation/protobuf_workflow.md`. Each workflow takes an API contract, written in the API style's own schema language, through checks and code generation to a client SDK and backend stubs, in the same six steps. This file owns the rules they share and wins over them. The design files in `rules/api/design/` and `rules/data/design/` win over this file. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`.

## Rule 1: Take the target languages from the project

The project that uses this plugin MUST state its server and client languages in its `CLAUDE.md`, as below. If the section is missing, ask for the languages before you generate code. MUST NOT guess them.

```markdown
## API implementation
- Server language: Go
- Client languages: TypeScript, Kotlin
```

## Rule 2: Follow the six steps in order

Every workflow MUST run these steps, using the tools its file names:

1. Write the data model in the API style's own schema language.
2. Write the API contract against that data model.
3. Lint the contract and check it for breaking changes.
4. Scan for vulnerabilities and weaknesses (Rule 5).
5. Generate a client SDK for each client language.
6. Generate backend stubs for the server language.

CI MUST run Step 4 after Steps 5 and 6, so the dependencies of generated code are scanned too.

## Rule 3: Design each API in its own constructs

Each API serves one bounded context (`rules/data/design/general_rules.md` Rule 8). Write its data model and contract directly in the style's schema language, so that the contract can use the style's own features, such as OpenAPI `discriminator`, GraphQL interfaces and unions, or protobuf `oneof` and `buf.validate`.

- Keep the data model, with entities, value objects, commands, events and `CommandAccepted`, apart from the operations, in the files each workflow names.
- MUST NOT generate a contract or a data model from a common modelling language, such as TypeSpec, or from another style's contract, because the common subset loses each style's features.
- Where one bounded context is exposed in two styles, write each contract on its own and check both against the same data design rules.

## Rule 4: Never edit generated files

Keep generated files apart from hand-written ones, in the folders each workflow names. Generated files are the bundled contract, the client SDKs and the backend stubs. MUST NOT edit a generated file. Change its source and generate it again. CI MUST run every step and fail on any error.

## Rule 5: Scan dependencies and code

CI MUST scan the whole repository with OSV-Scanner and fail on a known vulnerability that has a fix. CI SHOULD also scan hand-written code with Semgrep to find weaknesses. `trivy fs .` MAY replace OSV-Scanner where the project already uses Trivy.

```bash
osv-scanner scan source -r .
semgrep scan --config p/default --metrics=off
```

## Rule 6: Pin every tool

Pin every generator, linter and plugin to an exact version, such as `npm install --save-exact` or `buf.build/protocolbuffers/go:v1.36.12`. Generated output changes between versions, so upgrade on purpose and review the generated difference.

## Rule 7: Keep the contract on your own machines

MUST NOT use a tool that uploads the schema to an external service, such as Buf remote plugins or an online generator, unless the project's owner has approved it. API contracts can be confidential. Use the local equivalent instead.
