# Unit Test Summary — TS-60

**Story:** TS-60 — Backend Development: Create a project (parent story TS-48)
**Branch:** `feature/ts-60-ts-60`
**Generated:** 2026-11-30 11:27 +0530
**Command:** `pytest --cov` (repo defaults: `-n 4 --dist loadscope`, randomized order), Python 3.14.0, SQLite (aiosqlite) test database

## Test files added for TS-60

| File | Tests | Result | ACs covered |
|---|---|---|---|
| `tests/unit/projects/test_project_entity.py` | 10 | 10 passed | AC-01, AC-03 |
| `tests/unit/projects/test_use_cases.py` | 3 | 3 passed | AC-01, AC-03, error path |
| `tests/unit/presentation/test_projects_router.py` | 9 | 9 passed | AC-01, AC-03 |
| `tests/integration/test_project_repository.py` | 5 | 5 passed | AC-01, error path, DB constraints |
| `tests/integration/test_projects_api.py` | 8 | 8 passed | AC-01, AC-02, AC-03, error path |

Existing tests extended: `tests/unit/test_container_wiring.py` (projects command resolves), `tests/unit/presentation/test_app_builder.py` (`/api/v1/projects` mounted).

## Key HTTP-level tests (`tests/integration/test_projects_api.py`)

| Test | AC | Asserts |
|---|---|---|
| `test_post_when_admin_returns201_with_active_project` | AC-01 | 201, `status=active`, UUID id, 1 row persisted |
| `test_post_when_not_admin_returns403_and_creates_nothing[member]` / `[""]` | AC-02 | 403, 0 rows |
| `test_post_when_name_empty_or_missing_returns422_and_creates_nothing` (`""`, `"   "`, missing) | AC-03 | 422, 0 rows |
| `test_post_when_unauthenticated_returns401` | — | 401, 0 rows |
| `test_post_when_db_fails_during_insert_returns5xx_without_partial_record` | Error path | 5xx, 0 rows (row flushed then rolled back) |

## Totals

| Metric | Value |
|---|---|
| TS-60 tests | 35 passed, 0 failed (rework round 1: +4) |
| Full suite | 185 passed, 2 skipped (pre-existing Postgres-only RLS tests), 0 failed |
| Coverage (whole project, branch) | 97.50% (gate: 97%) — every new `contexts/projects` and `v1/projects` module at 100% |
| Lint | `ruff check src tests`: all checks passed |
| Architecture | `lint-imports`: 8 contracts kept, 0 broken (incl. new "Projects context layering") |

## SAST

- **SonarQube:** Not run — `sonar.space` is not configured for this repository.
- **Bandit** (substitute SAST, `bandit -r src/todo_app/contexts/projects src/todo_app/presentation/api/v1/projects`): No issues identified (High 0 / Medium 0 / Low 0, 361 LOC).
