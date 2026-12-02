---
name: build-this
description: Build one ticket on the current branch through builder, test-builder, and review stages, leaving the work uncommitted.
disable-model-invocation: true
argument-hint: <path to ticket file>
---

# Build this

Build the ticket below on the current branch. You are the **orchestrator**: you dispatch the vault agents, run tests, relay questions to the user, and never write functional or test code yourself.

Ticket: $ARGUMENTS

## Stops

A **stop** pauses the run and asks the user. Stop when:

- an agent returns `STATUS: QUESTION`;
- a test failure cannot be settled from the ticket;
- the test commands cannot be found;
- blocking findings survive the third review round.

At a stop, present the problem, what the ticket says, what the code shows, and the options. Never guess past it. After the user answers, resume the same agent with the answer (`SendMessage` to its id), then ask whether the ticket file should be updated to reflect the answer. The ticket and spec are otherwise never edited.

## 1. Preflight

- The ticket file exists. Its spec is `spec.md` in the ticket's feature directory (`.scratch/<feature>/`); read both.
- The **base** is the merge-base with `main` (`git merge-base main HEAD`).
- Note any uncommitted changes already present (`git status --porcelain`) so they are not mistaken for this run's work; ask the user before proceeding if there are any.
- The **test commands** come from the project's `CLAUDE.md`: a **targeted** command that runs one module's tests (such as `bin/test apps/<module>`), and the **full** command with coverage. Stop if either is unclear.
- The **plan path** is `.scratch/<feature>/build/<ticket-file-stem>-plan.md`.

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
5. Collect findings. Vault reviewers tag their own. For `code-review`: a Spec-axis gap or a breach of a vault standard is `BLOCKING`; other smells are `ADVISORY`.

Every round runs all reviewers.

## 6. Fix loop

With no blocking findings, go to the report. Otherwise, if this was review round 3, stop and report. Otherwise send blocking findings to the agent that owns the file (functional code → builder, phase FIX; tests → test-builder), rerun step 4, and run step 5 again.

## 7. Report

Leave everything uncommitted. Report, in this order:

1. **Serious discrepancies**: anything the user must look at: unresolved blocking findings, spec-vs-code tensions, risky migrations.
2. **Decisions made without the ticket**: from the builder's reports.
3. **Pragmas added**, each with its reason.
4. **Advisory findings**, including refactor suggestions outside scope.
5. **Tests**: full run result and coverage.
6. **Files changed** and migrations created/run.
