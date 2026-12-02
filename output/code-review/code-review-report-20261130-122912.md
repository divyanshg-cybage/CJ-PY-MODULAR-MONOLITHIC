# Code Review Report

**Story:** TS-144 — PATCH /api/v1/tasks/{task_id} cannot clear a task's due date (Bug, 4 ACs) — re-review round 3
**Branch:** bugfix/ts-144-ts-144  |  **Base:** origin/master @ d009ddf (round-3 delta db85998..f1e42b8)
**Reviewed at:** 2026-11-30 12:29 +0530

## Summary
Both round-2 findings (N-1 High, N-2 Low) are resolved by `f1e42b8`. A full-branch sweep found that all three modified public methods now meet CS-09 DOC-02, and AC1–AC4 are met at every level. One Medium remains: CS-09 DOC-01 file headers, a repo-wide gap that predates TS-144. The human scoped it out of this defect fix. 0 Critical, 0 High, so the verdict is **APPROVE**.

## Diff Statistics
- Files changed (round-3 delta, src + tests): 2
- Insertions: 16 | Deletions: 0 (docstrings only)
- Review scope: docstring on `UpdateTaskCommand.execute`; one line in `UpdateTaskRequest.to_input`; full branch re-checked

## Critical Issues
None.

## Security Issues
None.

### Security Checklist
| Check | Status | Location |
|---|---|---|
| No hardcoded secrets | ✅ | - |
| All user inputs validated before use | ✅ | serializers.py (Pydantic), task.py (set + clear rejected) |
| Auth enforced on new endpoints | ✅ | no new endpoint |
| No sensitive data in logs | ✅ | only the existing `task_id` log |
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
| Medium | src/todo_app/contexts/tasks/application/commands/update_task.py:1 | CS-09 DOC-01: none of the 4 changed source files has a structured file header (a repo-wide gap that predates TS-144). Scoped out of this defect fix by the human's decision | Track as a separate repo-wide documentation task |

### Missing Docstrings
None.

## Testing & Type Safety
None.

### Coverage Gaps
| Location | Code Path | Test Needed | Priority |
|---|---|---|---|
| TaskMapper.apply → DB | cleared date stored as NULL | optional integration test | Low |
| serializers.py / task.py | clear the due date and rename in one request | optional combined test | Low |

### AC Coverage
| AC | Criterion | Test Exists | Status |
|---|---|---|---|
| AC1 | explicit null clears | entity, use case, serializer, router | Met |
| AC2 | omitted key keeps the date | entity, use case, serializer, router | Met |
| AC3 | valid date updates | entity, use case, serializer, router | Met |
| AC4 | tests at all levels | all three cases at every level | Met |

### Earlier findings re-check
| ID | Status | Evidence |
|---|---|---|
| F-01..F-04 (round 1) | Resolved | confirmed in round 2 |
| N-1 (High) | Resolved | update_task.py:21-35 docstring (summary, Args, Returns, Raises) meets CS-09 lines 29-41 |
| N-2 (Low) | Resolved | serializers.py:38 |

## Positive Patterns
1. The documentation is consistent from end to end: serializers.py:34 (omitted vs null), update_task.py:21 (partial update and clear flag), task.py:88 (rule and errors). TS-144 can be followed from HTTP to domain.
2. tests/unit/presentation/test_routers.py:145 builds handler payloads with `model_validate_json`, so key presence is tested the way a real request sets it.

## Verdict

**Decision:** APPROVE

Rule applied: Step 4 verdict rule. No Critical and no High findings (the "none" branch), so APPROVE. The Medium finding does not change the verdict.

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 0 |
| Medium | 1 |
| Low | 0 |
| **Total** | 1 |

**Blocking Issues:** None
