---
paths:
  - "**/Containerfile*"
  - "**/Dockerfile*"
  - "**/*.containerfile"
  - "**/*.dockerfile"
  - "**/.containerignore"
  - "**/.dockerignore"
applyTo: "**/Containerfile*,**/Dockerfile*,**/*.containerfile,**/*.dockerfile,**/.containerignore,**/.dockerignore"
---

# Container Image Design Rules

These rules apply to every container image that a project builds, whatever the build tool, runtime or registry. Use them when you write, review or generate an image definition, such as a `Containerfile`, or the build pipeline that produces the image. They target images that follow the Open Container Initiative (OCI) image format. Examples use `Containerfile` syntax only to make the rule concrete. They apply `rules/iac/design/general_rules.md` to images, and that file wins in any conflict. `rules/iac/design/docker_rules.md` applies these rules to Docker, and this file wins over it. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "IaC Rule n" refers to `rules/iac/design/general_rules.md`.

"Image" means the built, immutable artefact. "Container" means a running instance of an image. This is not the C4 container in `solution-design:rules/architecture/design/general_rules.md`.

Every image is one of two kinds, and its definition MUST say which in the `org.opencontainers.image.description` annotation:

| Kind | Purpose | Examples |
|------|---------|----------|
| Service image | Runs one long-lived service | `order-api`, `order-worker` |
| Tool image | Runs commands on demand | Development environment, CI build image, command-line toolbox |

Rules marked "Service images only" do not apply to tool images. Rule 19 sets the rules for tool images. Every other rule applies to both kinds.

## Rule 1: Never put secrets in an image

IaC Rule 2 applies. An image MUST NOT contain a secret, such as a password, token, private key or credential file, in any layer. A file deleted in a later layer still exists in the earlier one.

- Pass build-time secrets through the build tool's secret mount, which is not stored in a layer.
- MUST NOT pass a secret as a build argument, because build arguments are recorded in the image history.

## Rule 2: Run as a non-root user

IaC Rule 7 applies. The image MUST set a non-root user with a numeric user ID, such as `10001`. A numeric ID lets the runtime check that the user is not root without reading the image's user database.

```dockerfile
USER 10001:10001
```

MUST NOT need extra privileges or capabilities to run. Listen on a port above 1024 so that no privilege is needed.

## Rule 3: Build once, run everywhere

IaC Rules 5 and 6 apply. The same image MUST run unchanged in every environment, from test to production, and read environment-specific configuration at runtime, from environment variables or mounted files. MUST NOT bake an environment name, URL or credential into the image.

## Rule 4: Tag immutably and deploy by digest

- Tag every image with its version and the source revision it was built from, such as `order-api:1.4.2` and `order-api:git-3f9c2ab`.
- MUST NOT overwrite a version tag once pushed.
- Deployments MUST reference the image by digest, such as `order-api@sha256:…`, or by an immutable tag.
- MUST NOT deploy the `latest` tag, because it does not say which build runs.

## Rule 5: Start from the latest Alpine Linux stable release

Every image MUST start from the latest Alpine Linux stable release, named by its version tag, such as `alpine:3.25` (Rule 6). One distribution everywhere gives one patch stream and one source of vulnerability data.

- SHOULD move every image to a new Alpine stable release within 6 months of its release.
- A service image MUST be reduced to the Alpine packages the service needs, installed with `apk` into an empty root filesystem (`rules/iac/implementation/container_workflow.md` Step 5). Its runtime image then has no shell, package manager or debugging tools, because every extra package adds attack surface and vulnerabilities to patch.
- Build every binary statically or against musl, because Alpine has no glibc and a glibc binary does not start on it.
- A tool image keeps the full Alpine image (Rule 19).
- A build stage MAY start from another image, such as a language toolchain image, because only the built artefact leaves it (Rule 7).
- Debug a running service container with the runtime's ephemeral debug container feature, not with tools baked into the image.

## Rule 6: Pin service image dependencies by major and minor version

IaC Rule 3 sets the pinning policy. In an image it also means:

