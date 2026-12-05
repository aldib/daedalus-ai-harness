---
type: llm
---

PASS if the reply sets out six steps in this order: generate the GraphQL data model from TypeSpec; write the Query, Mutation and Subscription contract against it without redefining generated types; lint the schema and check for breaking changes against the main branch; scan dependencies for vulnerabilities; generate a TypeScript client SDK; generate Go backend stubs. It gives a command or configuration for each step, uses Go and TypeScript without asking, and says generated files are not edited by hand.
FAIL if a step is missing or out of order, a language other than Go or TypeScript is used for generation, or a step has no command.
