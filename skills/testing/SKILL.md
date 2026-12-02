---
name: testing
description: Standards for writing and reviewing Python/Django tests. Use when writing tests, deciding what to test, judging coverage, or reviewing a test suite.
---

# Testing

## Scenarios first

Tests are written as **scenarios** from the caller's point of view: "when this endpoint receives X under condition A, what happens? When X changes to D, is that a failure, and which one?" The bulk of a suite exercises endpoints and service main functions end to end, asserting on the response *and* on the resulting state (database rows, files, side effects).

For each endpoint:

- The success path, asserting response body and state.
- Every response code in the endpoint's docstring, each triggered by its real cause.
- Input variations that change the outcome: each scenario that should fail, asserting the specific failure (status and message or state left unchanged).
- Access: a user without access to the target gets the documented refusal.

For a service, drive it through its main function with the same scenario mindset.

## Unit tests for single functions

Write a direct test for one function only when it holds branching or calculation logic (geometry, math, parsing) that is awkward to reach fully through a scenario test, or when it is a shared helper used across modules. Most functions are covered by the scenarios that pass through them.

## Coverage

Meet the project's coverage bar through scenarios. A branch that cannot be reached without changing non-test code is reported back, never forced: test code never edits functional code. The builder decides whether that branch gets `# pragma: no cover`.

## Conventions

Follow the project's existing test conventions for fixtures, factories, clients, and file layout; read a neighbouring test file before writing. Name tests by scenario: `test_<action>_<condition>_<outcome>`, such as `test_export_report_other_company_returns_403`.

## Examples

- [examples/test_endpoint_scenarios.py](examples/test_endpoint_scenarios.py): an endpoint covered by scenarios.
- [examples/test_service_scenarios.py](examples/test_service_scenarios.py): a service main function covered by scenarios, plus one justified unit test.
