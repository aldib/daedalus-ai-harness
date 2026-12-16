---
paths:
  - "**/Taskfile.yml"
  - "**/*.Taskfile.yml"
---

# Taskfile Automation Rules

These rules apply to every automation script written for Task (https://taskfile.dev), version 3: the root `Taskfile.yml`, the files it includes, and the scripts its tasks call. Use them when you write, review or generate tasks that build, check, test or release a project. Where a task runs the image workflow, `rules/iac/implementation/container_workflow.md` sets what each step does. This file applies `rules/iac/design/general_rules.md` to Task. That file and the other design files under `rules/iac/design/` win over this file in any conflict. MUST, SHOULD and MAY are used as defined in `rules/general_rules.md`. "IaC Rule n" refers to `rules/iac/design/general_rules.md`, and "Container Rule n" to `rules/iac/design/container_rules.md`.

## Rule 1: Make the Taskfile the single entry point

- Every repository MUST have one `Taskfile.yml` at its root.
- Developers and CI MUST run the same tasks. A CI job calls `task <name>` and MUST NOT repeat the task's commands.
- Run `task --list` to show every public task.

## Rule 2: Never put secrets in a Taskfile

IaC Rule 2 applies.

- MUST NOT write a secret in a Taskfile, a `vars` default or a committed dotenv file.
- A `dotenv` file that holds local secrets MUST be listed in `.gitignore`. Commit a `.env.example` with placeholder values.
- Set `silent: true` on any command that would print a secret.

## Rule 3: Pin Task and every tool a task calls

IaC Rule 3 applies.

- Pin the major and minor version of Task, 3.39 or later, in the tool version file the project uses, such as `.tool-versions` or `mise.toml`, and install that version in CI.
- SHOULD run the tools a task calls from the project's tool image (Container Rule 19), so that every machine uses the same versions. A tool image MAY follow the latest release of each tool.
- SHOULD NOT use experimental features, which change between releases.

## Rule 4: Fail fast

- Set `set: [errexit, nounset, pipefail]` at the top level, so that a failing line in a multi-line command stops the task.
- MUST NOT use `ignore_error: true`, except in a cleanup command, with a comment that gives the reason.
- Use `defer` for cleanup that must run even when the task fails.

## Rule 5: Follow the Task style guide

- Name every Taskfile with the suffix `.Taskfile.yml`, such as `taskfiles/image.Taskfile.yml`, so that it is recognisable anywhere in the repository. The root file is named `Taskfile.yml` exactly, because Task finds it only by that name.
- MUST NOT use `taskfile.yml`, `Taskfile.yaml` or `.yaml` for an included file.
- Indent with two spaces.
- Order the top-level keys as `version`, `includes`, settings such as `output` and `set`, `vars`, `env`, then `tasks`.
- Add the schema comment as the first line, so that editors validate the file.

```yaml
# yaml-language-server: $schema=https://taskfile.dev/schema.json
version: '3'
```

## Rule 6: Name tasks with verbs in kebab-case

- Name each task with a verb in kebab-case, such as `build`, `scan-manifest` or `release`.
- Group tasks by domain with includes (Rule 7), so that names read `image:build` and `api:lint`.
- Every repository SHOULD offer these root tasks: `default`, `lint`, `test`, `build` and `clean`.
- The `default` task SHOULD run `task --list`.

## Rule 7: Split tasks by domain with includes

Keep the root `Taskfile.yml` short. Put each domain in its own file under `taskfiles/` and include it under a namespace. Set `dir` when the tasks must run in another folder.

```yaml
includes:
  image:
    taskfile: taskfiles/image.Taskfile.yml
    dir: order-api
  api: taskfiles/api.Taskfile.yml
```

Refer to paths with `{{.ROOT_DIR}}` or `{{.TASKFILE_DIR}}`, not with paths relative to where the user runs `task`.

## Rule 8: Describe public tasks and hide helpers

- Every public task MUST have a `desc` of one line, which `task --list` shows.
- Add a `summary` when the task needs inputs or has side effects.
- Mark every helper task `internal: true`, so that it is hidden and cannot be called directly.
- A task with neither `desc` nor `internal: true` is a defect.

## Rule 9: Declare every input

- Declare each variable a task needs under `requires`, with an `enum` when only some values are valid.
- Name variables in `UPPER_SNAKE_CASE` and write templates without spaces, such as `{{.VERSION}}`.
- Give optional variables a default with the `default` function.
- MUST NOT hard-code an environment name, URL or credential in a task (IaC Rule 6).

```yaml
release:
  desc: Tag, sign and release the scanned image
  requires:
    vars:
      - VERSION
      - name: TARGET
        enum: [staging, production]
```

## Rule 10: Check the preconditions

Add `preconditions` with a `msg` for each tool, file or state a task needs, so that it fails at once with a clear message.

```yaml
preconditions:
  - sh: command -v docker
    msg: Docker is not installed. Install Docker 27 or later.
```

## Rule 11: Skip work that is already done

- Give each task that produces files `sources` and `generates`, so that Task skips it when nothing changed. Use `method: checksum`.
- Give each setup task a `status` check, so that it runs only when its result is missing.
- List the `.task/` folder in `.gitignore`.

## Rule 12: Use deps only for independent tasks

- `deps` run in parallel. Use them only for tasks that do not depend on each other.
- Call tasks in order with `cmds: [{task: lint}, {task: build}]` when order matters.
- Set `run: once` on a task that several others depend on.

## Rule 13: Keep commands short and portable

- Keep each command to one line. Move a task's logic into a script under `scripts/` when it needs more than 20 commands, and write the script for both bash and PowerShell (Rule 17).
- Write one-line commands that Task's built-in shell runs on Linux, macOS and Windows, so that they need no second form.
- Pass extra arguments with `{{.CLI_ARGS}}`, such as `task test -- -run TestOrder`.

## Rule 14: Confirm destructive tasks

IaC Rule 11 applies. A task that deletes data, overwrites a release or deploys to production MUST set `prompt`. CI MUST pass `--yes` explicitly on the command line for such a task.

```yaml
clean-registry:
  desc: Delete every staged image older than 30 days
  prompt: This deletes staged images. Continue?
```

## Rule 15: Expose each workflow step as a task

Expose each step of an implementation workflow as its own task, so that developers and CI run every step the same way. Add one task that runs all the steps in order.

| Workflow step | Task |
|---------------|------|
| `rules/iac/implementation/container_workflow.md` Step 2 | `image:lint` |
| Step 3 | `image:scan-manifest` |
| Step 4 | `image:build` |
| Step 5, service images only | `image:reduce` |
| Step 6 | `image:scan` |
| Step 7 | `image:release` |
| Steps 2 to 7 | `image:ci` |

## Rule 16: Validate the Taskfile in CI

- Validate every Taskfile against `https://taskfile.dev/schema.json` in CI.
- Run `task --dry <name>` after a change, to check the commands a task would run without running them.

## Rule 17: Run scripts in bash or PowerShell, chosen by the OS

Every task MUST run on Linux, macOS and Windows, choosing the shell from the OS it runs on, without asking the user.

- Write every script in two forms with the same name and behaviour: `scripts/<name>.sh` for bash and `scripts/<name>.ps1` for PowerShell 7 (`pwsh`).
- Select the form with `platforms` on each command, which Task matches against the OS it runs on: `[linux, darwin]` for bash, `[windows]` for PowerShell.
- Where only a value differs between operating systems, select it with the `OS` template function, such as `{{if eq OS "windows"}}.exe{{end}}`.
- Make both forms fail fast (Rule 4). Start bash scripts with `set -euo pipefail`. Start PowerShell scripts with `$ErrorActionPreference = 'Stop'` and `$PSNativeCommandUseErrorActionPreference = $true`.
- Lint bash scripts with `shellcheck` and PowerShell scripts with PSScriptAnalyzer (`Invoke-ScriptAnalyzer`), and fail on a warning.

```yaml
build:
  desc: Build the order-api image
  cmds:
    - cmd: bash scripts/build-image.sh {{.CLI_ARGS}}
      platforms: [linux, darwin]
    - cmd: pwsh -NoProfile -File scripts/build-image.ps1 {{.CLI_ARGS}}
      platforms: [windows]
```

## Rule 18: Describe each task in plain words, without listing tools

- A task's `desc` and `summary` MUST NOT name the tools the task runs, such as `docker`, `shellcheck`, `pwsh` or `cosign`.
- Each `desc` MUST say what the task does in one clear, concise sentence, in the imperative, of no more than 80 characters.
- A `summary` MUST be concise. Keep it to a few short sentences on inputs and side effects.

```yaml
# Wrong: names tools
build:
  desc: Runs docker buildx build with cosign signing

# Right: says what the task does
build:
  desc: Build the order-api image for every target platform
```

## Rule 19: Prefix internal variables with an underscore and keep them out of descriptions

- A variable that a task generates for its own convenience MUST start with `_`, such as `_IMAGE_TAG`.
- A `desc` or `summary` MUST NOT name or describe such a variable. Describe the result the user gets instead.
- Do not use a `_` variable as an input. Inputs are declared under `requires` (Rule 9).

```yaml
# Wrong: exposes an internal variable
tag:
  desc: Tag the image with _IMAGE_TAG
  vars:
    _IMAGE_TAG: '{{.VERSION}}-{{.REVISION}}'

# Right: describes the result only
tag:
  desc: Tag the image with its version and revision
  vars:
    _IMAGE_TAG: '{{.VERSION}}-{{.REVISION}}'
```
