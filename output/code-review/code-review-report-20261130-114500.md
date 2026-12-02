# Code Review Report

**Story:** TS-60 - Backend Development: Create a project
**Branch:** feature/ts-60-ts-60  |  **Base:** origin/master @ d009ddf
**Reviewed at:** 2026-11-30 11:45 +0530

## Summary
The change adds a new `projects` bounded context and `POST /api/v1/projects` endpoint. It follows the existing `tasks` context pattern and implements all three acceptance criteria plus the DB-failure error path, each with a test that would fail if the behavior broke. There are 0 Critical and 1 High finding, so the verdict is REQUEST CHANGES. The High finding is that `Project.create` takes 5 parameters, which violates the STD-001 CQ-01 limit of 4; in strict mode a violation is reported at no lower than the standard's own severity, which is High. Of the other findings, 2 are Medium (the event is published before the commit; the migration and RLS are not tested on Postgres) and 4 are Low.
All five domains were analysed (one independent reviewer sub-agent plus the main reviewer). No files were skipped: the diff is 49 files and about 1,140 lines including generated reports. Source and tests were read in full by the large-diff order.

## Diff Statistics
- Files changed: 49 (47 in the implementation commit, 2 report files)
- Insertions: 1140 | Deletions: 4
- Review scope: new `contexts/projects` (domain, application, infrastructure, DI), `v1/projects` router and serializers, wiring (root container, app, ORM registry), Atlas migration with RLS, import-linter contracts, 31 new tests

## Critical Issues
None.

## Security Issues
None.

### Security Checklist
| Check | Status | Location |
|---|---|---|
| No hardcoded secrets | ✅ | whole diff |
| All user inputs validated before use | ✅ | src/todo_app/presentation/api/v1/projects/serializers.py:14, src/todo_app/contexts/projects/domain/entities/project.py:38 |
| Auth enforced on new endpoints | ✅ | src/todo_app/presentation/api/v1/projects/routers.py:19 (`require_role(ADMIN_ROLE)`) |
| No sensitive data in logs | ✅ | src/todo_app/contexts/projects/application/commands/create_project.py:58 (ids only) |
| No known-vulnerable deps added | ✅ | no dependency changes |

## Architecture Issues
| Severity | Location | Problem | Fix |
|---|---|---|---|
| High | src/todo_app/contexts/projects/domain/entities/project.py:47 | `Project.create` takes 5 parameters. STD-001 CQ-01 allows at most 4. Elevated from Medium: strict mode reports a standard violation at the standard's own severity (High). No caller passes `project_id`. | Drop the unused `project_id` parameter. |
| Low | src/todo_app/presentation/api/v1/projects/serializers.py:14 | `max_length` is checked before trimming, but the domain trims first. A 200-character name with surrounding spaces gets a 422 that the domain would have accepted. | Strip whitespace in the request model, or leave the max length check to the domain. |
| Low | src/todo_app/contexts/projects/infrastructure/db/models/project_model.py:10 | The ORM model does not declare the SQL `CHECK (btrim(name) <> '')`, so the test schema differs from the migration. | Add a `CheckConstraint` in `__table_args__`, or document the drift. |

### Migration Safety
| File | Reversible | Index Impact | Data Risk |
|---|---|---|---|
| migrations/versions/20261130000000_projects.sql | Yes (new table only; drop table reverses it) | Two new indexes on a new, empty table | None: no existing data touched; RLS FORCEd like the other tables |

## Resilience & Performance Issues
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Medium | src/todo_app/contexts/projects/application/commands/create_project.py:57 | `ProjectCreated` is published and `project.created` is logged inside the UoW, before `Database.session` commits (session.py:39). If the commit fails, the client gets a 5xx but the event has already been dispatched. The same pattern already exists in tasks `create_task.py:43`. | Publish after the UoW commits (collect events and publish once `uow.begin()` exits, or use an outbox). Apply to tasks too. See also: tests/integration/test_projects_api.py (no commit-time failure test). |
| Low | migrations/versions/20261130000000_projects.sql:12 | `status` has no CHECK constraint. An unknown value would make `ProjectStatus.parse` raise on read. | Add `CHECK (status IN ('active'))` and extend it with the enum. |

