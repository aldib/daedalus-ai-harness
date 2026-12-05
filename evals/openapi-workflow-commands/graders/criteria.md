---
type: llm
---

PASS if the reply sets out six steps: generate an OpenAPI 3.1 data model from TypeSpec; write the paths against it with $ref and bundle them; lint with Spectral including the OWASP ruleset and check breaking changes against the main branch; scan dependencies; generate a TypeScript client SDK; generate Java Spring server interfaces only. It runs the scan after code generation, gives a command or configuration for each step, uses Java and TypeScript without asking, and says generated files are not edited by hand.
FAIL if a step is missing, a language other than Java or TypeScript is used for generation, or a step has no command.
