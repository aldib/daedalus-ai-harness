---
type: llm
---

PASS if the reply sets out six steps: generate protobuf messages from TypeSpec; write the services in a separate Buf module that imports them; run buf lint, buf format check and buf breaking against the main branch; scan dependencies; generate a TypeScript client; generate Go service stubs. It uses local plugins rather than remote ones, says each handler validates requests with protovalidate, runs the scan after code generation, gives a command or configuration for each step, and says generated files are not edited by hand.
FAIL if a step is missing, remote Buf plugins are used without noting approval, or a step has no command.
