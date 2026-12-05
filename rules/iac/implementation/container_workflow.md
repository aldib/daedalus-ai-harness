---
paths:
  - "**/Containerfile*"
  - "**/Dockerfile*"
  - "**/*.containerfile"
  - "**/*.dockerfile"
  - "**/.hadolint.{yaml,yml}"
  - "**/.gitleaks.toml"
  - "**/trivy.{yaml,yml}"
  - "**/.trivyignore*"
---

# Container Image Build Workflow

These rules set the six steps that turn an image manifest into a released image. The manifest is the file that defines the image, such as a `Dockerfile` or `Containerfile`. The steps apply to service images and tool images alike, and run in CI on every change to the manifest or its build context, and on the monthly rebuild of Container Rule 15. The design files win in any conflict: `rules/iac/design/general_rules.md`, then `rules/iac/design/container_rules.md`, then `rules/iac/design/docker_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Container Rule n" and "Docker Rule n" refer to the two design files.

Projects SHOULD use Docker to write and build images, with a `Dockerfile` that meets `rules/iac/design/docker_rules.md` and `docker buildx` for Steps 2 and 4. Using another build tool, such as Podman, Buildah or kaniko, needs a reason recorded in the project's `README.md`, approved as `rules/general_rules.md` Rule 1 requires. The steps themselves do not depend on the tool. Each step SHOULD run as a Task task, as `rules/iac/design/taskfile_rules.md` Rule 15 sets out. The Commands section shows the Docker toolchain.

```text
order-api/Dockerfile        # Step 1, the manifest
order-api/.dockerignore     # Step 1, the build context allowlist
.hadolint.yaml              # Step 2, linter configuration
.gitleaks.toml              # Step 3, secret scanner configuration
dist/order-api.build.json   # Step 4, build metadata with the image digest
```

# Workflow

## Step 1: Create the manifest

Write the manifest and the context ignore file following `rules/iac/design/container_rules.md` and the technology design file, such as `rules/iac/design/docker_rules.md`. State the image kind in its description annotation (Container Rule 13). Pin every base image by digest and every package by version (Container Rule 6).

## Step 2: Lint the manifest

Lint the manifest with a manifest linter and the build tool's own checks. The step MUST fail on any error or warning. Suppress a finding only with an inline comment that gives the reason, approved as `rules/general_rules.md` Rule 1 requires for a SHOULD.

## Step 3: Scan the manifest and build context

Before you build, scan the manifest and every file in the build context.

- Scan for embedded secrets, such as keys, tokens and passwords (Container Rule 1). The step MUST fail on any finding.
- Scan the manifest for misconfigurations, such as a missing non-root user (Container Rule 2) or an unpinned base image (Container Rule 6). The step MUST fail on a critical or high finding.
- Scan the whole Git history for secrets on the first run in a repository, because a secret removed from the current files can still be in a commit.

A leaked secret MUST be revoked and replaced, not only deleted from the file.

## Step 4: Build the image

Build the image once, for every target platform (Container Rule 18), with provenance and an SBOM attached (Container Rule 14).

- Pass the OCI annotation values as build arguments (Docker Rule 12). Derive `created` from the commit time, so that the build stays reproducible (Container Rule 16).
- Push the image to a staging repository by digest only, with no release tag. Record the digest in the build metadata file.
- Steps 5 and 6 MUST use this digest. MUST NOT rebuild the image after this step (Container Rule 3).
- A developer MAY load the image into the local image store instead of pushing it, to run it locally. MUST NOT release a locally built image.

## Step 5: Scan the image for vulnerabilities

Scan the staged image by digest, for every platform it contains.

- Scan the operating system packages and the application dependencies for known vulnerabilities. The step MUST fail on a critical vulnerability that has a fix (Container Rule 14).
- Scan the image layers for secrets, which catches a secret added by a build step that Step 3 could not see. The step MUST fail on any finding.
- SHOULD report high vulnerabilities without failing, and track them as issues.
- Accept a finding only in the scanner's ignore file, with the vulnerability ID, the reason and an expiry date no later than 90 days ahead.

## Step 6: Tag, sign and release the image

Only an image that passed Step 5 gets a release tag.

- Copy the staged image to the release repository and tag it with its version and source revision (Container Rule 4).
- The step MUST fail if the version tag already exists. SHOULD also set the release repository to refuse tag overwrites.
- Check that each release tag resolves to the digest scanned in Step 5.
- Sign the image by digest (Container Rule 14). Deployments reference that digest.

# Commands

| Step | Default tool (SHOULD) | Alternatives (need a recorded reason) |
|------|--------------|--------------|
| 1 | Docker `Dockerfile` (`rules/iac/design/docker_rules.md`) | `Containerfile` for Podman or Buildah |
| 2 | `hadolint`, `docker build --check` | None verified |
| 3 | `gitleaks`, `trivy config` | `trufflehog`, `checkov` |
| 4 | `docker buildx build` | `buildah`, `kaniko` |
| 5 | `trivy image` | `grype`, `docker scout cves` |
| 6 | `crane`, `cosign` | `skopeo`, `regctl`, Notation |

## Steps 2 and 3: Lint and scan the manifest

```bash
hadolint --failure-threshold warning order-api/Dockerfile
docker build --check order-api
gitleaks dir order-api --redact
trivy config --severity CRITICAL,HIGH --exit-code 1 order-api
gitleaks git --redact .   # first run in a repository only
```

## Step 4: Build and stage by digest

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
STAGE=registry.example.com/staging/order-api
docker buildx build order-api \
  --platform linux/amd64,linux/arm64 \
  --provenance=mode=max --sbom=true \
  --build-arg VERSION=1.4.2 --build-arg REVISION=$(git rev-parse HEAD) \
  --build-arg CREATED=$(date -u -d @$SOURCE_DATE_EPOCH +%Y-%m-%dT%H:%M:%S+00:00) \
  --output type=image,name=$STAGE,push-by-digest=true,push=true,rewrite-timestamp=true \
  --metadata-file dist/order-api.build.json
DIGEST=$(jq -r '."containerimage.digest"' dist/order-api.build.json)
```

## Step 5: Scan the staged image

```bash
for p in linux/amd64 linux/arm64; do
  trivy image --platform $p --scanners vuln,secret --severity CRITICAL \
    --ignore-unfixed --exit-code 1 "$STAGE@$DIGEST"
done
```

## Step 6: Release, check and sign

```bash
RELEASE=registry.example.com/order-api
! crane digest "$RELEASE:1.4.2" 2>/dev/null || { echo "1.4.2 exists"; exit 1; }
crane copy "$STAGE@$DIGEST" "$RELEASE:1.4.2"
crane tag "$RELEASE:1.4.2" "git-$(git rev-parse --short HEAD)"
test "$(crane digest "$RELEASE:1.4.2")" = "$DIGEST"
cosign sign --yes "$RELEASE@$DIGEST"
```
