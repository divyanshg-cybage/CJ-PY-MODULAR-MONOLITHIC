---
description: Reverse engineering module - reconstruct an existing application (repo + supporting docs) into approved BLD / HLD documentation, with HITL gates
argument-hint: "--repo <path|git URL> [--supporting \"<a;b>\"] [--ticket <ID|URL>] | --db [profile] [--db-schema S] [--db-snapshot F] | --repo <x> --db [profile] | approve <ID> | reject <ID> --note \"...\" | context-approve <ID> | context-reject <ID> | status [<ID>] | index | resume <ID> | memory"
allowed-tools: Bash(python:*), Bash(python3:*), Bash(py:*), Read, Write, Edit, Glob, Grep
---

# /reverse-engineering

Drive the independent **reverse-engineering** module of the AIDLC_LTSA framework.
It has its own sessions (`<TICKET>-RE-<UUID>`), executions (`EXEC-RE-YYYYMMDD-NNN`) and gates; it is
**not** a step of `/requirement-engineering`.

User arguments: `$ARGUMENTS`

## 1. Run the orchestrator

The framework (this module, the other module and `global-configuration/`) lives in ONE location shared
by every project - a folder or a git repository - configured with `/aidlc-framework set <folder | git URL>`,
the plugin option `framework_source`, or `AIDLC_LTSA_FRAMEWORK`. The launcher's first lines print it:
`plugin: framework=<FRAMEWORK>`. **Every module path below is relative to that `<FRAMEWORK>` folder.**
If it reports that no framework is configured, show the error and point the user to `/aidlc-framework`.

Run exactly this (one Bash call), passing the user's arguments through unchanged and quoting each value
(keep the single quotes around the `${user_config...}` values):

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/orch.py" --framework '${user_config.framework_source}' --ref '${user_config.framework_ref}' reverse-engineering $ARGUMENTS
```

The launcher pins `--workflow reverse-engineering --project-root <framework>/reverse-engineering` and maps
user input to the orchestrator:

| User input | Orchestrator call |
|---|---|
| *(no arguments)* | `list` - present the menu |
| `--repo <path\|URL> [--supporting "<a;b>"] [--ticket ...] [--jira/--azure-devops/--archiva/--confluence/--folder ...]` | `--all --repo ...` (one agent: `rea`) |
| `--db [profile] [--db-name N] [--db-schema S] [--db-include P] [--db-exclude P] [--db-snapshot F]` | `--all --db ...` (database agent `rdba`, read-only) |
| `--env E` / `--profile P` / `--db-type T` | `--all --env E --profile P --db-type T` (only the options given; they imply `--db`; prod needs an explicit `--env prod`) |
| `--repo <x> --db [profile]` | `--all --repo <x> --db ...` (both agents, two gates) |
| `approve <ID>` / `reject <ID> --note "..."` | same |
| `context-approve <ID>` / `context-reject <ID>` | same |
| `status [<ID>]` / `index` / `resume <ID>` / `memory` / `secrets-check` | same |

Never add `--workflow` or `--project-root` yourself. Relative paths in the user's arguments are resolved from the current working directory (the user's project).
Pass local paths (`--repo`, `--supporting`, `--folder`) as absolute paths.

## 2. Act on the result

* **Exit 0** - report the outcome. Always echo the **session id** and the **agent execution id**.
* **Exit 10 `PENDING_TASK_APPROVAL`** - STOP. The run's task in Jira / Azure DevOps is not active
  (Approved, Closed, ... or none exists). Show the gate as printed and ask the human whether a NEW task
  should be created: run `task-create <ID>` (yes) or `task-decline <ID>` (no - run stopped) only on the
  explicit answer; `task-check <ID>` after the human re-opened the task. Never pass `--create-task`
  unless the human asked for it.
* **Exit 9 `PENDING_CONTEXT_DECISION`** - STOP. Show the discovered historical context exactly as
  printed and ask the human whether to reuse it. Run `context-approve <ID>` / `context-reject <ID>` only
  on the human's explicit answer. Never pass `--reuse-context` unless the human asked for it.
* **Exit 6 `PENDING_APPROVAL`** - perform the **semantic pass** of the waiting agent (`rdba`: `<FRAMEWORK>/reverse-engineering/agents/reverse-engineering-db/skill.md`, never connect to the database yourself; `rea`:) read
  `<FRAMEWORK>/reverse-engineering/agents/reverse-engineering-repo/skill.md` (Method + "Documentation levels") and
  `context.md` of the run, write ONLY inside
  `<FRAMEWORK>/reverse-engineering/output/reverse-engineering/<session id>/reverse-engineering/artifacts/`, re-run
  that agent's `scripts/evaluate.py`, report the score, then STOP and wait for the human to type
  `/reverse-engineering approve <ID>` (or `reject <ID> --note "..."`).
* **Any other non-zero exit** - show the `ERROR:` lines verbatim (they carry the remediation) and stop.

After approval, tell the user the next step is
`/requirement-engineering prd --reverse-engineering <RE session id | latest>`
(or `--all --reverse-engineering ...`).

## Hard rules

1. Never edit anything under `output/` except the semantic-pass artifacts folder above; never edit
   `state/requests.yaml`.
2. Never open, echo or summarise `config.yaml`; never print credential variables
   (`JIRA_API_TOKEN`, `AZURE_DEVOPS_PAT`, `GITHUB_TOKEN`, ...) or `.env` files.
3. Never approve, reject or decide context reuse on the human's behalf.
4. Do not fabricate requirements, APIs, architecture or test results - document only what the
   repository and sources evidence.
5. The full dispatch table and rules live in `<FRAMEWORK>/reverse-engineering/skill.md`; read it when in doubt.
