# beall-claude-marketplace

Private Claude Code marketplace holding one plugin, **vault**: Python/Django coding standards and a two-command ticket workflow built on [mattpocock-skills](https://github.com/mattpocock/skills).

## Install

```
/plugin marketplace add tylerbeall/beall-claude-marketplace
/plugin install vault@beall-claude-marketplace
```

The repo is private, so git needs credentials (`gh auth login && gh auth setup-git`). Pull changes with `/plugin marketplace update beall-claude-marketplace`.

For local development: `claude --plugin-dir /path/to/beall-claude-marketplace`.

## Workflow

See [docs/design.md](docs/design.md).

| Command | What it does |
| --- | --- |
| `/discover-this <feature>` | Grill a feature into agreed design, names, testing decisions, and refactor scope |
| `/build-this <ticket or request>` | Build one ticket (or a one-off request) with builder, test-builder, and reviewers; leaves work uncommitted |

Standards skills (loaded automatically by the agents, and by Claude when writing Python): `python-functions`, `django-endpoints`, `data-structures`, `code-notes`, `testing`, `naming`.
