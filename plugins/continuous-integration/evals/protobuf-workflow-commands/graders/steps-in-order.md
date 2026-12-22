---
type: llm
---

PASS if the reply sets out these steps in this order: write the protobuf messages with buf.validate rules; write the services in a separate Buf module that imports them; run buf lint, buf format check and buf breaking against the main branch; scan dependencies; generate a TypeScript client; generate Go service stubs. The scan may come as Step 4 or after the code generation.
FAIL if a step is missing or out of order.
