---
name: containerisation-implementation
description: Apply the shared containerisation rules when you design, write, change or review a container-based workload, such as a Dockerfile, Containerfile, .dockerignore or Compose file, and the steps that lint, scan, build, reduce, tag, sign and release its image. Use for service and tool images, base images, package sources, non-root users, multi-platform builds and image vulnerability scans.
paths:
  - "**/{Dockerfile,Containerfile}*"
  - "**/*.{dockerfile,containerfile}"
  - "**/.{dockerignore,containerignore}"
  - "**/{compose,docker-compose}*.{yaml,yml}"
  - "**/.hadolint.{yaml,yml}"
  - "**/.trivyignore*"
---

# Implement a containerised workload

This skill applies the rules in the plugin's `rules/` folder. Read the rule files each time instead of working from memory, because they change. Every rule file path in this skill is relative to this `SKILL.md`, so it works in Claude Code and GitHub Copilot alike.

## Step 1: Read the rules

Read these files in order. An earlier file wins over a later one.

1. `../../rules/general_rules.md`, for MUST, SHOULD, MAY and the design principles of Rule 5.
2. `../../rules/iac/design/general_rules.md`
3. `../../rules/iac/design/container_rules.md`
4. `../../rules/iac/design/docker_rules.md`, for a `Dockerfile`, `.dockerignore` or Compose file.
5. `../../rules/iac/implementation/container_workflow.md`. Read it whenever you write a `Dockerfile`, because Step 1 of the workflow is writing it.

A reference in the form `<plugin>:<path>` points to a file in another plugin of the marketplace. Use the `continuous-integration` skill for the Taskfile that runs the workflow's tasks, if that plugin is installed.

## Step 2: Apply the rules

- Decide whether each image is a service image or a tool image (`container_rules.md` scope), and state the kind in the image's description annotation.
- Use Docker unless the user names another tool. If they do, say that the workflow needs a recorded reason for it.
- Ask for the registry, the version scheme and the target platforms when the user has not given them. Use `registry.example.com` as a placeholder until then.

## Step 3: Check, or report a review

Check the result against each numbered rule in the files you read, and fix every breach. If you can run `hadolint` or `docker build --check`, run them and fix every error.

When the user asks only for a review, change no files. Report each breach with its location, rule file and rule number, MUST breaches first, then SHOULD.

End your reply with the rule files you applied, any SHOULD you broke with its reason, and the open questions.
