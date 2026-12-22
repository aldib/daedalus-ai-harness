---
type: llm
---

PASS if the Taskfile has one public task each to lint, test, build and scan the service, and one task that runs them in order; every command is POSIX sh that Task's built-in shell runs, with no call to bash, sh, pwsh or a script file; each external tool, such as go or golangci-lint, is checked by a precondition; the build task declares `sources` and `generates`; and the task that tags the release has a `prompt` or states why it needs none.
FAIL if any of those is missing.
