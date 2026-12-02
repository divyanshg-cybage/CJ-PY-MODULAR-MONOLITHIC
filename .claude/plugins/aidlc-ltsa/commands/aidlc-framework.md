---
description: Show or set where the AIDLC_LTSA framework lives (local / shared folder or git repository) for /reverse-engineering, /requirement-engineering and /feature-development
argument-hint: "[show] | set <folder | git URL> [--ref <branch|tag>] | update | unset"
allowed-tools: Bash(python:*), Bash(python3:*), Bash(py:*)
---

# /aidlc-framework

`/reverse-engineering`, `/requirement-engineering` and `/feature-development` run the framework from ONE location that every
project refers to. It must contain `global-configuration/`, `reverse-engineering/` and
`requirement-engineering/`, `feature-development/`, and can be:

* a local or shared folder - e.g. `D:/tools/AIDLC_LTSA`, `\\server\share\AIDLC_LTSA`
* a git repository - e.g. `https://github.com/org/AIDLC_LTSA.git`, `git@github.com:org/AIDLC_LTSA.git`,
  an Azure DevOps / GitLab URL. It is cloned once into `~/.aidlc-ltsa/framework/` and refreshed only by
  `/aidlc-framework update`. git authenticates (Git Credential Manager, `gh auth login`, SSH keys).

User arguments: `$ARGUMENTS`

Run exactly this (one Bash call), passing the user's arguments through unchanged; with no arguments use `show`:

```bash
python "${CLAUDE_PLUGIN_ROOT}/scripts/orch.py" --framework '${user_config.framework_source}' --ref '${user_config.framework_ref}' framework $ARGUMENTS
```

| User input | Effect |
|---|---|
| *(none)* / `show` | where the framework is taken from, its revision and module folders |
| `set <folder \| git URL> [--ref <branch>]` | validate it (clone a URL), save it for every project in `~/.aidlc-ltsa/plugin-settings.json` |
| `update` | `git pull --ff-only` the cloned framework (refuses when the clone has local changes; nothing is discarded) |
| `unset` | forget the saved location |

Order of precedence: plugin option `framework_source` (set when the plugin is installed / configured),
`AIDLC_LTSA_FRAMEWORK` environment variable, the saved setting, the framework repository that contains
the working directory.

Rules:
1. **Never** put a password, PAT or token into the URL - the launcher refuses such URLs. If git cannot
   authenticate, tell the user to sign in with git (Git Credential Manager / `gh auth login` / SSH key).
2. Show `ERROR:` lines verbatim and stop.
3. Do not edit files inside the framework clone; `update` is the only way it changes.
