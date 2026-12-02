---
description: Feature development module - feature (Story) and defect (Bug) flows - implementation -> code review -> PR raised -> PR review -> one human approval, any ticketing tool, configuration-driven agents
argument-hint: "feature-dev --ticket <KEY|URL> [--idea \"...\"] [--ref <file>] [--input base=<branch>] | defect-fix --ticket <KEY|URL> ... | code-review --ticket <KEY> [--input repo=<path>] | pr-review --ticket <KEY> --input pr=<n|URL> | step-done <ID> | pr-raised <ID> --pr <n|URL> | ticket-summary <ID> | approve <ID> | reject <ID> --note \"...\" | resume <ID> | context-approve <ID> | context-reject <ID> | task-check <ID> | status [<ID>] | index | memory"
allowed-tools: Bash(python:*), Bash(python3:*), Bash(py:*), Bash(git:*), Bash(gh:*), Bash(glab:*), Bash(az:*), Read, Write, Edit, Glob, Grep
---

# /feature-development

Drive the independent **feature-development** module of the AIDLC_LTSA framework. It has its own
sessions (`<TICKET>-FD-<UUID>`), agent executions (`<session>-<code>-<n>`, codes `fdev`, `dfix`, `crev`,
`prev`) and executions (`EXEC-FD-YYYYMMDD-NNN`); it never shares ids with the other modules.

```
feature flow:  feature-dev -> code-review -> (PR raised) -> pr-review -> human approve     (Story ticket)
defect flow:   defect-fix  -> code-review -> (PR raised) -> pr-review -> human approve     (Bug ticket)
```

User arguments: `$ARGUMENTS`

## 1. Run the orchestrator

The framework lives in ONE location (folder or git repository) configured with `/aidlc-framework set`,
the plugin option `framework_source` or `AIDLC_LTSA_FRAMEWORK`; the launcher's first lines print it
(`plugin: framework=<FRAMEWORK>`). Every module path below is relative to `<FRAMEWORK>`.

Run exactly this (one Bash call), passing the user's arguments through unchanged and quoting each value
(keep the single quotes around the `${user_config...}` values):

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/orch.py" --framework '${user_config.framework_source}' --ref '${user_config.framework_ref}' feature-development $ARGUMENTS
```

The launcher pins `--workflow feature-development --project-root <framework>/feature-development`.
Never add `--workflow` / `--project-root` yourself, and never pass `--all` (the flows are independent -
it is refused). Pass local paths (`--ref`, `--source`, `--input repo=`) as absolute
paths. `--ticket <KEY | URL>` is mandatory for a run (Jira, Azure DevOps, GitLab, GitHub or the
configured ticketing tool).

| User input | Orchestrator call |
|---|---|
| *(no arguments)* | `list` - present the menu |
| `feature-dev --ticket <STORY>` / `defect-fix --ticket <BUG>` | same - starts the feature / defect flow |
| `code-review --ticket <KEY> [--input repo=<path>]` | same - review only |
| `pr-review --ticket <KEY> --input pr=<n\|URL>` | same - review only |
| `step-done <ID>` / `pr-raised <ID> --pr <n\|URL>` / `ticket-summary <ID>` | same |
| `approve <ID>` / `reject <ID> --note "..."` / `resume <ID>` | same |
| `context-approve <ID>` / `context-reject <ID>` / `task-check <ID>` | same |
| `status [<ID>]` / `index` / `memory` | same |

## 2. Act on the result

* **Exit 0** - report the outcome; always echo the **session id** and the **agent execution id**.
* **Exit 12 `FLOW STEP`** - a work step, **no human approval**: perform that agent's Method
  (`<FRAMEWORK>/feature-development/agents/<agent>/skill.md`, the run's `context.md` and report), re-run the
  agent's `scripts/evaluate.py`, then run `step-done <ID>` yourself. Follow the report blocks:
  **Working branch** (create / check out exactly that branch), **Ticketing tool** (read the ticket as it
  says), **Agent configuration** (apply it), and for `REWORK` implement the review findings a code change can
  resolve on the same branch (list the rest as not implementable).
* **Exit 11 `WAITING FOR PULL REQUEST`** - STOP: raise the PR / MR only on the human's yes, then
  `pr-raised <ID> --pr <number | URL>` with the real PR - never invent one.
* **Exit 6 `PENDING_APPROVAL`** - do the semantic pass of the waiting agent, re-run `evaluate.py`, run
  `ticket-summary <ID>`, then STOP for the human's `approve <ID>` / `reject <ID> --note "..."`. Exception: a
  pr-review in a flow whose verdict is `REQUEST CHANGES` / `BLOCK` - run `step-done <ID>` (the findings go
  back for implementation); `rework limit reached` always waits for the human.
* **Exit 9 `PENDING_CONTEXT_DECISION`** - STOP; ask the human; run `context-approve` / `context-reject` only
  on the explicit answer.
* **Exit 10 `PENDING_TASK_APPROVAL`** - STOP; the ticket is not active in the ticketing tool. Ask the human
  to move it to an active status, then `task-check <ID>`.
* **Any other non-zero exit** - show the `ERROR:` lines verbatim (they carry the remediation) and stop.

Coding standards, guidelines and documents to follow are configured in
`<FRAMEWORK>/feature-development/config.yaml -> references` (config only - files, folders, shares, `file://`,
https links, git repositories; several allowed). When the user names standards, add them there; never pass them
with `--ref` / `--input standards=`.

## Hard rules

1. Write only where the agent's boundaries allow (`output/feature-development/**` and, for the
   implementation agents, the target repository's working branch); never edit `state/requests.yaml`.
2. Never open, echo or summarise `config.yaml`; never print credential variables or `.env` files.
3. Never approve, reject, decide context reuse or raise / merge a PR on the human's behalf; never
   transition or comment on the ticket yourself - the orchestrator does it.
4. Never force-push; never commit secrets; never work on the default branch.
5. Do not fabricate code behaviour, test results, ticket content or review findings.
6. The full dispatch table and rules live in `<FRAMEWORK>/feature-development/skill.md` and the module
   README; read them when in doubt.
