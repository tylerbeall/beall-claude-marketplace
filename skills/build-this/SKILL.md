---
name: build-this
description: Build one ticket, or a one-off request, on the current branch through builder, test-builder, and review stages, leaving the work uncommitted.
disable-model-invocation: true
argument-hint: <ticket path or reference | one-off request>
---

# Build this

Build the request below on the current branch. You are the **orchestrator**: you dispatch the vault agents, run every test, relay questions to the user, and never write functional or test code yourself.

Request: $ARGUMENTS

## 0. Mode

Decide which mode the request is before anything else:

- **Ticket mode**: the request points at a ticket written by `/to-tickets`: a path to a file under `.scratch/`, or a reference that resolves to one (a feature name, a ticket number or title, "the next ticket for <feature>"). Resolve references by listing `.scratch/*/` ticket files.
- **One-off mode**: the request describes the work itself and names no ticket.

If the request reads like a ticket reference but resolves to no file or to several, stop and list the candidates. If it is unclear which mode is meant, ask. Never fall back to one-off mode silently because a ticket could not be found.

In one-off mode, turn the request into a ticket so every later step works from a file:

1. Draft it: a one-line title, the request verbatim under **Request**, and the requirements it implies as a numbered list under **Requirements**. Add nothing the request does not ask for. There is no Refactor Scope: code outside the request stays untouched.
2. Show the draft and ask the user to confirm or correct the requirements. Reviewers check the change against this list, so it is the contract.
3. Write it to `.scratch/one-off/<yyyy-mm-dd>-<slug>.md`.

From here on, "the ticket" means this file. There is **no spec**: wherever a step passes the spec path, pass "spec: none (one-off request; the ticket is the only source of requirements)". At a stop, update the one-off ticket with the answer without asking.

## Stops

A **stop** pauses the run and asks the user. Stop when:

- an agent returns `STATUS: QUESTION`;
- a test failure cannot be settled from the ticket;
- the test commands or coverage flags cannot be found;
- the notes-only check finds a code change (step 5);
- blocking findings or a failing full-suite gate survive the third round.

At a stop, present the problem, what the ticket says, what the code shows, and the options. Never guess past it. After the user answers, resume the same agent with the answer (`SendMessage` to its id), then ask whether the ticket file should be updated to reflect the answer. The ticket and spec are otherwise never edited.

## Test runs

You are the only one who runs tests; agents work from the output you give them. There are two kinds of run:

- **Targeted run**: the targeted command for every module either agent touched, plus `--cov=<touched modules> --cov-report=term-missing`. Every build and fix round uses it.
- **Full-suite gate**: the full command with coverage, run once the change has passed review (step 7).

From each run's output, build a **digest**: pass/fail counts, the traceback of each failure, and the `term-missing` coverage lines for changed files only. Agents get the digest, never the raw output.

Keep a **test-run log** for the report: one line per run with the step, the command, its scope, and the result.

## Snapshots

A **snapshot** records the working tree as a git tree id without touching the index or the files. It starts from a copy of the index, so files that are both tracked and gitignored are included:

`idx=$(mktemp) && cp "$(git rev-parse --git-path index)" "$idx" && GIT_INDEX_FILE="$idx" git add -A && GIT_INDEX_FILE="$idx" git write-tree; rm -f "$idx"`

Take a **review snapshot** at the start of every review round (step 5), to check the notes-reviewer's edits, and a **fix snapshot** before every fix (steps 6 and 7), to give reviewers the fix diff (`git diff <fix snapshot>`).

## 1. Preflight

- The ticket file exists. In ticket mode, its spec is `spec.md` in the ticket's feature directory (`.scratch/<feature>/`); read both.
- The **base** is the merge-base with `main` (`git merge-base main HEAD`).
- Note any uncommitted changes already present (`git status --porcelain`) so they are not mistaken for this run's work; ask the user before proceeding if there are any.
- The **test commands** come from the project's `CLAUDE.md`: a **targeted** command that runs one module's tests (such as `bin/test apps/<module>`), and the **full** command with coverage. The targeted command must accept the coverage flags above (it passes extra arguments to pytest, and `pytest-cov` is installed). Stop if any of this is unclear.
- The **plan path** is `.scratch/<feature>/build/<ticket-file-stem>-plan.md` (one-off mode: `.scratch/one-off/build/<ticket-file-stem>-plan.md`).

