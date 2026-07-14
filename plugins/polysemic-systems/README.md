# Polysemic Systems for Claude Code

A proof-of-concept question gate for coding agents. It injects the productive-ambiguity contract on each user prompt and provides the `/polysemic-systems:productive-ambiguity` skill.

## Local development

```sh
claude --plugin-dir ./plugins/polysemic-systems
```

From a live session, run `/reload-plugins` after changes. To validate the standalone marketplace:

```sh
claude plugin validate .
```

Once published as `github.com/polysemic-systems/polysemic-claude-code`:

```text
/plugin marketplace add polysemic-systems/polysemic-claude-code
/plugin install polysemic-systems@polysemic-systems
```
