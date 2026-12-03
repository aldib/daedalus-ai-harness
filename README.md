# Add and install

In a Claude Code session:

```
/plugin marketplace add your-org/agent_shared_rules_set           # GitHub shorthand
/plugin marketplace add https://gitlab.example.com/group/agent_shared_rules_set.git   # any other host
/plugin marketplace add git@gitlab.example.com:group/agent_shared_rules_set.git      # SSH
/plugin install software-development-rules@agent-shared-rules
```

Each of these has a claude plugin marketplace add … and claude plugin install … equivalent you can run from a terminal. The owner/repo shorthand always means GitHub. For any other host, use the full URL.

# Pinning a branch or tag

Add `#ref`, such as `your-org/agent_shared_rules_set#rules-review` or `…#v0.1.0`. Without it, you get the default branch. Your work is still only on rules-review, so either merge it into main before pushing, or pin #rules-review.

Private repos work with the git credentials already on your machine. Claude Code won't prompt you for a password.

* HTTPS: your credential helper must already hold a token. For GitHub, run gh auth login, then gh auth setup-git.
* SSH: the key must be loaded in ssh-agent, so there's no passphrase prompt, and the host must already be in known_hosts.

# Sharing it with a team
In a project, run `claude plugin marketplace add <repo> --scope project` once and commit the `.claude/settings.json` it writes. That file can also turn the plugin on with 
```json
"enabledPlugins": { 
    "software-development-rules@agent-shared-rules": true 
}
```

Teammates who trust the folder get the marketplace registered for them. Each of them still has to run `claude plugin install software-development-rules@agent-shared-rules --scope project` once, because turning it on doesn't download it.

# Updates
Automatic updates are off by default for your own marketplaces. Run `/plugin marketplace update agent-shared-rules`, or turn on automatic updates in `/plugin` under the Marketplaces tab.

[plugin.json](.claude-plugin/plugin.json) currently fixes `"version": "0.1.0"`. While the version stays the same, users won't receive your later commits. Either raise the version with every release, or remove the field so installs follow the latest commit. 