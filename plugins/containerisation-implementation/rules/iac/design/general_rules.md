---
paths:
  - "**/{Dockerfile,Containerfile}*"
  - "**/*.{dockerfile,containerfile}"
  - "**/.{dockerignore,containerignore}"
  - "**/{compose,docker-compose}*.{yaml,yml}"
  - "**/Taskfile.yml"
  - "**/*.Taskfile.yml"
applyTo: "**/Dockerfile*,**/Containerfile*,**/*.dockerfile,**/*.containerfile,**/.dockerignore,**/.containerignore,**/compose*.yaml,**/compose*.yml,**/docker-compose*.yaml,**/docker-compose*.yml,**/Taskfile.yml,**/*.Taskfile.yml"
---

# Infrastructure as Code Design Rules

These rules apply to every file that defines how software is built, packaged, run or automated, whatever the tool: container images, Compose files, Taskfiles and any infrastructure definition added later. Use them when you write, review or generate such a file. The other IaC design files apply these rules to one subject, such as `containerisation-implementation:rules/iac/design/container_rules.md` for images and `continuous-integration:rules/automation/design/taskfile_rules.md` for automation, and this file wins over them in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`, whose Rule 5 design principles apply to every IaC file. "IaC Rule n" refers to this file.

## Rule 1: Define everything as code

- Every build, runtime and environment setting MUST live in a file in version control.
- Change infrastructure only by a reviewed change to those files. MUST NOT change a running environment by hand, such as through a web console or an ad hoc command.
- Each IaC file MUST have an owner, listed in `CODEOWNERS` or the project's equivalent.

## Rule 2: Keep secrets out of code

- Store every secret, such as a password, token or private key, in a secret manager or the CI secret store.
- Inject secrets at runtime, as environment variables or mounted files.
- MUST NOT write a secret in an IaC file, a committed configuration file, a default value or a log.
- Scan every change for secrets in CI (`containerisation-implementation:rules/iac/implementation/container_workflow.md` Step 3 shows how).
- Revoke and replace a secret that reached version control. Deleting it from the file is not enough, because it stays in the history.

## Rule 3: Pin major and minor versions in service images

- In a final service image, pin every base image, package, tool and module to its major and minor version, such as `alpine:3.25`, `golang:1.27` or `curl~8.24`. Each rebuild then picks up the latest patch release, which carries the security fixes.
- MUST NOT pin a patch version or a digest in a service image. MUST NOT use `latest`, a major version alone, a range or a branch name either.
- Base images and tool images are exempt. They MAY use the latest release of each dependency.
- An application's own lock file, such as `go.sum` or `package-lock.json`, is out of scope. It follows the language's conventions.
- Let an automated tool, such as Renovate or Dependabot, propose new major and minor versions as reviewed changes.
- Rebuild every affected image within 7 days of the release of a fix for a critical vulnerability.
- This rule covers what goes into an artefact. Deploy the artefact itself by digest (IaC Rule 5).

## Rule 4: Make every operation idempotent

Running the same definition or task twice MUST give the same result as running it once. Describe the wanted end state where the tool allows it. Where a step must run a command, check the current state first and skip the step when it is already done.

## Rule 5: Build once and promote the same artefact

- Build each artefact, such as an image or a package, once per source revision.
- Promote that same artefact from test to production by its digest or exact version. MUST NOT rebuild it for another environment.
- Replace a running artefact with a new one. MUST NOT patch it in place.

## Rule 6: Use one definition for every environment

- Use the same IaC files for every environment. Put the differences in parameters, such as variables or one configuration file per environment.
- MUST NOT hard-code an environment name, URL or account in a shared definition.
- MUST NOT keep a branch or a copied folder per environment.

## Rule 7: Grant least privilege

- Give each identity, such as a CI job, a service or a container, only the permissions its task needs.
- MUST NOT run as an administrator or root unless the task cannot work otherwise, with the reason recorded next to the exception.
- SHOULD use short-lived credentials, such as OpenID Connect federation from CI, instead of long-lived keys.

## Rule 8: Build from small, versioned modules

Apply the principles of `rules/general_rules.md` Rule 5. Split shared definitions into modules, such as image stages, included Taskfiles or reusable CI jobs. Version each module shared across repositories, and pin its major and minor version (IaC Rule 3).

## Rule 9: Name and label every resource

- Name resources in kebab-case, starting with the system name, such as `order-api` or `order-api-worker`.
- Label every resource that supports labels with its owner, its source repository and the source revision that produced it.
- Use the standard label set of the technology where one exists, such as the OCI annotations of `containerisation-implementation:rules/iac/design/container_rules.md` Rule 13.

## Rule 10: Validate every change before it applies

- CI MUST lint, scan and validate every IaC change before it is merged or applied, and fail on an error.
- Preview the effect of a change before applying it, such as with a dry run, and include the preview in the review.
- Developers and CI MUST run the same checks, through the same tasks (`continuous-integration:rules/automation/design/taskfile_rules.md` Rule 1).

## Rule 11: Protect against destructive changes

- A change that deletes data or replaces a stateful resource MUST need an explicit confirmation.
- SHOULD turn on deletion protection for every stateful resource that supports it, such as a database or a volume.

## Rule 12: Detect and fix drift

SHOULD compare each environment with its definition at least once a week. Fix drift by changing the code and applying it again, not by changing the environment by hand (IaC Rule 1).
