# Code Review Report

**Story:** TS-60 - Backend Development: Create a project (re-review, round 2)
**Branch:** feature/ts-60-ts-60  |  **Base:** origin/master @ d009ddf
**Reviewed at:** 2026-11-30 11:55 +0530

## Summary
This is the round-2 re-review after rework commit `0476f38`. The round-1 blocking finding (F-03, High: `Project.create` had 5 parameters) is resolved, as are F-04, F-05 and F-06. Two Medium findings stay open and are tracked as follow-ups outside this change: F-01 (event published before commit, a pattern shared with the tasks context) and F-02 (no Postgres migration or RLS test). The rework adds no new Critical or High issues. There are 0 Critical and 0 High findings, so the verdict is APPROVE.

**Earlier findings (round 1):**
| ID | Severity | Status |
|---|---|---|
| F-03 | High | Resolved: `project.py:47` now takes 4 parameters |
| F-04 | Low | Resolved: `StringConstraints(strip_whitespace=True, ...)` in `serializers.py` |
| F-05 | Low | Resolved: `ck_projects_name_not_blank` in both the ORM model and the migration |
| F-06 | Low | Resolved: `ck_projects_status` in both the ORM model and the migration |
| F-01 | Medium | Not resolved: a cross-context follow-up ticket is proposed |
| F-02 | Medium | Not resolved: needs a Postgres CI job (infrastructure) |
| F-07 | Low | Not resolved: needs a product decision |

## Diff Statistics
- Files changed: 49 (cumulative vs master); the rework commit changed 9 files
- Insertions: 1182 | Deletions: 4
- Review scope: the full branch, focusing on the `be3564c..0476f38` rework (constraints, request model, factory signature, 4 tests)

## Critical Issues
None.

## Security Issues
None.

### Security Checklist
| Check | Status | Location |
|---|---|---|
| No hardcoded secrets | ✅ | whole diff |
| All user inputs validated before use | ✅ | src/todo_app/presentation/api/v1/projects/serializers.py:18 |
| Auth enforced on new endpoints | ✅ | src/todo_app/presentation/api/v1/projects/routers.py:19 |
| No sensitive data in logs | ✅ | src/todo_app/contexts/projects/application/commands/create_project.py:58 |
| No known-vulnerable deps added | ✅ | no dependency changes |

## Architecture Issues
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Low | migrations/versions/20261130000000_projects.sql:18 | Postgres `trim()` removes only spaces, while the domain and Pydantic strip all whitespace. A name made only of tabs or newlines would pass the DB CHECK if it ever bypassed the app layers. | Optional: use `CHECK ("name" ~ '\S')`. App-level validation already rejects such names. |

### Migration Safety
| File | Reversible | Index Impact | Data Risk |
|---|---|---|---|
| migrations/versions/20261130000000_projects.sql | Yes (new table only) | Two indexes on a new, empty table | None. The file was edited before it was ever applied, and `atlas.sum` was recomputed |

## Resilience & Performance Issues
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Medium | src/todo_app/contexts/projects/application/commands/create_project.py:57 | (F-01, carried over) `ProjectCreated` is published before the UoW commits. The same pattern exists in tasks. | Publish after commit, or use an outbox, in a cross-context follow-up. |

### External Calls Audit
| Location | Call Type | Timeout | Retry | Fallback |
|---|---|---|---|---|
| src/todo_app/contexts/projects/infrastructure/db/repositories/sqlalchemy_project_repository.py:16 | DB insert + flush | - (engine defaults) | - | UoW rollback, 5xx |

## Documentation Gaps
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Low | src/todo_app/presentation/api/v1/projects/serializers.py:28 | (F-07, carried over) The response returns more fields than the ticket example shows. | Needs a product decision on the contract. |

### Missing Docstrings
| File | Symbol | Type | Public |
|---|---|---|---|
| None. | - | - | - |

## Testing & Type Safety
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Medium | migrations/versions/20261130000000_projects.sql:7 | (F-02, carried over) No test runs the migration or the RLS policy on Postgres. | Add a Postgres CI job (`task atlas:migrate`) and extend the RLS test. |

### Coverage Gaps
| Location | Code Path | Test Needed | Priority |
|---|---|---|---|
| migrations/versions/20261130000000_projects.sql:18 | CHECK constraints on Postgres | Postgres constraint and RLS test | Medium |

### AC Coverage
| AC | Criterion | Test Exists | Status |
|---|---|---|---|
| AC-01 | Admin -> 201, status active | `test_post_when_admin_returns201_with_active_project` | ✅ Covered |
| AC-02 | Non-admin -> 403, nothing created | `test_post_when_not_admin_returns403_and_creates_nothing` | ✅ Covered |
| AC-03 | Empty name -> 422, nothing created | `test_post_when_name_empty_or_missing_returns422_and_creates_nothing`, `test_create_project_request_when_name_empty_or_too_long_raises_validation_error` | ✅ Covered |
| Error path | DB failure -> 5xx, no partial record | `test_post_when_db_fails_during_insert_returns5xx_without_partial_record` | ✅ Covered (flush-time) |

## Positive Patterns
1. The rework fixed the cause instead of hiding the symptom. The unused `project_id` parameter was removed (src/todo_app/contexts/projects/domain/entities/project.py:47); the limit was not argued away.
2. The DB constraints are named and mirrored in the ORM model (src/todo_app/contexts/projects/infrastructure/db/models/project_model.py:10), and a DB-level test proves them (tests/integration/test_project_repository.py:39).
3. A boundary test was added for a padded 200-character name (tests/unit/presentation/test_projects_router.py:69).

## Verdict

**Decision:** APPROVE

Rule applied: Step 4 verdict rule, "none" branch. There are no Critical and no High findings, and Medium and Low findings never change the verdict.

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 0 |
| Medium | 2 |
| Low | 2 |
| **Total** | 4 |

**Blocking Issues:** None