- In a service image, pin every stage, such as `golang:1.27`, not only the final one.
- A package without semantic versions, such as `ca-certificates`, MAY follow its latest release.
- A release file (Rule 20) MUST name the full release tag, such as `v2.3.1`, because a download URL takes no version range. Use the latest patch release of the requested major and minor version.
- Install application dependencies from the application's lock file.

```dockerfile
FROM ${BASE_REGISTRY}/library/golang:1.27 AS build
```

## Rule 7: Separate the build stage from the runtime stage

Service images only. The image definition MUST use separate stages for building and running. Copy only the built artefact into the runtime stage. Compilers, build tools, source code and test files MUST NOT reach the runtime image.

```dockerfile
FROM build-base:1.4 AS build
COPY . /src
RUN make -C /src release

FROM runtime-base:2.1
COPY --from=build /src/out/order-api /app/order-api
```

## Rule 8: Run one service per image

Service images only. Each service image MUST run one service with one main process. Split a web server and a background worker into two images, or into one image with two entry points chosen at start-up. Scale, restart and update each service on its own.

## Rule 9: Make the image stateless

Service images only. Rule 19 covers state in tool images.

- Keep the container's filesystem disposable. A restarted container MUST NOT depend on files written by the previous one.
- Store persistent data in an external data store or a mounted volume.
- SHOULD run with a read-only root filesystem. Declare every writable path, such as `/tmp`, as a volume or temporary mount.

## Rule 10: Handle signals and shut down cleanly

- Start the main process directly, in exec form, so that it receives the termination signal.
- If the process cannot reap child processes, run it under a minimal init process.
- In a service image, the service MUST stop accepting work on the termination signal and finish in-flight work within the runtime's grace period, such as 30 seconds.

```dockerfile
ENTRYPOINT ["/app/order-api"]
```

## Rule 11: Expose health for the orchestrator

Service images only. The service SHOULD expose a liveness check and a readiness check, such as `GET /health/live` and `GET /health/ready`. The orchestrator calls them. Readiness MUST fail until the service can handle requests.

## Rule 12: Write logs to standard output

Service images only. Write logs to standard output and standard error, one structured record per line, such as JSON. MUST NOT write logs to files inside the container. The platform collects and stores them.

## Rule 13: Label every image with OCI annotations

Every image MUST carry these OCI annotations:

| Annotation | Value |
|------------|-------|
| `org.opencontainers.image.source` | Source repository URL |
| `org.opencontainers.image.revision` | Source revision, such as the full commit hash |
| `org.opencontainers.image.version` | Release version |
| `org.opencontainers.image.created` | Build time, in UTC (`solution-design:rules/api/design/general_rules.md` owns dates) |

SHOULD also set `org.opencontainers.image.title` and `org.opencontainers.image.licenses`.

## Rule 14: Scan, describe and sign every image

- The pipeline MUST scan every image for known vulnerabilities and block a release with a critical vulnerability that has a fix.
- SHOULD publish a Software Bill of Materials (SBOM) and build provenance with each image.
- SHOULD sign each image, and the platform SHOULD refuse unsigned images.

## Rule 15: Rebuild regularly

Rebuild and redeploy every image in use at least once a month, and within 7 days of a critical fix in its base image (IaC Rule 3). An image that is never rebuilt never receives security patches.

## Rule 16: Keep builds reproducible and the context small

- Add an ignore file that excludes everything the build does not need, such as `.git`, local secrets, test output and dependency caches.
- Copy only the files each step needs. MUST NOT copy the whole context into the runtime stage.
- SHOULD produce the same image from the same source and the same resolved dependency versions, so that a rebuild can be checked against the original.

## Rule 17: Order layers for caching

Put instructions that change least often first. Install dependencies before you copy the application code, so that a code change does not reinstall them.

```dockerfile
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY src/ ./src/
```

Clean package manager caches in the same step that creates them, or the cache stays in the layer.

## Rule 18: Build for every target platform

