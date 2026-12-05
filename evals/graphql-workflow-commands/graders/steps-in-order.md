---
type: llm
---

PASS if the reply sets out these steps in this order: generate the GraphQL data model from TypeSpec; write the Query, Mutation and Subscription contract against it; lint and check breaking changes against the main branch; scan dependencies; generate a TypeScript client SDK; generate Go backend stubs. The scan may come as Step 4 or after the code generation.
FAIL if a step is missing or out of order.
