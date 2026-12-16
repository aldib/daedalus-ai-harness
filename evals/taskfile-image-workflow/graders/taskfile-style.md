---
type: llm
---

PASS if the Taskfile has `version: '3'`, sets `errexit` and `pipefail`, gives every public task a `desc`, names tasks in kebab-case, has no secret in it, names every included Taskfile with the suffix `.Taskfile.yml`, and the task that tags the release, in the root or an included Taskfile, declares its version input under `requires`.
FAIL if any of those is missing.
