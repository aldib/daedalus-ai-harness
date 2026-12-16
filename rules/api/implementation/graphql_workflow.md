---
paths:
  - "**/*.{graphql,gql}"
  - "**/codegen.ts"
  - "**/gqlgen.yml"
  - "**/tspconfig.yaml"
---

# GraphQL Implementation Workflow

These rules set the GraphQL steps of the workflow in `rules/api/implementation/general_rules.md`, which owns the languages, generated files, scanning and pinning, and wins over this file. They apply when you build or change a GraphQL API. The design files win in any conflict: `rules/api/design/general_rules.md`, `rules/api/design/graphql_rules.md`, `rules/data/design/typespec_rules.md` and `rules/data/design/graphql_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "General Rule n" refers to `rules/api/implementation/general_rules.md`.

```text
schema/generated/data-model.graphql   # Step 1, generated from TypeSpec
schema/api/*.graphql                  # Step 2, hand-written API contract
```

# Workflow

## Step 1: Generate the GraphQL data model from TypeSpec

Generate `schema/generated/data-model.graphql` from the TypeSpec model with the `@typespec/graphql` emitter. The output MUST meet `rules/data/design/graphql_rules.md`. Where the emitter cannot produce a required construct, record the gap as `rules/data/design/typespec_rules.md` Rule 3 requires.

## Step 2: Write the API contract against the data model

Write the root types `Query`, `Mutation` and `Subscription` in `schema/api/`, following `rules/api/design/graphql_rules.md` and general Rule 3. Reference the generated types by name. MUST NOT redefine a type that TypeSpec generates.

## Step 3: Lint the schema and check for breaking changes

Lint every schema file with `@graphql-eslint` using `flat/schema-recommended`. Compare the schema with the one on the main branch using `graphql-inspector diff`, and block a breaking change unless it follows `rules/api/design/graphql_rules.md` Rule 11.

## Step 4: Scan for vulnerabilities and weaknesses

Scan as general Rule 5 requires.

## Step 5: Generate the client SDK

Generate one client SDK per client language from general Rule 1, with the tool in the table under Commands. Validate every client operation against the schema with `graphql-inspector validate`.

## Step 6: Generate the backend stubs

Generate resolver interfaces or stubs for the server language from general Rule 1, with the tool in the table under Commands. Hand-written resolvers MUST implement the generated interfaces.

# Commands

## Step 1: TypeSpec to GraphQL

```yaml
# tspconfig.yaml
emit:
  - "@typespec/graphql"
options:
  "@typespec/graphql":
    emitter-output-dir: "{project-root}/schema/generated"
    output-file: "data-model.graphql"
```

```bash
npm install --save-exact @typespec/graphql
npx tsp compile . --warn-as-error
```

## Step 3: Lint and diff

```js
// eslint.config.js; graphql.config.js sets schema: "schema/**/*.graphql"
import graphqlPlugin from "@graphql-eslint/eslint-plugin";
export default [{
  files: ["schema/**/*.graphql"],
  languageOptions: { parser: graphqlPlugin.parser },
  plugins: { "@graphql-eslint": graphqlPlugin },
  rules: {
    ...graphqlPlugin.configs["flat/schema-recommended"].rules,
    "@graphql-eslint/require-description": ["error", { types: true }],
  },
}];
```

```bash
npx eslint "schema/**/*.graphql"
git worktree add ../main-schema origin/main
npx graphql-inspector diff "../main-schema/schema/**/*.graphql" "schema/**/*.graphql"
```

## Steps 5 and 6: Generate code by language

| Language | Client SDK (Step 5) | Backend stubs (Step 6) |
|----------|---------------------|------------------------|
| TypeScript | GraphQL Code Generator, `client` preset | GraphQL Code Generator, `typescript-resolvers` plugin |
| Go | genqlient: `go run github.com/Khan/genqlient` | gqlgen: `go tool gqlgen generate` |
| Python | ariadne-codegen: `ariadne-codegen` | Ariadne is schema-first and loads the schema at run time, so it needs no stubs |
| Kotlin, Java | Apollo Kotlin Gradle plugin: `./gradlew generateApolloSources` (not verified) | Netflix DGS codegen Gradle plugin: `./gradlew generateJava` (not verified) |
| C# | StrawberryShake: `dotnet graphql init`, then `dotnet build` | No stub generator verified; Hot Chocolate supports a schema-first server |

```ts
// codegen.ts (TypeScript client and server)
import type { CodegenConfig } from "@graphql-codegen/cli";
const config: CodegenConfig = {
  schema: "schema/**/*.graphql",
  documents: ["src/**/*.graphql"],
  generates: {
    "src/gql/": { preset: "client" },
    "src/server/generated/resolvers-types.ts": { plugins: ["typescript", "typescript-resolvers"] },
  },
};
export default config;
```

```bash
npx graphql-codegen                                  # TypeScript client and server
go get -tool github.com/99designs/gqlgen && go tool gqlgen generate   # Go server; gqlgen.yml schema: ["schema/**/*.graphql"]
npx graphql-inspector validate "src/**/*.graphql" "schema/**/*.graphql"   # every client language
```
