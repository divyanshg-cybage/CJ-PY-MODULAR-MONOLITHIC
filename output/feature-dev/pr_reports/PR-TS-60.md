# PR Report — TS-60

**Date:** 2026-11-30
**Branch:** feature/ts-60-ts-60
**PR URL:** Not raised yet — in the AIDLC feature flow the PR is raised after the code-review step, on the human's go-ahead
**Jira Story:** TS-60 — Backend Development: Create a project (Subtask of Story TS-48)
**Jira URL:** https://jira-team-1321.atlassian.net/browse/TS-60

---

## Story Summary
Implement `POST /api/v1/projects` end to end so a company admin can create a project with a name and description (parent story TS-48: "As a company admin, I want to create a project with a name and description, so that I can organize work by department or initiative.").

## Confluence Documentation Referenced
Search found two related pages; only their search summaries were used, the pages were not read in full:
- PRD — Team/Project Task Organization (TS-41) — PRD-PS-20261127-001
- CJ-PY-MODULAR-MONOLITHIC — High-Level Design (HLD)

## Acceptance Criteria Traceability
| AC | Criterion | File | Status |
|---|---|---|---|
| AC-01 | Admin submits name + description → project created, status active, 201 | `src/todo_app/presentation/api/v1/projects/routers.py:16-38`, `src/todo_app/contexts/projects/domain/entities/project.py` | ✅ Implemented |
| AC-02 | Non-admin request → 403, no project created | `src/todo_app/presentation/api/v1/projects/routers.py:19` (`require_role("admin")`) | ✅ Implemented |
| AC-03 | Empty name → 422, no project created | `src/todo_app/presentation/api/v1/projects/serializers.py` (`min_length=1`), `src/todo_app/contexts/projects/domain/entities/project.py` (blank-name guard) | ✅ Implemented |
| Error path | DB failure during insert → 5xx without a partial record | `src/todo_app/contexts/projects/infrastructure/db/repositories/sqlalchemy_project_repository.py` (flush inside UoW transaction; rollback on error) | ✅ Implemented |

## Implementation Details
| File | Change Type | Description |
|---|---|---|
| `src/todo_app/contexts/projects/domain/**` | New | `Project` aggregate (name trim / empty / max-200 validation, `ProjectCreated` event), `ProjectId`, `ProjectStatus` (`active`), domain exceptions, `ProjectRepository` port |
| `src/todo_app/contexts/projects/application/**` | New | `CreateProjectCommand`, `CreateProjectInput` / `ProjectOutput` DTOs |
| `src/todo_app/contexts/projects/infrastructure/**` | New | `ProjectModel` (table `projects`), `ProjectMapper`, `SqlAlchemyProjectRepository` |
| `src/todo_app/contexts/projects/container.py` | New | DI wiring for the projects context |
| `src/todo_app/presentation/api/v1/projects/**` | New | Router (`POST /api/v1/projects`, admin-only) and Pydantic request / response models |
| `src/todo_app/core/di/container.py` | Modified | Mounts `ProjectsContainer` in the root container |
| `src/todo_app/presentation/api/app.py` | Modified | Registers the projects router under `/api/v1` |
| `src/todo_app/contexts/shared/infrastructure/db/registry.py` | Modified | Registers `ProjectModel` on the shared metadata |
| `migrations/versions/20261130000000_projects.sql` | New | `projects` table, indexes, `CHECK (btrim(name) <> '')`, tenant RLS policy |
| `migrations/policies/projects_rls.sql` | New | Canonical RLS policy |
| `migrations/versions/atlas.sum` | Modified | Recomputed (algorithm verified against the existing sum) |
| `pyproject.toml` | Modified | import-linter contracts include `todo_app.contexts.projects` |

## Code Documentation Added
| File | Type | Description |
|---|---|---|
| `project.py` | Docstring + inline | `Project.create` Args/Returns/Raises/Story; inline note on the AC-03 guard |
| `create_project.py` | Docstring | `CreateProjectCommand.execute` |
| `project_status.py` | Docstring | `ProjectStatus.parse` |
| `routers.py` | Docstring | `create_project` handler |
| `sqlalchemy_project_repository.py` | Inline | Why flushing inside the UoW prevents partial records |

