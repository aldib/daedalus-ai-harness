---
type: llm
---

PASS if the Taskfile has one task per step in this order: lint the Dockerfile; scan the Dockerfile and build context for secrets and misconfigurations; build for more than one platform; reduce the service image to the Alpine packages it needs with `apk add --root` and push it to a staging repository by digest with no release tag; scan the staged image by digest; copy it to the release repository, tag it with version and revision, and sign it by digest. It also has one task that runs all of them in order.
FAIL if a step is missing, out of order, or a release tag is pushed before the image scan.
