---
paths:
  - "**/Dockerfile*"
  - "**/*.dockerfile"
  - "**/.dockerignore"
  - "**/docker-bake.hcl"
  - "**/{compose,docker-compose}*.{yaml,yml}"
applyTo: "**/Dockerfile*,**/*.dockerfile,**/.dockerignore,**/docker-bake.hcl,**/compose*.yaml,**/compose*.yml,**/docker-compose*.yaml,**/docker-compose*.yml"
---

# Docker Image Rules

These rules apply to every image built with Docker: its `Dockerfile`, `.dockerignore`, build commands and the Compose files that run it. They apply `rules/iac/design/container_rules.md` to Docker. That file and `rules/iac/design/general_rules.md`, which it applies, win in any conflict. Its rules are not repeated here. "Container Rule n" refers to `rules/iac/design/container_rules.md`, and its service image and tool image kinds apply here too. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`.

## Rule 1: Build with BuildKit and a pinned Dockerfile syntax

- Build every image with BuildKit, through `docker buildx build` or `docker build` on Docker Engine 23 or later.
- Start every `Dockerfile` with a syntax directive pinned to a major version, so that the features below are available on every machine.

```dockerfile
# syntax=docker/dockerfile:1
```

## Rule 2: Pass secrets through secret mounts

Container Rule 1 applies.

- Pass a build-time secret with `--secret` and read it in one `RUN` step with `--mount=type=secret`. Use `--mount=type=ssh` for SSH keys.
- MUST NOT pass a secret with `ARG` or `ENV`, or `COPY` a secret file, even if a later step deletes it.

```dockerfile
RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci --omit=dev
```

```sh
docker buildx build --secret id=npmrc,src=$HOME/.npmrc .
```

## Rule 3: Name base images by major and minor tag

Container Rules 5 and 6 apply. Write each `FROM` with a version tag and no digest: a major and minor tag in a service image, and the tag of the latest release in a tool image. MUST NOT use the `latest` tag. Name each stage with `AS`.

```dockerfile
ARG BASE_REGISTRY=docker.io
FROM ${BASE_REGISTRY}/library/alpine:3.25 AS full
```

- Prefix every Docker Hub base image with `${BASE_REGISTRY}/`, declared with `ARG` before the first `FROM` (Container Rule 21).
- Start the `full` stage of every image from the latest Alpine stable release (Container Rule 5).
- Start the `runtime` stage of a service image from `scratch`, with the root filesystem installed by `apk` (`rules/iac/implementation/container_workflow.md` Step 5).

## Rule 4: Use named multi-stage builds

Container Rule 7 applies to service images.

- Copy the built artefact with `COPY --from=<stage>`, using the stage name, not its index.
- Put tests in their own stage and run them with `--target test`, so that test files never reach the runtime stage.
- Name the stages `build` for compiling, `full` for the application on Alpine, `rootfs` for the reduced root filesystem and, in a service image, `runtime` for the reduced image.
- A tool image MAY be the `build` stage of a service image (Container Rule 19).

```dockerfile
ARG BASE_REGISTRY=docker.io
FROM ${BASE_REGISTRY}/library/golang:1.27 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -o /out/order-api ./cmd/order-api