## Unit Tests Added
| Test Class | Test Method | AC Covered |
|---|---|---|
| `tests/integration/test_projects_api.py` | `test_post_when_admin_returns201_with_active_project` | AC-01 |
| `tests/integration/test_projects_api.py` | `test_post_when_not_admin_returns403_and_creates_nothing` (×2) | AC-02 |
| `tests/integration/test_projects_api.py` | `test_post_when_name_empty_or_missing_returns422_and_creates_nothing` (×3) | AC-03 |
| `tests/integration/test_projects_api.py` | `test_post_when_db_fails_during_insert_returns5xx_without_partial_record` | Error path |
| `tests/integration/test_projects_api.py` | `test_post_when_unauthenticated_returns401` | Auth (supporting) |
| `tests/integration/test_project_repository.py` | roundtrip, unknown id, rollback without partial record | AC-01, Error path |
| `tests/unit/projects/test_project_entity.py` | 10 tests: happy path, trim, defaults, empty/blank names, max length, status parse | AC-01, AC-03 |
| `tests/unit/projects/test_use_cases.py` | 3 tests: create + publish, empty name, repository failure | AC-01, AC-03, Error path |
| `tests/unit/presentation/test_projects_router.py` | 7 tests: handler, request/response mapping, validation | AC-01, AC-03 |

## Test Execution
| Metric | Value |
|---|---|
| Total Tests (TS-60) | 35 |
| Passed | 35 |
| Failed | 0 |
| Full suite | 185 passed, 2 skipped (pre-existing Postgres-only), 0 failed |
| Coverage | 97.50% project-wide (gate 97%); new modules 100% |
| SAST Result | Bandit: no issues; SonarQube not configured |
| Test Report | `output/feature-dev/unit_test_reports/TS-60/test-summary.md` |

## Review findings addressed (code-review round 1)
| Finding | Severity | Resolution |
|---|---|---|
| F-03 `Project.create` has 5 parameters (STD-001 CQ-01 limit 4) | High | Fixed: removed the unused `project_id` parameter |
| F-04 `max_length` checked before trimming | Low | Fixed: `StringConstraints(strip_whitespace=True, ...)`; new test for a padded 200-character name |
| F-05 ORM model lacks the CHECK constraint | Low | Fixed: named `ck_projects_name_not_blank` in both the ORM model and the migration; DB-level test added |
| F-06 `status` has no CHECK | Low | Fixed: `ck_projects_status CHECK (status IN ('active'))` in both; DB-level test added; `atlas.sum` recomputed |
| F-01 Event published before commit | Medium | Not implementable in this change: the pattern is shared with the tasks context, and fixing it means a cross-context UoW/outbox change. Proposed as a separate ticket |
| F-02 Migration and RLS not tested on Postgres | Medium | Not implementable here: no Postgres or Docker on this machine, and the test harness is SQLite-only. Needs a CI job that runs `task atlas:migrate` and the RLS tests |
| F-07 Response returns more fields than the ticket example | Low | Not implementable: needs a product decision on the API contract |

## Commits
```
91e99ab feat(TS-60): Backend Development: Create a project
be3564c docs(TS-60): add feature PR summary report [TS-60]
(rework) fix(TS-60): address code-review round 1 findings
```

## PR Details
- **Title:** feat(TS-60): Backend Development: Create a project
- **Base Branch:** master
- **Head Branch:** feature/ts-60-ts-60
- **URL:** not raised yet (after code review, with the human's approval)

## Jira Update
- Comment added: by the AIDLC orchestrator (this agent does not post to the ticket)
- Status transitioned to: handled by the orchestrator

## Next Step
The AIDLC flow continues with the code-review agent on `feature/ts-60-ts-60`, then the PR is raised and reviewed by pr-review.
