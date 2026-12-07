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
   e. Testing round: seams, scenarios, unit tests, prior-art test files
   f. Refactor scan of touched code vs standards → user accepts/declines each item
   g. Spec readiness: every /to-spec template section settled
   h. Decisions Summary (Naming, Testing, Out of Scope, Refactor Scope)
3. You: /to-spec, then /to-tickets   (one spec, possibly several tickets)
4. /build-this <ticket path or reference | one-off request>   (one ticket, current branch, no worktrees)
   0. Mode: ticket from .scratch/<feature>/, or one-off → confirmed requirements written to .scratch/one-off/
   a. Builder PLAN: read ticket/spec/code; stop on conflict or gap; write the plan file
   b. Builder IMPLEMENT ‖ test-builder writes scenario tests from ticket + Testing Decisions + plan
   c. Targeted run (touched modules, coverage on them); builder fixes (ticket decides who is right)
   d. Review round 1: notes, test, and final reviewers on the whole change; the notes-reviewer fixes notes itself (checked code-unchanged)
   e. Blocking findings → snapshot → owner fixes → targeted run → rerun in-scope reviewers on the fix diff; max 3 rounds
   f. Full-suite gate once review is clean; a failure is another round (final-reviewer only)
   g. Report, with a test-run log; everything left uncommitted
5. You: review, commit, push, open the PR. Next ticket: back to 1 or 4.
```

## Decisions

- **Standards win over repo patterns** for code added or rewritten. Untouched code changes only when the ticket's Refactor Scope says so; otherwise reviewers note it as advisory.
- **Discovery is where the human decides**: design, names, and refactor scope are settled before building, so the builder never guesses.
- **Stops**: a conflict between ticket and code, a decision the spec doesn't settle, work outside scope, an unsettleable test disagreement, or blocking findings or a failing full-suite gate after round 3. The ticket is never edited; after a stop is resolved, `/build-this` asks whether to update it.
- **One-off requests become ticket files**: `/build-this` writes the request and its user-confirmed requirements to `.scratch/one-off/`, so agents and reviewers work from a file either way. A one-off has no spec and no Refactor Scope. A ticket reference that doesn't resolve is a stop, never a silent fallback to one-off.
- **Discovery settles testing**: seams, scenarios, unit tests, and prior art are agreed in `/discover-this`, so `/to-spec` writes them up instead of raising them. The spec's Testing Decisions bind the test-builder and test-reviewer.
- **The orchestrator runs every test**: agents get a digest (counts, failure tracebacks, coverage for changed files), never raw output. The test-builder only checks collection.
- **Light review rounds**: the full suite runs once, as a gate after review is clean; each round uses targeted runs with coverage on touched modules. Rounds 2 and 3 rerun only the reviewers the fix falls under (final-reviewer always), on the fix diff against a temporary-index snapshot (`git stash create` fails on `git add -N` files). Pocock's `code-review` is not part of the round: the final-reviewer covers spec fidelity, vault standards, project `CLAUDE.md` rules, and side effects. Run it by hand before a PR if wanted.
- **Separation**: the builder edits functional code only, the test-builder edits tests only, the notes-reviewer edits notes only. Unreachable branches go from test-builder to builder, who decides on `# pragma: no cover` or escalates.
- **Notes are fixed in review, not sent back**: a note fix changes no behaviour, so it costs no builder turn, test run, or round. The orchestrator snapshots before each review and runs `check_notes_only.py`, which compares each changed file's syntax tree with docstrings dropped (comments never reach the tree); any code change is a stop. The notes-reviewer runs alongside the other reviewers, so their line numbers may drift; fixers work from the finding's description.
- **Agents load standards at startup** through the `skills:` frontmatter, so they never depend on remembering to load them. A SessionStart hook reminds ad hoc sessions.
- **No worktrees or parallel tickets**: migrations make parallel tickets in one backend risky. One ticket per `/build-this`.
- **Pocock's plugin is a dependency**, not a copy. `/grill-with-docs` cannot be called from another skill, so `/discover-this` calls the two skills it wraps (`grilling`, `domain-modeling`).
- **No plugin version**: every pushed commit is a new version.

## Future

- Agent-created branches and PRs.
- Jira as the ticket source, with stops posted as ticket comments.
- Parallel tickets in worktrees (needs per-worktree test databases and migration ordering).
