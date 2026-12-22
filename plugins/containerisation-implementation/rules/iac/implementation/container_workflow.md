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
applyTo: "**/Containerfile*,**/Dockerfile*,**/*.containerfile,**/*.dockerfile,**/.hadolint.yaml,**/.hadolint.yml,**/.gitleaks.toml,**/trivy.yaml,**/trivy.yml,**/.trivyignore*"
---

# Container Image Build Workflow

These rules set the seven steps that turn an image manifest into a released image. The manifest is the file that defines the image, such as a `Dockerfile` or `Containerfile`. The steps apply to service images and tool images alike, except Step 5, which applies to service images only. They run in CI on every change to the manifest or its build context, and on the monthly rebuild of Container Rule 15. The design files win in any conflict: `rules/iac/design/general_rules.md`, then `rules/iac/design/container_rules.md`, then `rules/iac/design/docker_rules.md`. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "Container Rule n" refers to `rules/iac/design/container_rules.md`, and "Docker Rule n" to `rules/iac/design/docker_rules.md`.

Projects SHOULD use Docker to write and build images, with a `Dockerfile` that meets `rules/iac/design/docker_rules.md` and `docker buildx` for Steps 2 and 4. Using another build tool, such as Podman, Buildah or kaniko, needs a reason recorded in the project's `README.md`, approved as `rules/general_rules.md` Rule 1 requires. The steps themselves do not depend on the tool. Each step SHOULD run as the Task task named in the Tasks section, as `continuous-integration:rules/automation/design/taskfile_rules.md` Rule 15 sets out. The Commands section shows the Docker toolchain.

```text
order-api/Dockerfile        # Step 1, the manifest
order-api/.dockerignore     # Step 1, the build context allowlist
.hadolint.yaml              # Step 2, linter configuration
.gitleaks.toml              # Step 3, secret scanner configuration
dist/order-api.build.json   # Step 4 or 5, build metadata with the image digest
```

# Workflow

## Step 1: Create the manifest

Write the manifest and the context ignore file following `rules/iac/design/container_rules.md` and the technology design file, such as `rules/iac/design/docker_rules.md`. State the image kind in its description annotation (Container Rule 13). In a service image, pin every base image, package and tool to its major and minor version (Container Rule 6).

## Step 2: Lint the manifest

Lint the manifest with a manifest linter and the build tool's own checks. The step MUST fail on any error or warning. Suppress a finding only with an inline comment that gives the reason, approved as `rules/general_rules.md` Rule 1 requires for a SHOULD. A tool image MAY turn off the package pinning check, `hadolint` DL3018, citing IaC Rule 3.

## Step 3: Scan the manifest and build context

Before you build, scan the manifest and every file in the build context.

- Scan for embedded secrets, such as keys, tokens and passwords (Container Rule 1). The step MUST fail on any finding.
- Scan the manifest for misconfigurations, such as a missing non-root user (Container Rule 2) or an unpinned base image (Container Rule 6). The step MUST fail on a critical or high finding.
- Scan the whole Git history for secrets on the first run in a repository, because a secret removed from the current files can still be in a commit.

A leaked secret MUST be revoked and replaced, not only deleted from the file.

## Step 4: Build the image

Build the image once, for every target platform (Container Rule 18), with provenance and an SBOM attached (Container Rule 14).

- Pass the OCI annotation values as build arguments (Docker Rule 12). Pass `BASE_REGISTRY` only when the build pulls base images through a mirror (Container Rule 21). Derive `created` from the commit time, so that the build stays reproducible (Container Rule 16).
- Build the `full` stage: the application on the latest Alpine stable release (Container Rule 5). For a tool image, this is the final image. For a service image, Step 5 reduces it.
- Push the final image to a staging repository by digest only, with no release tag, and record the digest in the build metadata file. A service image is pushed at the end of Step 5.
- Steps 6 and 7 MUST use this digest. MUST NOT rebuild the image after it is pushed (Container Rule 3).
- A developer MAY load the image into the local image store instead of pushing it, to run it locally. MUST NOT release a locally built image.

## Step 5: Reduce the service image to the packages it needs

Service images only. Tool images skip this step.

- Install only the packages the service needs with `apk add --root /rootfs --initdb`, from the same Alpine release as the `full` stage, into an empty root filesystem for each target platform.
- MUST NOT install `busybox`, `apk-tools` or `alpine-base`, because they bring the shell and the package manager. Install `alpine-release`, so that the vulnerability scanner of Step 6 detects the distribution.
- Build the `runtime` stage from `scratch`, with that root filesystem and the application files copied from the `full` stage.
- Give the reason for each package in a comment next to the `apk add` command.
- Push the reduced image to staging by digest, as Step 4 sets out.
- Check the pushed image: it MUST start and pass its health check, and MUST NOT contain a shell or a package manager.

## Step 6: Scan the image for vulnerabilities

Scan the staged image by digest, for every platform it contains.

