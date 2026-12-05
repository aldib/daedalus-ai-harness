---
name: write-iac
description: Apply the shared infrastructure as code rules when you write, review or change a container image or build automation, such as a Dockerfile, Containerfile, .dockerignore, Compose file or Taskfile.yml. Use for service and tool images, image builds, linting, secret and vulnerability scans, tagging, signing and Task automation.
paths:
  - "**/{Dockerfile,Containerfile}*"
  - "**/*.{dockerfile,containerfile}"
  - "**/.{dockerignore,containerignore}"
  - "**/{compose,docker-compose}*.{yaml,yml}"
  - "**/{Taskfile,taskfile}*.{yml,yaml}"
  - "**/taskfiles/**/*.{yml,yaml}"
---

# Write infrastructure as code

This skill applies the rules in the plugin's `rules/iac/` folder. Read the rule files each time instead of working from memory, because they change.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `${CLAUDE_PLUGIN_ROOT}/rules/general_rules.md`, for MUST, SHOULD, MAY and the design principles of Rule 5.
2. `${CLAUDE_PLUGIN_ROOT}/rules/iac/design/general_rules.md`
3. `${CLAUDE_PLUGIN_ROOT}/rules/iac/design/container_rules.md`, when you write an image or a step that builds one.
4. The file for each thing you write:

| You write | Rule file |
|-----------|-----------|
| A `Dockerfile`, `.dockerignore` or Compose file | `${CLAUDE_PLUGIN_ROOT}/rules/iac/design/docker_rules.md` |
| A `Taskfile.yml` or included Taskfile | `${CLAUDE_PLUGIN_ROOT}/rules/iac/design/taskfile_rules.md` |
| Build, scan, tag or release steps, or a CI job that runs them | `${CLAUDE_PLUGIN_ROOT}/rules/iac/implementation/container_workflow.md` |

Read `container_workflow.md` also whenever you write a `Dockerfile`, because Step 1 of the workflow is writing it.

## Step 2: Apply the rules

- Decide whether each image is a service image or a tool image (`container_rules.md` scope), and state the kind in the image's description annotation.
- Use Docker unless the user names another tool. If they do, say that the workflow needs a recorded reason for it.
- Expose each workflow step as a Task task (`taskfile_rules.md` Rule 15) when the project uses Task or the user asks for automation.
- Ask for the registry, the version scheme and the target platforms when the user has not given them. Use `registry.example.com` as a placeholder until then.

## Step 3: Check before you finish

Check the result against each numbered rule in the files you read, and fix every breach. If you can run `hadolint`, `docker build --check` or `task --dry`, run them and fix every error. End your reply with the rule files you applied, any SHOULD you broke with its reason, and the open questions.