### External Calls Audit
| Location | Call Type | Timeout | Retry | Fallback |
|---|---|---|---|---|
| src/todo_app/contexts/projects/infrastructure/db/repositories/sqlalchemy_project_repository.py:16 | DB insert + flush (SQLAlchemy async) | - (engine defaults; pool_pre_ping) | - | UoW rollback, 5xx |

## Documentation Gaps
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Low | src/todo_app/presentation/api/v1/projects/serializers.py:23 | The response also returns `tenant_id` and `description`, which the ticket example (`{id, name, status}`) does not show. The extra fields are harmless but the contract differs from the documented one. | Confirm the contract with the story owner, or document the extra fields. |

### Missing Docstrings
| File | Symbol | Type | Public |
|---|---|---|---|
| None. | - | - | - |

## Testing & Type Safety
| Severity | Location | Problem | Fix |
|---|---|---|---|
| Medium | migrations/versions/20261130000000_projects.sql:7 | No test runs the migration SQL, the CHECK constraint, `gen_random_uuid()` or the projects RLS policy. The test schema comes from `metadata.create_all` on SQLite (tests/support/containers.py:26). | Apply the Atlas migrations in a Postgres CI job and add `projects` to the RLS isolation test. |

### Coverage Gaps
| Location | Code Path | Test Needed | Priority |
|---|---|---|---|
| src/todo_app/contexts/shared/infrastructure/db/session.py:39 | Failure during commit (not flush) | Commit-time failure: 5xx, no row, no event | Medium |
| migrations/versions/20261130000000_projects.sql:23 | RLS tenant isolation on `projects` | Postgres RLS isolation test | Medium |

### AC Coverage
| AC | Criterion | Test Exists | Status |
|---|---|---|---|
| AC-01 | Admin submits name + description -> 201, status active | `test_post_when_admin_returns201_with_active_project`, `test_execute_when_valid_input_persists_active_project_and_publishes` | ✅ Covered |
| AC-02 | Non-admin -> 403, no project created | `test_post_when_not_admin_returns403_and_creates_nothing[member]`, `[""]` | ✅ Covered |
| AC-03 | Empty name -> 422, no project created | `test_post_when_name_empty_or_missing_returns422_and_creates_nothing` (`""`, `"   "`, missing) | ✅ Covered |
| Error path | DB failure on insert -> 5xx, no partial record | `test_post_when_db_fails_during_insert_returns5xx_without_partial_record`, `test_failure_after_insert_rolls_back_without_partial_record` | ✅ Covered (flush-time; commit-time and Postgres not covered) |

## Positive Patterns
1. Validation is layered. The API edge rejects bad input (src/todo_app/presentation/api/v1/projects/serializers.py:14), the domain guards blank names (src/todo_app/contexts/projects/domain/entities/project.py:38), and the database has a CHECK (migrations/versions/20261130000000_projects.sql:10). Each layer stops an empty name on its own.
2. The rollback test is honest. The real `add` and `flush` run before the failure is injected, and `raise_app_exceptions=False` lets the test assert the real 5xx (tests/integration/test_projects_api.py).
3. Context isolation is kept. The creator is stored as an opaque UUID (src/todo_app/contexts/projects/domain/entities/project.py:30), and the import-linter contracts now cover the new context (pyproject.toml).

## Verdict

**Decision:** REQUEST CHANGES

Rule applied: Step 4 verdict rule, "High" branch. There are no Critical findings and one High finding.

| Severity | Count |
|---|---|
| Critical | 0 |
| High | 1 |
| Medium | 2 |
| Low | 4 |
| **Total** | 7 |

**Blocking Issues:** src/todo_app/contexts/projects/domain/entities/project.py:47 - `Project.create` has 5 parameters, over the STD-001 CQ-01 limit of 4
