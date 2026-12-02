# Code Review Report

**Story:** TS-144 — PATCH /api/v1/tasks/{task_id} cannot clear a task's due date (Bug, 4 ACs) — re-review round 2
**Branch:** bugfix/ts-144-ts-144  |  **Base:** origin/master @ d009ddf (round-2 delta b087b15..db85998)
**Reviewed at:** 2026-11-30 12:11 +0530

## Summary
All four round-1 findings (F-01 to F-04) are resolved by commit `db85998`, and AC1–AC4 are now met at entity, use-case, serializer and handler level. One new High remains, N-1: `UpdateTaskCommand.execute` was modified by this branch but has no docstring. That breaks the same CS-09 P1 rule applied to F-04 in round 1; round 1 missed it. There is also 1 Low (N-2). Verdict: **REQUEST CHANGES**. A single docstring resolves N-1.

## Diff Statistics
- Files changed (round-2 delta, src + tests): 4
- Insertions: 64 | Deletions: 8 (docstrings and tests only; no logic change)
- Review scope: docstrings on `Task.update_details` and `UpdateTaskRequest.to_input`; 2 router tests, 1 use-case test, 1 assertion removed; full branch re-checked

## Critical Issues
None.

## Security Issues
None.

### Security Checklist
| Check | Status | Location |
|---|---|---|
| No hardcoded secrets | ✅ | - |
| All user inputs validated before use | ✅ | unchanged from round 1 (serializers.py, task.py) |
| Auth enforced on new endpoints | ✅ | no new endpoint |
| No sensitive data in logs | ✅ | no logging change |
| No known-vulnerable deps added | ✅ | no dependency change |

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
| High | src/todo_app/contexts/tasks/application/commands/update_task.py:20 | `UpdateTaskCommand.execute` (body modified by this branch) has no docstring. That breaks CS-09 (STD-008, P1), the same rule as F-04; round 1 missed it | Add a docstring: summary, `task_id` / `data` semantics, return value, `Raises: TaskNotFoundError, EmptyTaskTitleError, DomainValidationError` |
| Low | src/todo_app/presentation/api/v1/tasks/serializers.py:34 | The docstring does not say that an explicit null for title or description is treated as omitted (this behaviour predates the branch) | Add one line noting it |

### Missing Docstrings
| File | Symbol | Type | Public |
|---|---|---|---|
| src/todo_app/contexts/tasks/application/commands/update_task.py | `UpdateTaskCommand.execute` | method | yes |

## Testing & Type Safety
None.

### Coverage Gaps
| Location | Code Path | Test Needed | Priority |
|---|---|---|---|
| infrastructure (TaskMapper.apply → DB) | cleared date stored as NULL | optional integration test (mapper assigns unconditionally) | Low |
| serializers.py / task.py | clear the due date and rename in one request | optional combined test | Low |

### AC Coverage
| AC | Criterion | Test Exists | Status |
|---|---|---|---|
| AC1 | explicit null clears | entity, use case, serializer, router (`test_update_task_explicit_null_due_date_sends_clear_flag`) | Met |
| AC2 | omitted key keeps the date | entity, use case (`test_update_task_without_due_date_keeps_stored_date`), serializer, router (`test_update_task_omitted_due_date_sends_no_change`) | Met |
| AC3 | valid date updates | entity, use case, serializer, router (`test_update_task_due_date_value_is_sent`) | Met |
| AC4 | tests at all levels | all three cases at every level | Met |

### Round-1 findings re-check
| ID | Status | Evidence |
|---|---|---|
| F-01 (High) | Resolved | test_routers.py:145-166, two new handler tests |
| F-02 (Low) | Resolved | test_routers.py:139, tautological assertion removed |
| F-03 (Low) | Resolved | test_use_cases.py:106-114 |
| F-04 (High) | Resolved | task.py:88-100 and serializers.py:34-41 docstrings meet CS-09 lines 29-41 |

## Positive Patterns
1. tests/unit/presentation/test_routers.py:145 builds the handler payloads with `UpdateTaskRequest.model_validate_json`, so `model_fields_set` is tested the way a real request sets it.
2. src/todo_app/contexts/tasks/domain/entities/task.py:88 has a docstring that records the partial-update rule, the clear flag and every error raised.

## Verdict

**Decision:** REQUEST CHANGES

Rule applied: Step 4 verdict rule, "High" branch. No Critical findings and 1 High, so REQUEST CHANGES.

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 1 |
| Medium | 0 |
| Low | 1 |
| **Total** | 2 |

**Blocking Issues:**
- src/todo_app/contexts/tasks/application/commands/update_task.py:20 - modified public method `execute` has no docstring (CS-09 P1)
