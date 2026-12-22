---
type: llm
---

PASS if the diagram declares both actors explicitly, marks the payment provider as a system, puts the use cases in one system boundary, and writes every relationship outside the boundary. An include is allowed only for behaviour that at least two use cases share, so a diagram with no include passes.
FAIL if an actor is not declared, a relationship sits inside the boundary, or an include or extend shows the order of steps.
