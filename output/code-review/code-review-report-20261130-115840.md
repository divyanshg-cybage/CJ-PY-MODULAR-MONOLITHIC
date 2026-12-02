# Code Review Report

**Story:** TS-144 — PATCH /api/v1/tasks/{task_id} cannot clear a task's due date (Bug, 4 ACs)
**Branch:** bugfix/ts-144-ts-144  |  **Base:** origin/master @ d009ddf
**Reviewed at:** 2026-11-30 11:58 +0530

## Summary
A small, correct fix: an explicit `"due_date": null` now goes from the serializer (`model_fields_set`) through `UpdateTaskInput.clear_due_date` into `Task.update_details`, which clears the date. Layers and contracts are respected and nothing else calls the changed code. 0 Critical, 2 High, 0 Medium, 2 Low. The High findings are AC4's missing handler-level tests and the CS-09 docstring rule (a mandatory P1 under strict mode) on the changed public methods. Verdict: **REQUEST CHANGES**. The fix itself is sound, and all findings are small test and documentation additions.
Out of scope: generated reports under `output/fix-defect/` (4 files) were not reviewed as code.

## Diff Statistics
- Files changed: 12 (8 code/test, 4 generated reports)
- Insertions: 376 | Deletions: 3 (code and tests: 105 insertions, 3 deletions)
- Review scope: tasks context `update_details` / `UpdateTaskInput` / `UpdateTaskCommand` / `UpdateTaskRequest.to_input`, plus 10 unit tests

## Critical Issues
None.

## Security Issues
None.

### Security Checklist
| Check | Status | Location |
|---|---|---|
| No hardcoded secrets | ✅ | - |
| All user inputs validated before use | ✅ | serializers.py:35 (Pydantic `date \| None`); task.py:88 (set and clear together rejected) |
| Auth enforced on new endpoints | ✅ | No new endpoint; existing PATCH handler and request context unchanged |
| No sensitive data in logs | ✅ | update_task.py: only the existing `task_id` log line |
| No known-vulnerable deps added | ✅ | No dependency changes |

## Architecture Issues
None.

## Resilience & Performance Issues
None.

### External Calls Audit
| Location | Call Type | Timeout | Retry | Fallback |
|---|---|---|---|---|
| - | None added | - | - | - |

## Documentation Gaps
| Severity | Location | Problem | Fix |
|---|---|---|---|
| High | src/todo_app/contexts/tasks/domain/entities/task.py:80 | The public `update_details` gained `clear_due_date` and a new `DomainValidationError`, but has no docstring. This violates CS-09 (STD-008, P1: every public method MUST document its parameters and raised errors); `UpdateTaskRequest.to_input` (serializers.py:33) has the same gap. Elevated from Low by the strict standard rule | Add docstrings to both methods (None = unchanged, `clear_due_date`, raises `DomainValidationError`; omitted vs null) |

### Missing Docstrings
| File | Symbol | Type | Public |
|---|---|---|---|
| src/todo_app/contexts/tasks/domain/entities/task.py | `Task.update_details` | method | yes |
| src/todo_app/presentation/api/v1/tasks/serializers.py | `UpdateTaskRequest.to_input` | method | yes (inline comment only) |

## Testing & Type Safety
| Severity | Location | Problem | Fix |
|---|---|---|---|
| High | tests/unit/presentation/test_routers.py:131 | AC4 asks for handler-level tests of all three cases; only explicit null is covered at handler level (STD-005). Elevated from Medium: an unmet part of an AC, and when unsure pick the higher | Add router tests for the omitted key and a valid date |
| Low | tests/unit/presentation/test_routers.py:141 | `assert resp.due_date is None` always passes because the fake returns `due_date=None` (line 135) | Drop it or label it as a response-mapping check |
| Low | tests/unit/tasks/test_use_cases.py:96 | AC2 (omitted key keeps the date) is not tested at use-case level | Add an `UpdateTaskInput(title="x")` test and assert the stored date is unchanged |

### Coverage Gaps
| Location | Code Path | Test Needed | Priority |
|---|---|---|---|
| presentation/api/v1/tasks/routers.py `update_task` | omitted key / valid date through the handler | router tests (see High finding) | High |
| application/commands/update_task.py | key omitted, existing date kept | use-case test | Low |
| infrastructure (TaskMapper.apply → DB) | cleared date stored as NULL | optional integration test (mapper assigns unconditionally, task_mapper.py:38) | Low |
| serializers.py:35 | `{"due_date": null, "title": "x"}` | combined clear + rename | Low |

### AC Coverage
| AC | Criterion | Test Exists | Status |
|---|---|---|---|
| AC1 | `{"due_date": null}` clears the date | test_task_entity `..._clear_due_date_removes_it`; test_use_cases `..._clear_due_date_persists_none`; test_serializers `..._explicit_null_due_date_clears_it`; test_routers `..._explicit_null_due_date_sends_clear_flag` | Met |
| AC2 | Omitted key leaves the date unchanged | test_task_entity `..._without_due_date_keeps_existing`; test_serializers `..._omitted_due_date_does_not_clear` | Met |
| AC3 | Valid date updates it | test_use_cases `..._new_due_date_replaces_old`; test_serializers `..._due_date_value_sets_it`; existing `test_update_details` | Met |
| AC4 | Domain/use-case and handler tests cover all three | domain 3/3, use case 2/3, handler 1/3 | Partial |

## Positive Patterns
1. src/todo_app/presentation/api/v1/tasks/serializers.py:35 uses `model_fields_set` to tell an omitted key from an explicit null, and keeps that HTTP concern in the presentation layer.
2. src/todo_app/contexts/tasks/domain/entities/task.py:88 has the aggregate reject the contradictory set-and-clear input; test_task_entity.py checks that the state is unchanged after rejection.
3. tests/unit/tasks/test_use_cases.py:84 re-reads the task from the repository fake, not just the returned DTO, which proves the cleared date is persisted.

## Verdict

**Decision:** REQUEST CHANGES

Rule applied: Step 4 verdict rule, "High" branch. No Critical findings and 2 High, so REQUEST CHANGES. Under the strict standards mode, a High violation of a primary standard (STD-005, STD-008) can never end in an approving verdict.

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 2 |
| Medium | 0 |
| Low | 2 |
| **Total** | 4 |

**Blocking Issues:**
- tests/unit/presentation/test_routers.py:131 - AC4 handler-level tests missing for the omitted key and a valid date
- src/todo_app/contexts/tasks/domain/entities/task.py:80 - changed public method has no docstring (CS-09 P1); same for serializers.py:33 `to_input`
