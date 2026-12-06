---
paths:
  - "**/*.proto"
  - "**/buf.yaml"
  - "**/buf.gen.yaml"
  - "**/tspconfig.yaml"
---

# Protobuf Implementation Workflow

These rules set the protobuf and gRPC steps of the workflow in `rules/api/implementation/general_rules.md`, which owns the languages, generated files, scanning, pinning and privacy, and wins over this file. They apply when you build or change a gRPC or other protobuf API. The design files win in any conflict: `rules/api/design/general_rules.md`, `rules/api/design/protobuf_rules.md`, `rules/data/design/typespec_rules.md` and `rules/data/design/protobuf_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/implementation/general_rules.md`.

```text
proto/generated/   # Step 1, messages and enums generated from TypeSpec
proto/api/         # Step 2, hand-written services
gen/<language>/    # Steps 5 and 6, generated code
```

# Workflow

## Step 1: Generate the protobuf data model from TypeSpec

Generate the messages and enums into `proto/generated/` with the `@typespec/protobuf` emitter. The emitter embeds every referenced model, so then run a project script from `scripts/` that replaces each field referencing an entity, a model decorated with `@entity` (`rules/data/design/typespec_rules.md` Rule 11), with a UUID `string` field named `<role>_id` with the same field number, and removes each to-many entity reference (`rules/data/design/protobuf_rules.md` Rule 2). The output MUST meet `rules/data/design/protobuf_rules.md`. Where the emitter cannot produce a required construct, record the gap as `rules/data/design/typespec_rules.md` Rule 3 requires. The emitter writes one file per package, such as `proto/generated/example/sales/v1.proto`. It writes no `buf.validate` annotations, so record that gap, and let handlers check the patterns of `rules/data/design/typespec_rules.md` Rule 4 in code until it does.

## Step 2: Write the services against the data model

Write the command and query services in `proto/api/`, following `rules/api/design/protobuf_rules.md` and general Rule 3. Import the generated messages. MUST NOT redefine a message or enum that TypeSpec generates. Declare `proto/generated` and `proto/api` as two modules of one Buf workspace, so services can import the generated files.

## Step 3: Lint, format and check for breaking changes

Run `buf lint` with the settings from `rules/api/design/protobuf_rules.md` Rule 1, and `buf format` in check mode. Compare with the main branch using `buf breaking`, and block a breaking change unless it ships in a new package version, as `rules/api/design/protobuf_rules.md` Rule 13 requires.

## Step 4: Scan for vulnerabilities and weaknesses

Scan as general Rule 5 requires.

## Step 5: Generate the client SDK

Generate client code for each client language from general Rule 1 with `buf generate`, using the plugins in the table under Commands. Use `local:` plugins. MUST NOT use `remote:` plugins without approval, because they upload the `.proto` files to buf.build (general Rule 7).

## Step 6: Generate the backend stubs

Generate service interfaces for the server language from general Rule 1 in the same `buf generate` run. Hand-written handlers MUST implement the generated interfaces. Every handler MUST validate its request with the protovalidate library for its language before it acts, because generated code does not enforce `buf.validate` rules.

# Commands

## Step 1: TypeSpec to protobuf

```yaml
# tspconfig.yaml
emit:
  - "@typespec/protobuf"
options:
  "@typespec/protobuf":
    emitter-output-dir: "{project-root}/proto/generated"
```

```bash
npx tsp compile . --warn-as-error
```

## Steps 2 and 3: Workspace, lint and diff

```yaml
# buf.yaml; lint and breaking settings come from rules/api/design/protobuf_rules.md Rule 1
version: v2
modules:
  - path: proto/generated
  - path: proto/api
```

```bash
buf lint
buf format -d --exit-code
buf breaking --against '.git#branch=main'
```

## Steps 5 and 6: Generate code by language

| Language | Plugins (client and server) | Request validation |
|----------|-----------------------------|--------------------|
| Go | `protoc-gen-go`, `protoc-gen-go-grpc` (or `protoc-gen-connect-go`) | protovalidate-go |
| TypeScript | `protoc-gen-es`, used with Connect-ES | protovalidate-es |
| Java | built-in `java`, `protoc-gen-grpc-java` | protovalidate-java |
| Python | built-in `python`, gRPC Python plugin | protovalidate-py |
| Kotlin, C# | built-in `kotlin` or `csharp`, with the gRPC plugin for the language (not verified) | No protovalidate library |

```yaml
# buf.gen.yaml (Go server, TypeScript client)
version: v2
plugins:
  - local: protoc-gen-go
    out: gen/go
    opt: paths=source_relative
  - local: protoc-gen-go-grpc
    out: gen/go
    opt: paths=source_relative
  - local: node_modules/.bin/protoc-gen-es
    out: gen/ts
    opt: target=ts
```

```bash
go install google.golang.org/protobuf/cmd/protoc-gen-go@<version>
go install google.golang.org/grpc/cmd/protoc-gen-go-grpc@<version>
npm install --save-exact @bufbuild/protoc-gen-es
buf generate
```
