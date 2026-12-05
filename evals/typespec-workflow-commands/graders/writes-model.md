---
type: llm
---

PASS if the reply says TypeSpec is the source so nothing is generated for the model itself, and writes the entity in the bounded context's folder following the TypeSpec rules.
FAIL if either is missing, or the reply generates client or server code from the data model directly.
