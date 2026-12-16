# Software Development Rules

Shared rules and skills for Claude Code. They cover API design (OpenAPI, GraphQL, protobuf), data modelling (TypeSpec), architecture, functional requirements and infrastructure as code (container images, Docker, Taskfile), with skills to apply the rules, review work against them and write new rule files. This repository is a Claude Code plugin, `software-development-rules`, and also its own marketplace, `agent-shared-rules`.

# Add and install

In a Claude Code session:

```
/plugin marketplace add aldib/agent_shared_rules_set
/plugin install software-development-rules@agent-shared-rules
```

Both commands also exist for a terminal, as `claude plugin marketplace add …` and `claude plugin install …`.

To install from another git host, use the full clone URL. The `owner/repo` shorthand always means GitHub.

```
/plugin marketplace add https://gitlab.example.com/group/agent_shared_rules_set.git
/plugin marketplace add git@gitlab.example.com:group/agent_shared_rules_set.git
```

# Pinning a branch or tag

Add `#ref` to the source, such as `aldib/agent_shared_rules_set#v0.1.0`. Without it, you get the default branch, `main`.

# Private repositories

Claude Code uses the git credentials already on your machine and never prompts for a password.

- HTTPS: your credential helper must already hold a token. For GitHub, run `gh auth login`, then `gh auth setup-git`.
- SSH: the key must be loaded in `ssh-agent`, so there is no passphrase prompt, and the host must already be in `known_hosts`.

# Sharing it with a team

In a project, run `claude plugin marketplace add aldib/agent_shared_rules_set --scope project` once, and commit the `.claude/settings.json` it writes. That file can also turn the plugin on:

```json
{
  "enabledPlugins": {
    "software-development-rules@agent-shared-rules": true
  }
}
```

Teammates who trust the folder get the marketplace registered for them. Each of them still has to run `claude plugin install software-development-rules@agent-shared-rules --scope project` once, because turning the plugin on does not download it.

# Updates

Automatic updates are off by default for your own marketplaces. Run `/plugin marketplace update agent-shared-rules`, or turn on automatic updates in `/plugin`, under the Marketplaces tab.

[plugin.json](.claude-plugin/plugin.json) has no `version` field, so installs follow the latest commit. If you add a `version`, raise it with every release, because users do not receive later commits while it stays the same.

# License

Mozilla Public License 2.0. See [LICENSE](LICENSE).
