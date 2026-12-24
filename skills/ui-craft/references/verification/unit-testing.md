# Unit testing

Use for new or changed testable logic, state transitions, regressions and
shared behavior. Reuse the existing framework, fixtures, mocks and test
conventions; do not introduce a second runner for a local change. For
component rendering and user journeys, use
references/verification/component-testing.md.

## Select the contract

Test observable outputs and invariants at the narrowest useful boundary:

| Area | Representative cases |
| --- | --- |
| Navigation | Back/parent decisions, guarded exits, direct-entry fallback |
| State | Initial, valid/invalid transitions, reset, failure and recovery |
| Forms | Validation, submission rules, dirty state, duplicate prevention |
| Data presentation | Filter, sort, grouping, pagination and stable identity |
| Locale and theme | Supported selection, fallback, formatting, persistence policy |
| Async logic | Cancellation, stale response, retry, optimistic rollback |

Add tests only for behavior in scope. Include successful, boundary and failure
cases that correspond to real requirements. Reproduce a reported regression
with a failing test when practical, then verify that the fix passes it.
Do not extract artificial helpers only to obtain coverage; test the nearest
public contract or use an integration test for framework-owned behavior.

## Reliable tests

- Prefer deterministic inputs and isolated fixtures. Avoid live accounts,
  network dependencies, real clocks and randomness where controllable.
- Assert outcomes, not internal implementation details or incidental markup.
  Mock external boundaries, not the logic under test.
- Cover affected consumers of shared changes; reuse existing test helpers.
- Keep test names descriptive and independent; avoid order dependence,
  arbitrary sleeps, and excessive fixture duplication.
- Do not delete, skip, weaken or rewrite failing tests to make CI pass.
  Update expectations only to reflect an explicitly intended contract change.
  Investigate unrelated failures and report them separately.

Use the project's established commands. Examples of possible existing stacks
are Vitest/Jest for web, Swift Testing/XCTest for iOS, JUnit for Android,
and flutter_test for Flutter. Check current project configuration rather than
assuming availability or installing packages.

Run the focused tests for Quick work; Standard adds relevant new/updated unit
tests for changed behavior and runs affected suites; Deep also runs the
existing broader regression suite where feasible. If no test infrastructure
exists, reuse the platform's built-in tools where practical or propose a
minimal setup for substantial work. Record what ran and what could not run;
never claim coverage from unexecuted tests.
