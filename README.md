# Software Development Rules

Shared rules and skills for Claude Code. This repository is a Claude Code marketplace, `agent-shared-rules`, with four plugins. Install only the ones you need.

| Plugin | For |
|--------|-----|
| `solution-design` | Solution architects: functional requirements in Gherkin and Mermaid, C4 architectures in FINOS CALM, decision records, and API contracts and data models in OpenAPI, GraphQL and protobuf |
| `containerisation-implementation` | Container-based workloads: image design, Dockerfiles and the image build, scan and release workflow |
| `continuous-integration` | Building and testing applications: Taskfile automation and the API lint, breaking-change, scan and code generation workflows |
| `rule-authoring` | Writing rule files and skills for Claude |

Each plugin has one skill with the same name, except `rule-authoring`, whose skill is `write-rule-file`. A reference such as `solution-design:rules/api/design/general_rules.md` in one plugin points to a rule in another, so install the plugins that work together, such as `solution-design` and `continuous-integration` for APIs.

# Add and install

In a Claude Code session:

```
/plugin marketplace add aldib/ai-assisted-sdlc
/plugin install solution-design@agent-shared-rules
/plugin install containerisation-implementation@agent-shared-rules
/plugin install continuous-integration@agent-shared-rules
/plugin install rule-authoring@agent-shared-rules
```

Both commands also exist for a terminal, as `claude plugin marketplace add …` and `claude plugin install …`.

# Install in GitHub Copilot

Copilot reads the same marketplace and plugin files. In a terminal, with GitHub Copilot CLI:

```
copilot plugin marketplace add aldib/ai-assisted-sdlc
copilot plugin install solution-design@agent-shared-rules
copilot plugin install containerisation-implementation@agent-shared-rules
copilot plugin install continuous-integration@agent-shared-rules
copilot plugin install rule-authoring@agent-shared-rules
```

In VS Code, use `/plugin marketplace add aldib/ai-assisted-sdlc` and `/plugin install <plugin>@agent-shared-rules` in Copilot Chat. The evals run only in Claude Code.

# Use the rules without a plugin

Each rule file also works as a path-scoped instruction file. Its `paths:` frontmatter is read by Claude Code and its `applyTo:` frontmatter by GitHub Copilot, with the same globs.

- Claude Code: link the file into the project's `.claude/rules/`.
- GitHub Copilot: link the file into `.github/instructions/`, with a name ending in `.instructions.md`, such as `openapi_rules.instructions.md`.

A rule file refers to others by path, so link the files it names as well, such as `rules/general_rules.md`.

# Other git hosts

To install from another git host, use the full clone URL. The `owner/repo` shorthand always means GitHub.

```
/plugin marketplace add https://gitlab.example.com/group/ai-assisted-sdlc.git
/plugin marketplace add git@gitlab.example.com:group/ai-assisted-sdlc.git
```

# Pinning a branch or tag

Add `#ref` to the source, such as `aldib/ai-assisted-sdlc#v0.1.0`. Without it, you get the default branch, `main`.

# Private repositories

Claude Code uses the git credentials already on your machine and never prompts for a password.

- HTTPS: your credential helper must already hold a token. For GitHub, run `gh auth login`, then `gh auth setup-git`.
- SSH: the key must be loaded in `ssh-agent`, so there is no passphrase prompt, and the host must already be in `known_hosts`.

# Sharing it with a team

In a project, run `claude plugin marketplace add aldib/ai-assisted-sdlc --scope project` once, and commit the `.claude/settings.json` it writes. That file can also turn the plugin on:

```json
{
  "enabledPlugins": {
    "solution-design@agent-shared-rules": true,
    "continuous-integration@agent-shared-rules": true
  }
}
```

Teammates who trust the folder get the marketplace registered for them. Each of them still has to run `claude plugin install <plugin>@agent-shared-rules --scope project` once for each plugin, because turning the plugin on does not download it.

# Updates

Automatic updates are off by default for your own marketplaces. Run `/plugin marketplace update agent-shared-rules`, or turn on automatic updates in `/plugin`, under the Marketplaces tab.

No plugin's `plugin.json`, such as [plugins/solution-design/.claude-plugin/plugin.json](plugins/solution-design/.claude-plugin/plugin.json), has a `version` field, so installs follow the latest commit. If you add a `version`, raise it with every release, because users do not receive later commits while it stays the same.

# License

Mozilla Public License 2.0. See [LICENSE](LICENSE).
