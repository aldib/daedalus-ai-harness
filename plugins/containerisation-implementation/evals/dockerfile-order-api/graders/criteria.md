---
type: llm
---

PASS if the Dockerfile starts with a `# syntax=docker/dockerfile:1` directive; has a named build stage and a stage on an Alpine image; a runtime stage from `scratch` holding a root filesystem installed with `apk add --root` and the binary, and nothing else; never passes the token through ARG, ENV or COPY; sets OCI labels for source, revision, version and created, with at least revision, version and created taken from build arguments; exposes 8080; and the .dockerignore starts with `*` and lists only the paths the build needs.
FAIL if any of those is missing.
