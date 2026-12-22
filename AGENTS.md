# AGENTS.md

Instructions for coding agents, such as GitHub Copilot, that work in this repository. Claude Code reads the same instructions from `CLAUDE.md`.

Before you change any file, read these two files and follow them:

1. `CLAUDE.md`: the layout of the four plugins, the commands, the shared files and the order of precedence between rule files.
2. `plugins/rule-authoring/skills/write-rule-file/authoring_rules.md`: the authoring rules that every rule file and skill MUST follow. `CLAUDE.md` imports it with `@`, which only Claude Code expands.

Before you finish, run `python3 scripts/check_rules.py` and fix every error it reports.
