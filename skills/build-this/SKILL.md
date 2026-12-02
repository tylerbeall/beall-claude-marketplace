---
name: build-this
description: Build one ticket, or a one-off request, on the current branch through builder, test-builder, and review stages, leaving the work uncommitted.
disable-model-invocation: true
argument-hint: <ticket path or reference | one-off request>
---

# Build this

Build the request below on the current branch. You are the **orchestrator**: you dispatch the vault agents, run tests, relay questions to the user, and never write functional or test code yourself.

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
- the test commands cannot be found;
- blocking findings survive the third review round.

At a stop, present the problem, what the ticket says, what the code shows, and the options. Never guess past it. After the user answers, resume the same agent with the answer (`SendMessage` to its id), then ask whether the ticket file should be updated to reflect the answer. The ticket and spec are otherwise never edited.

## 1. Preflight

- The ticket file exists. In ticket mode, its spec is `spec.md` in the ticket's feature directory (`.scratch/<feature>/`); read both.
- The **base** is the merge-base with `main` (`git merge-base main HEAD`).
- Note any uncommitted changes already present (`git status --porcelain`) so they are not mistaken for this run's work; ask the user before proceeding if there are any.
- The **test commands** come from the project's `CLAUDE.md`: a **targeted** command that runs one module's tests (such as `bin/test apps/<module>`), and the **full** command with coverage. Stop if either is unclear.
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

Run the targeted command for every module either agent touched. On failures, resume the builder (phase FIX) with the failure output. Route its `TEST_WRONG` items to the test-builder, and the test-builder's `UNREACHABLE` items to the builder (phase FIX). Rerun the targeted tests after each fix.

Done when the targeted tests pass. Stop if they still fail after three fix attempts.

## 5. Review round

1. Make new files visible to `git diff` without staging their content: `git add -N <new files>`.
2. Start the full test command (with coverage) in the background.
3. Call the Skill tool for `mattpocock-skills:code-review` with: fixed point `<base>`; "the change is uncommitted: review the working tree with `git diff <base>`"; spec sources: the ticket and spec paths.
4. When the full run finishes, dispatch in one message: `vault:notes-reviewer`, `vault:test-reviewer`, `vault:final-reviewer`. Give each the ticket, spec, and plan paths, the base, the changed and new files, and the full run's output.
5. Collect findings. Vault reviewers tag their own. For `code-review`: a Spec-axis gap or a breach of a vault standard is `BLOCKING`, unless the plan lists it under **Standards departures**; other smells are `ADVISORY`.

Every round runs all reviewers.

## 6. Fix loop

With no blocking findings, go to the report. Otherwise, if this was review round 3, stop and report. Otherwise send blocking findings to the agent that owns the file (functional code → builder, phase FIX; tests → test-builder), rerun step 4, and run step 5 again.

## 7. Report

Leave everything uncommitted. Report, in this order:

1. **Serious discrepancies**: anything the user must look at: unresolved blocking findings, spec-vs-code tensions, risky migrations.
2. **Decisions made without the ticket**, and **standards departures** with their reasons: from the builder's reports.
3. **Pragmas added**, each with its reason.
4. **Advisory findings**, including refactor suggestions outside scope.
5. **Tests**: full run result and coverage.
6. **Files changed** and migrations created/run.
