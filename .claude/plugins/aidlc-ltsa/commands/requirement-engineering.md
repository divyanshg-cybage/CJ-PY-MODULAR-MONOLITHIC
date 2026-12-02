---
description: Requirement engineering chain prd -> spec -> solution-design -> epic -> story -> task, with HITL gates; prd reads approved reverse-engineering output and/or any documents
argument-hint: "[--all | prd | spec | solution-design | epic | story | task] [--reverse-engineering <RE id|latest|folder>] [--source ...] [--ticket <ID|URL>] [--idea \"...\"] | approve <ID> | reject <ID> --note \"...\" | context-approve <ID> | context-reject <ID> | status [<ID>] | index | resume <ID> | memory"
allowed-tools: Bash(python:*), Bash(python3:*), Bash(py:*), Read, Write, Edit, Glob, Grep
---

# /requirement-engineering

Drive the **requirement-engineering** module of the AIDLC_LTSA framework:
`prda prd -> speca spec -> soldea solution-design -> epica epic -> storya story -> taska task`.
Sessions are `<TICKET>-WF-<UUID>`; every agent gets its own execution id `<session>-<code>-<n>`.
Reverse engineering is NOT part of this chain - it is `/reverse-engineering`.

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
python "${CLAUDE_PLUGIN_ROOT}/scripts/orch.py" --framework '${user_config.framework_source}' --ref '${user_config.framework_ref}' requirement-engineering $ARGUMENTS
```

The launcher pins `--workflow requirement-engineering --project-root <framework>/requirement-engineering`.

| User input | Meaning |
|---|---|
| *(no arguments)* | `list` - present the numbered agent menu |
| `--all [sources]` | whole chain, one session id, halting at every gate |
| `prd [sources]` / `spec` / `solution-design` / `epic` / `story` / `task` (or codes `prda`, `speca`, ...) | one agent |
| sources for prd | `--reverse-engineering <RE session id\|latest\|folder>` (APPROVED RE output only), `--source <file\|folder\|URL>`, `--folder`, `--confluence`, `--jira`, `--azure-devops`, `--archiva`, `--ticket <ID\|URL>`, `--idea "..."`, `--ref <path>` - all combinable and repeatable |
| `approve <ID>` / `reject <ID> --note "..."` | quality gate (session id or agent execution id) |
| `context-approve <ID>` / `context-reject <ID>` | historical-context decision |
| `status [<ID>]` / `index` / `list` / `ticket <TICKET>` / `resume <ID>` | tracking |
| `memory [--project KEY]` / `memory-sync <ID>` / `secrets-check` / `pm-tool-ack <ID> --op N --key K` | maintenance |
| extra flags | `--project KEY`, `--reuse-context yes\|no` (only if the human asked), `--update-version agent:vX.Y`, `--no-track` |

`--repo` / `--supporting` and the agent `reverse-engineering` are refused here: tell the user to run
`/reverse-engineering --repo ...`, approve it, then `prd --reverse-engineering <ID|latest>`.
Never add `--workflow` or `--project-root` yourself. Relative paths in the user's arguments are resolved from the current working directory (the user's project).
Pass local file / folder references as absolute paths.

## 2. Act on the result

* **Exit 0** - report the outcome. Always echo the **session id** and the active **agent execution id**.
* **Exit 10 `PENDING_TASK_APPROVAL`** - STOP. The run's task in Jira / Azure DevOps is not active
  (Approved, Closed, ... or none exists). Show the gate as printed and ask the human whether a NEW task
  should be created: run `task-create <ID>` (yes) or `task-decline <ID>` (no - run stopped) only on the
  explicit answer; `task-check <ID>` after the human re-opened the task. Never pass `--create-task`
  unless the human asked for it.
* **Exit 9 `PENDING_CONTEXT_DECISION`** - STOP. Show the discovered historical context exactly as
  printed and ask the human. Run `context-approve <ID>` / `context-reject <ID>` only on the human's
  explicit answer.
* **Exit 6 `PENDING_APPROVAL`** - if the waiting agent is `prd`, perform its **semantic pass**: read
  `<FRAMEWORK>/requirement-engineering/agents/plan-design/prd/skill.md` (Method) and the run's `context.md`
  (follow its Execution, Additional instructions and Historical context sections), write ONLY inside
  `<FRAMEWORK>/requirement-engineering/output/requirement-engineering/<session id>/prd/artifacts/`, re-run
  `scripts/evaluate.py`, report. For every agent: then STOP and wait for the human to type
  `/requirement-engineering approve <ID>` or `reject <ID> --note "..."`.
* **`transport=mcp`** - follow rule 8 of `<FRAMEWORK>/requirement-engineering/skill.md` (process
  `pm-tool-outbox.yaml` in id order via the named MCP tool, then `pm-tool-ack`; never edit the outbox).
* **Exit 8** - an open session already exists for the ticket: show it and ask the human how to proceed.
* **Any other non-zero exit** - show the `ERROR:` lines verbatim (they carry the remediation) and stop.

## Hard rules

1. Never edit anything under `output/` except the semantic-pass artifacts folder above; never edit
   `state/requests.yaml`.
2. Never open, echo or summarise `config.yaml`; never print credential variables
   (`JIRA_API_TOKEN`, `AZURE_DEVOPS_PAT`, `GITHUB_TOKEN`, ...) or `.env` files.
3. Never approve, reject or decide context reuse on the human's behalf.
4. Do not fabricate requirements, APIs, architecture or test results.
5. The full dispatch table and rules live in `<FRAMEWORK>/requirement-engineering/skill.md`; read it when in doubt.