## 2. Plan

Dispatch the `vault:builder` agent: phase PLAN, with the ticket, spec, and plan paths. Keep its agent id: the same builder serves every later phase.

On `STATUS: QUESTION`, stop. Done when the builder returns `STATUS: DONE` with the plan written.

## 3. Build

In one message, run both concurrently:

- Resume the builder: phase IMPLEMENT.
- Dispatch the `vault:test-builder` agent with the ticket, spec, and plan paths. Keep its id.

Handle each `STATUS: QUESTION` as a stop. Done when both return `STATUS: DONE`.

## 4. Targeted tests

Make new files visible to `git diff` without staging their content: `git add -N <new files>`. Then do a targeted run.

On failures, resume the builder (phase FIX) with the digest. Route its `TEST_WRONG` items to the test-builder, and the test-builder's `UNREACHABLE` items to the builder (phase FIX). Do a targeted run after each fix.

Done when the targeted run passes; its digest goes to the reviewers. Stop if it still fails after three fix attempts.

## 5. Review round

Take a review snapshot. The notes-reviewer fixes notes itself while the other reviewers read, so their line numbers may drift; fixers work from each finding's description.

**Round 1** reviews the whole change. Dispatch in one message:

- `vault:notes-reviewer`: base, changed and new files.
- `vault:test-reviewer`: ticket, spec, and plan paths, base, changed and new files, the digest.
- `vault:final-reviewer`: ticket, spec, and plan paths, base, changed and new files, the digest.

**Rounds 2 and 3** review the fix. Rerun a reviewer when the fix falls in its scope:

- `vault:final-reviewer`: every round.
- `vault:notes-reviewer`: the fix diff adds or changes a docstring or comment.
- `vault:test-reviewer`: the fix touches test files, or the digest shows changed lines that are newly uncovered.

Give each rerun reviewer the same inputs as round 1, plus the fix diff and, for the test-reviewer and final-reviewer, the previous round's findings. The final-reviewer gets every reviewer's previous findings and confirms each blocking one is resolved.

When the reviewers return, check that the notes-reviewer changed notes only: `python3 -I <this skill's base directory>/check_notes_only.py <review snapshot>`. It prints each file whose code changed once comments and docstrings are set aside, and exits 1 when there are any. On exit 1, stop and show `git diff <review snapshot> -- <file>` for each printed file.

Collect findings. Reviewers tag their own as `BLOCKING` or `ADVISORY`; the notes-reviewer's `FIXED` lines need no action.

## 6. Fix loop

With no blocking findings, go to step 7. If this was round 3, stop and report. Otherwise:

1. Take a fix snapshot.
2. Send blocking findings to the agent that owns the file (functional code → builder, phase FIX; tests → test-builder).
3. Run step 4, then step 5 as the next round.

## 7. Full-suite gate

Run the full command with coverage. When it passes, go to the report.

On failures, the gate counts as the next round: if that would be round 4, stop and report. Otherwise take a fix snapshot, resume the builder (phase FIX) with the digest, route `TEST_WRONG` and `UNREACHABLE` items as in step 4, run step 4, then run step 5 with only the `vault:final-reviewer`, and continue from step 6, which leads back to this gate.

## 8. Report

Leave everything uncommitted. Report, in this order:

1. **Serious discrepancies**: anything the user must look at: unresolved blocking findings, spec-vs-code tensions, risky migrations.
2. **Decisions made without the ticket**, and **standards departures** with their reasons: from the builder's reports.
3. **Pragmas added**, each with its reason.
4. **Notes fixed** by the notes-reviewer: a count per file.
5. **Advisory findings**, including refactor suggestions outside scope.
6. **Tests**: the full-suite gate result and coverage, then the test-run log.
7. **Files changed** and migrations created/run.
