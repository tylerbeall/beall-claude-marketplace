---
name: discover-this
description: Grill a feature idea into agreed decisions (design, names, testing, refactor scope) ready for /to-spec.
disable-model-invocation: true
argument-hint: <feature description>
---

# Discover this

Turn the feature idea below into a fully grilled design, with agreed names, testing decisions, and refactor scope, ready for the user to run `/to-spec`.

Feature: $ARGUMENTS

## 1. Preflight

Stop with a clear message, before anything else, if either check fails:

- **Pocock skills**: `mattpocock-skills:grilling` and `mattpocock-skills:domain-modeling` are in your available skills. If not: "Install and enable `mattpocock-skills@claude-plugins-official`, then rerun."
- **Project setup**: `docs/agents/issue-tracker.md` exists and describes the local markdown tracker (`.scratch/`). If not: "Run `/setup-matt-pocock-skills` and choose local markdown, then rerun."

## 2. Load standards

Call the Skill tool for each vault standard: `python-functions`, `django-endpoints`, `data-structures`, `code-notes`, `testing`, `naming`. They shape the design questions: function levels, gatekeeping steps, typed structures, scenario coverage.

## 3. Grill

Call the Skill tool for `grilling`, then `domain-modeling`, and run them on the feature (this is exactly what `/grill-with-docs` does). Use the loaded standards as a lens: where the design implies a main function, an endpoint, a structure passed between services, or a permission step, ask how it fits the standards. Domain terms resolved here go into `GLOSSARY.md` and decisions into ADRs, as `domain-modeling` directs.

Done when the grilling frontier is empty.

## 4. Naming round

List every significant new name the design introduces: models, fields, concepts, endpoints, service classes, main and public functions, structures, key variables. Propose a name for each under the `naming` standard and ask the user to confirm or change them, in the grilling round format.

Record confirmed models, fields, and concepts in `GLOSSARY.md`. Hold functions, variables, and structures for the summary.

Done when every listed name is confirmed.

## 5. Testing round

Settle how the feature will be tested, so `/to-spec` writes its Testing Decisions from agreed answers. Propose each item under the `testing` standard and ask the user to confirm or change it, in the grilling round format:

1. **Seams**: where the tests drive the feature. Default to the new or changed endpoints and service main functions; prefer existing seams and the fewest of them.
2. **Scenarios**: for each seam, the scenario list: the success path, every response code by its real cause, each input variation that changes the outcome, and access refusal. Name each scenario `test_<action>_<condition>_<outcome>`.
3. **Unit tests**: the single functions that get a direct test (branching or calculation logic hard to reach through a scenario, or a shared helper), or none.
4. **Prior art**: the existing test files whose fixtures, factories, and client setup the new tests follow. Read them before proposing.

Done when every seam, scenario, unit test, and prior-art file is confirmed.

## 6. Refactor scan

Read the existing code the feature will touch. List each place it breaks a vault standard: nesting depth, hidden permission checks, loose dicts passed around, stale notes, missing types, and so on. Ask the user, item by item in the grilling round format, whether the ticket work includes refactoring it. Code outside this agreed scope stays untouched during `/build-this`.

Skip the round when the scan finds nothing. Done when every item is accepted or declined.

## 7. Spec readiness

`/to-spec` writes its spec from this conversation without interviewing. Go through each section of its template and check the conversation settles it:

- **Problem Statement** and **Solution**, from the user's point of view.
- **User Stories**: every actor and what each needs from the feature.
- **Implementation Decisions**: modules built or changed, their interfaces, schema changes, API contracts.
- **Testing Decisions**: settled in step 5.
- **Out of Scope**: what the feature deliberately leaves out.

Ask about every gap in the grilling round format. Done when every section is settled.

## 8. Decisions summary

Print the summary below, then: "Next: run `/to-spec`, then `/to-tickets`."

```
## Naming Decisions
- <name>: <what it is> (<function | variable | structure | endpoint>)

## Testing Decisions
- Seam: <endpoint or main function>
  - <test_scenario_name>: <what it asserts>
- Unit tests: <function: why> | none
- Prior art: <test file>: <what to follow>

## Out of Scope
- <item>

## Refactor Scope
- <area>: <the change>   (accepted)
- <area>: <the change>   (declined, leave as is)
```