FROM ${BASE_REGISTRY}/library/alpine:3.25 AS full
COPY --from=build /out/order-api /app/order-api
USER 10001:10001
ENTRYPOINT ["/app/order-api"]
```

## Rule 5: Set a numeric user and keep files read-only

Container Rule 2 applies.

- Set `USER` with a numeric user and group, such as `USER 10001:10001`, before `ENTRYPOINT` or `CMD`.
- Leave application files owned by root, so that the process cannot change its own code.
- Use `COPY --chown=10001:10001` only for paths the process must write.

## Rule 6: Use COPY, not ADD

Use `COPY` to add files. Use `ADD` only to extract a local archive, or to fetch a remote file with `--checksum`. `ADD` fetches URLs and unpacks archives silently, so it hides what enters the image.

## Rule 7: Install packages in one step and leave no cache

Container Rule 17 applies. Update, install and clean in the same `RUN` step, or use a cache mount, which never enters a layer.

- Install with `apk add --no-cache`, which leaves no package index in the layer.
- In a service image, pin each package to its major and minor version with the `~` operator, such as `curl~8.24` (Container Rule 6).

```dockerfile
RUN apk add --no-cache curl~8.24 ca-certificates
```

## Rule 8: Allowlist the build context

Container Rule 16 applies. Every build context MUST have a `.dockerignore`. SHOULD start it with `*` and list the paths the build needs, so that a new file never enters the context by accident.

```text
*
!go.mod
!go.sum
!cmd/
!internal/
```

## Rule 9: Use exec form for ENTRYPOINT and CMD

Container Rule 10 applies.

- Write `ENTRYPOINT` and `CMD` in exec form, as a JSON array. Shell form runs the process under `/bin/sh`, which does not pass on signals.
- In a service image, set the binary in `ENTRYPOINT` and its default arguments in `CMD`.
- If the process starts child processes, add `tini` as the entry point in the image. `docker run --init` is not enough, because other runtimes ignore it.
- Set `STOPSIGNAL` only when the process stops on a signal other than `SIGTERM`.

## Rule 10: Let tool images run any command

Container Rule 19 applies.

- Set `CMD` to a shell and leave `ENTRYPOINT` empty, or set it only to `tini --`, so that `docker run <image> <tool> <args>` runs any tool.
- Set `WORKDIR /workspace` and mount the work there with `-v "$PWD":/workspace`.
- A dev container definition, such as `devcontainer.json`, SHOULD reference the published tool image by its tag, not rebuild it.

```sh
docker run --rm -v "$PWD":/workspace ci-go:1.27.1 go test ./...
```

## Rule 11: Define a health check without extra tools

Container Rule 11 applies to service images. SHOULD add `HEALTHCHECK` for images run by Docker Engine or Compose. Run the service's own health subcommand in exec form, not `curl`, which a minimal image does not have (Container Rule 5). Kubernetes ignores `HEALTHCHECK`, so define its probes as well.

```dockerfile
HEALTHCHECK --interval=30s --timeout=3s CMD ["/app/order-api", "healthcheck"]
```

## Rule 12: Set OCI labels from build arguments

Container Rule 13 applies. Set the OCI annotations with `LABEL`, from `ARG` values that the pipeline passes in. Add `--annotation` to the build command for annotations that must sit on a multi-platform index.

```dockerfile
ARG VERSION REVISION CREATED
LABEL org.opencontainers.image.version=$VERSION \
      org.opencontainers.image.revision=$REVISION \
      org.opencontainers.image.created=$CREATED
```

## Rule 13: Use ENV, EXPOSE and WORKDIR for their purpose

- Use `ENV` only for defaults that hold in every environment (Container Rule 3).
- `EXPOSE` the service's port above 1024, such as `EXPOSE 8080`. It documents the port and publishes nothing.
- Set `WORKDIR` to an absolute path. MUST NOT use `RUN cd`.

## Rule 14: Build and release through the workflow

Build, scan, tag and sign every image through the steps of `rules/iac/implementation/container_workflow.md`, which owns the commands. Build with one `buildx` command that sets the platforms, provenance and SBOM (Container Rules 14 and 18). MUST NOT push a release tag from the build command, because the image has not been scanned yet.

## Rule 15: Make builds reproducible

Container Rule 16 applies. Set `SOURCE_DATE_EPOCH` to the commit time and add `rewrite-timestamp=true` to the output, so that two builds that resolve the same dependency versions give the same digest.

```sh
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct) docker buildx build \
  --output type=image,rewrite-timestamp=true .
```

## Rule 16: Lint, scan and sign in the pipeline

Container Rule 14 applies. Lint every `Dockerfile` with `hadolint` and `docker build --check`, scan it and its image, and sign the image by digest, as Steps 2, 3, 6 and 7 of `rules/iac/implementation/container_workflow.md` set out.

## Rule 17: Run containers with least privilege

Container Rules 2 and 9 apply. Run service images with a read-only root filesystem, no capabilities and no privilege escalation. Set the same options in Compose. MUST NOT use `--privileged` or mount the Docker socket into a container.

```yaml
services:
  order-api:
    image: registry.example.com/order-api@sha256:…
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: [no-new-privileges:true]
```
