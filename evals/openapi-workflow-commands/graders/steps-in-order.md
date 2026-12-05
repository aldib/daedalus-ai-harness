---
type: llm
---

PASS if the reply sets out these steps in this order: generate an OpenAPI 3.1 data model from TypeSpec; write the paths against it with $ref and bundle them; lint with Spectral including the OWASP ruleset and check breaking changes against the main branch; scan dependencies; generate a TypeScript client SDK; generate Java Spring server interfaces only. The scan may come as Step 4 or after the code generation.
FAIL if a step is missing or out of order.
