# vault design

## Workflow

```
0. One-time per project: /setup-matt-pocock-skills → local markdown (.scratch/)
1. You: create the branch off main
2. /discover-this <feature>
   a. Preflight: Pocock skills available, project setup present → else stop
   b. Load vault standards
   c. grilling + domain-modeling (what /grill-with-docs runs)
   d. Naming round: models/fields/concepts → GLOSSARY.md; functions/variables → summary
   e. Refactor scan of touched code vs standards → user accepts/declines each item
   f. Decisions Summary (Naming Decisions, Refactor Scope)
3. You: /to-spec, then /to-tickets   (one spec, possibly several tickets)
4. /build-this <ticket path or reference | one-off request>   (one ticket, current branch, no worktrees)
   0. Mode: ticket from .scratch/<feature>/, or one-off → confirmed requirements written to .scratch/one-off/
   a. Builder PLAN: read ticket/spec/code; stop on conflict or gap; write the plan file
   b. Builder IMPLEMENT ‖ test-builder writes scenario tests from ticket + plan
   c. Targeted tests per touched module; builder fixes (ticket decides who is right)
   d. Review: full suite + Pocock code-review, then notes/test/final reviewers
   e. Blocking findings → resume the same builder → all reviewers again; max 3 rounds
   f. Report; everything left uncommitted
5. You: review, commit, push, open the PR. Next ticket: back to 1 or 4.
```

## Decisions

- **Standards win over repo patterns** for code added or rewritten. Untouched code changes only when the ticket's Refactor Scope says so; otherwise reviewers note it as advisory.
- **Discovery is where the human decides**: design, names, and refactor scope are settled before building, so the builder never guesses.
- **Stops**: a conflict between ticket and code, a decision the spec doesn't settle, work outside scope, an unsettleable test disagreement, or blocking findings after round 3. The ticket is never edited; after a stop is resolved, `/build-this` asks whether to update it.
- **One-off requests become ticket files**: `/build-this` writes the request and its user-confirmed requirements to `.scratch/one-off/`, so agents and reviewers work from a file either way. A one-off has no spec and no Refactor Scope. A ticket reference that doesn't resolve is a stop, never a silent fallback to one-off.
- **Separation**: the builder edits functional code only, the test-builder edits tests only. Unreachable branches go from test-builder to builder, who decides on `# pragma: no cover` or escalates.
- **Agents load standards at startup** through the `skills:` frontmatter, so they never depend on remembering to load them. A SessionStart hook reminds ad hoc sessions.
- **No worktrees or parallel tickets**: migrations make parallel tickets in one backend risky. One ticket per `/build-this`.
- **Pocock's plugin is a dependency**, not a copy. `/grill-with-docs` cannot be called from another skill, so `/discover-this` calls the two skills it wraps (`grilling`, `domain-modeling`).
- **No plugin version**: every pushed commit is a new version.

## Future

- Agent-created branches and PRs.
- Jira as the ticket source, with stops posted as ticket comments.
- Parallel tickets in worktrees (needs per-worktree test databases and migration ordering).