- Scan the operating system packages and the application dependencies for known vulnerabilities. The step MUST fail on a critical vulnerability that has a fix (Container Rule 14).
- Scan the image layers for secrets, which catches a secret added by a build step that Step 3 could not see. The step MUST fail on any finding.
- SHOULD report high vulnerabilities without failing, and track them as issues.
- Accept a finding only in the scanner's ignore file, with the vulnerability ID, the reason and an expiry date no later than 90 days ahead.

## Step 7: Tag, sign and release the image

Only an image that passed Step 6 gets a release tag.

- Copy the staged image to the release repository and tag it with its version and source revision (Container Rule 4).
- The step MUST fail if the version tag already exists. SHOULD also set the release repository to refuse tag overwrites.
- Check that each release tag resolves to the digest scanned in Step 6.
- Sign the image by digest (Container Rule 14). Deployments reference that digest.

# Commands

| Step | Default tool (SHOULD) | Alternatives (need a recorded reason) |
|------|--------------|--------------|
| 1 | Docker `Dockerfile` (`rules/iac/design/docker_rules.md`) | `Containerfile` for Podman or Buildah |
| 2 | `hadolint`, `docker build --check` | None verified |
| 3 | `gitleaks`, `trivy config` | `trufflehog`, `checkov` |
| 4 | `docker buildx build` | `buildah`, `kaniko` |
| 5 | `apk add --root --initdb` | None: `apk` is required |
| 6 | `trivy image` | `grype`, `docker scout cves` |
| 7 | `crane`, `cosign` | `skopeo`, `regctl`, Notation |

## Steps 2 and 3: Lint and scan the manifest

```bash
hadolint --failure-threshold warning order-api/Dockerfile
docker build --check order-api
gitleaks dir order-api --redact
trivy config --severity CRITICAL,HIGH --exit-code 1 order-api
gitleaks git --redact .   # first run in a repository only
```

## Step 4: Build the full image

```bash
export SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
STAGE=registry.example.com/staging/order-api
BUILD=(order-api --platform linux/amd64,linux/arm64 --provenance=mode=max --sbom=true
  --build-arg VERSION=1.4.2 --build-arg REVISION=$(git rev-parse HEAD)
  --build-arg CREATED=$(date -u -d @$SOURCE_DATE_EPOCH +%Y-%m-%dT%H:%M:%S+00:00))
PUSH=(--output type=image,name=$STAGE,push-by-digest=true,push=true,rewrite-timestamp=true
  --metadata-file dist/order-api.build.json)
docker buildx build "${BUILD[@]}" --target full                # service image: build only
docker buildx build "${BUILD[@]}" --target full "${PUSH[@]}"   # tool image: build and stage
DIGEST=$(jq -r '."containerimage.digest"' dist/order-api.build.json)   # tool image
```

## Step 5: Reduce with apk, stage and check

```dockerfile
FROM ${BASE_REGISTRY}/library/alpine:3.25 AS rootfs
# /etc/passwd, group and hosts; release file for the scanner; TLS roots.
# ca-certificates-bundle has no semantic version (Container Rule 6).
# hadolint ignore=DL3018
RUN <<EOF
set -eu
apk add --no-cache --root /rootfs --initdb \
  --keys-dir /etc/apk/keys --repositories-file /etc/apk/repositories \
  alpine-baselayout-data~3.8 alpine-release~3.25 ca-certificates-bundle
mkdir -m 1777 /rootfs/tmp
EOF

FROM scratch AS runtime
COPY --from=rootfs /rootfs /
COPY --from=full /app /app
USER 10001:10001
ENTRYPOINT ["/app/order-api"]
```

```bash
docker buildx build "${BUILD[@]}" --target runtime "${PUSH[@]}"
DIGEST=$(jq -r '."containerimage.digest"' dist/order-api.build.json)
docker run -d --name smoke "$STAGE@$DIGEST" && sleep 5
docker exec smoke /app/order-api healthcheck
! docker exec smoke /bin/sh -c true
docker rm -f smoke
```

## Step 6: Scan the staged image

```bash
for p in linux/amd64 linux/arm64; do
  trivy image --platform $p --scanners vuln,secret --severity CRITICAL \
    --ignore-unfixed --exit-code 1 "$STAGE@$DIGEST"
done
```

## Step 7: Release, check and sign

```bash
RELEASE=registry.example.com/order-api
! crane digest "$RELEASE:1.4.2" 2>/dev/null || { echo "1.4.2 exists"; exit 1; }
crane copy "$STAGE@$DIGEST" "$RELEASE:1.4.2"
crane tag "$RELEASE:1.4.2" "git-$(git rev-parse --short HEAD)"
test "$(crane digest "$RELEASE:1.4.2")" = "$DIGEST"
cosign sign --yes "$RELEASE@$DIGEST"
```

# Tasks

Expose each step as its own Task task, with one task that runs Steps 2 to 7 in order.

| Workflow step | Task |
|---------------|------|
| Step 2 | `image:lint` |
| Step 3 | `image:scan-manifest` |
| Step 4 | `image:build` |
| Step 5, service images only | `image:reduce` |
| Step 6 | `image:scan` |
| Step 7 | `image:release` |
| Steps 2 to 7 | `image:ci` |