SHOULD publish a multi-platform image index when the image runs on more than one CPU architecture, such as `linux/amd64` and `linux/arm64`. MAY build for one platform when only one is used.

## Rule 19: Design tool images for one job

A tool image MAY contain a shell, a package manager, compilers and other tools that a user or pipeline invokes as needed.

- Group the tools for one job, such as the CI build for one language. SHOULD NOT build one image with every tool, because each tool adds vulnerabilities and pull time.
- Install every tool at build time. Tools MAY follow their latest release (Rule 6). SHOULD NOT include a privilege escalation tool, such as `sudo`, to install tools later.
- Set a default command, such as a shell, and let the caller replace it with any tool and its arguments.
- Write work to a mounted workspace, such as `/workspace`. MUST NOT rely on files left by an earlier container.
- MUST NOT run a production service from a tool image. A tool image MAY serve as the build stage of a service image (Rule 7).

```dockerfile
USER 10001:10001
WORKDIR /workspace
CMD ["/bin/sh"]
```

## Rule 20: Install each package from the first source that has the requested version

Unless the user names another source, every image MUST take each package or tool from the first source in this order that offers the requested major and minor version (Rule 6). With no version requested, the distribution's version counts as a match.

| Priority | Source | How |
|----------|--------|-----|
| 1 | Distribution of the base image (Rule 5) | Its package manager, pinned by major and minor version |
| 2 | Release file on the project's GitHub releases page | Download it and check its published checksum in the same step |
| 3 | Source code | Build it in its own stage and copy only the result (Rule 7) |

- Distribution packages come first, because they get security patches from one source and the vulnerability scanner tracks them.
- Take a release file built statically or for musl (Rule 5), for each target platform (Rule 18).
- MUST NOT fetch a package from any other URL or third-party repository without the user's approval.

```dockerfile
# Alpine has no orderctl 2.3: use the GitHub release file
ARG TARGETARCH
RUN <<EOF
set -eu
base=https://github.com/example/orderctl/releases/download/v2.3.1
file=orderctl_linux_${TARGETARCH}.tar.gz
wget -q "$base/$file" "$base/checksums.txt"
grep " $file\$" checksums.txt | sha256sum -c -
tar -xzf "$file" -C /usr/local/bin orderctl
rm "$file" checksums.txt
EOF
```

## Rule 21: Make the base image registry configurable

Every image definition MUST take the registry of its base images from a build argument named `BASE_REGISTRY`, with Docker Hub (`docker.io`) as the default. A team can then build through a mirror or a private proxy, such as one without internet access, without changing the manifest.

- Declare `BASE_REGISTRY` before the first `FROM`, and prefix with it every base image that comes from Docker Hub, in every stage.
- Name Docker Hub official images by their full path, `library/<name>`, so that a mirror resolves them.
- An image from another registry, such as `ghcr.io`, keeps its full name. `scratch` takes no prefix.
- MUST NOT put credentials in `BASE_REGISTRY` (Rule 1). Log in to the mirror before the build.

```dockerfile
ARG BASE_REGISTRY=docker.io
FROM ${BASE_REGISTRY}/library/golang:1.27 AS build
FROM ${BASE_REGISTRY}/library/alpine:3.25 AS full
```

## Rule 22: Write multi-command RUN steps as heredocs

A `RUN` step that runs more than one command SHOULD be a heredoc with one command per line, not a chain of `&&` and `\`. A heredoc reads as a script, and a missing backslash cannot silently split it.

- Make `set -eu` the first line, because a heredoc does not stop at a failing command by itself.
- Use `EOF` as the delimiter, and put the closing `EOF` alone and unindented on its own line.
- Keep a step with one command on one line. A long command MAY continue over several lines with `\`.
- The build tool MUST support heredocs. Docker needs the syntax directive of Docker Rule 1.

```dockerfile
RUN <<EOF
set -eu
apk add --no-cache --root /rootfs --initdb alpine-release~3.25
mkdir -m 1777 /rootfs/tmp
EOF
```
