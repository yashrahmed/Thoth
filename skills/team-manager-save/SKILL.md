---
name: team-manager-save
description: Persists durable team-management updates across the owning stores (thoth-mem, todo-list, teams/registry.toml, teams/<slug>/{profile,goals}.md, work-artifacts/<slug>/), advances per-team scan cursors in intake/cursors.json, and commits local state via auto-commit. Use after decisions, external posts/writes, artifact updates, end-of-day sweeps, before /compact, or when settling a team thread.
---

# Team Manager Save

Write-through and close-out protocol for team-management work. Enforces single-owner data partitioning so durable state survives compactions without caching live delivery boards on disk.

## 1. When to Run & Hard Rules

- Run on explicit request (`"save"`, `"update <team> artifacts"`, `"prep for compaction"`, `"settle this thread"`), or after a turn produces durable team state: a decision, reversal, standing rule, external post/write, new or resolved owner commitment, or roster/source change.
- **Never cache live delivery state on disk:** Do not write current board tables, open PR lists, pipeline statuses, or active chat transcripts into `goals.md`, `profile.md`, or `work-artifacts/`.
- **Skills own their stores:** Read/write `memory/episodes/` only via `thoth-mem` (`memory` skill) and `tasks/` only via `todo-list` (`todo-list` skill), run as `uv run --project <thoth> <cli>`. Never hand-edit those files.
- **Owner-only todos:** Teammates' work-item assignments never go into `todo-list` — track only the owner's own actions and waiting follow-ups.
- **Redact secrets** (tokens, passwords, keys) before every write.

## 2. Four-Way Routing (Write Only What Changed)

Resolve the team's `topic`, `task_prefix`, `profile`, `goals`, and `artifacts` paths from `teams/registry.toml`, then update only the stores affected by this session's delta:

### A. Decisions, events, external actions & rules → `thoth-mem` (`memory` skill)
- Check recent episodes first (`uv run --project <thoth> thoth-mem list --topic "<topic>" --since 14d --newest-first --limit 20`).
- **Prefer update-in-place** (`thoth-mem update <id>`) when extending an active workstream episode; use `thoth-mem create` for a distinct new decision, reversal, milestone, or sprint rollup (`teams/<slug>/sprints`).
- Set `kind: "rule"` only for explicit standing rules from the owner ("always", "from now on", "ignore X").
- Record external writes performed in the session (target channel/PR/work item, message or item ID, summary of change, approval source) so future `team-manager-scan` runs know the owner already acted.

### B. Owner's open actions & waiting follow-ups → `todo-list` (`todo-list` skill)
- Check existing items (`todo-list search "<task_prefix>"` and `todo-list list --source <key>`).
- Create (`[<slug>] ...`), update (with `expected_revision`), reschedule (keep `scheduled` distinct from `due`), or close (`done` / `dropped`) using canonical dedupe `source_keys` (`<channel>:<id>`, e.g. `tracker:item:1234`, `repo:org/app#42`, `chat:<chatId>:<msgId>`, `memory:<id>`) and linked `memory_ids`.
- For `waiting` items, note who or what is waited on and the next check date (`scheduled`).

### C. Durable team config, roster, constraints & plans → `teams/` & `work-artifacts/`
- `teams/registry.toml`: add/remove monitored chats, channels, watched DMs, email filters, repos, saved queries, or `aliases`.
- `teams/<slug>/profile.md`: update roster, roles, handles, IDs, or working traits; bump `last_verified: YYYY-MM-DD`.
- `teams/<slug>/goals.md`: update active initiative, phase focus, or standing constraints (keep ≤150 lines; 1 line per constraint citing the `thoth-mem` episode ID); bump `last_verified: YYYY-MM-DD`.
- `work-artifacts/<slug>/`: update durable plans, architecture diagrams, or reference docs only.

### D. Scan watermarks → `intake/cursors.json` (gitignored)
- Advance `teams.<slug>.<source_key>` timestamps (ISO-8601 with local offset) to the latest cleanly processed item **only** for sources scanned and reconciled in this session, and **only after** steps A–C succeed.
- Leave cursors untouched for failed, skipped, or partial sources.

## 3. Commit, Receipt & Optional Settle

1. Batch all modified allowed state paths (configured in `thoth.toml` `[auto_commit].paths`, e.g. `memory/episodes/`, `tasks/`, `teams/`, `work-artifacts/`) into one local commit via `auto-commit`:
   ```sh
   uv run --project <thoth> auto-commit run -m "<concise summary>" <path1> [path2 ...]
   ```
   Never stage gitignored `intake/cursors.json` or unrelated dirty files.
2. Print a compact **Saved** receipt — one bullet per store touched (episode IDs, todo IDs/actions, files updated, cursors advanced, commit hash; omit untouched stores). If nothing durable changed, write nothing and reply `Nothing durable to save.`
3. If the owner asked to close out the thread (for example, `"save and settle"`), finish the commit and receipt first, then invoke the active host's thread-settle action.
