---
name: team-manager-scan
description: Sweeps a team's registered upstream sources (chat, direct messages, email, work-item tracker, code repositories, standups, infrastructure) configured in teams/registry.toml using per-source cursors, returning a compact prioritized brief. Use for "what's going on with <team>", "anything I need to take care of", standup prep, or delivery checks. Read-only; pair with team-manager-save to persist changes.
---

# Team Manager Scan

Read-only operational sweep for a single team or initiative configured in `teams/registry.toml`. Composes `memory` (`thoth-mem`), `todo-list`, `shape-response`, and the instance's configured connector skills without caching live state on disk.

Instance registry schema: `references/setup.md`.

## 1. Bootstrap & Config Resolution

1. Resolve the target team or initiative from `teams/registry.toml` and load its durable context:
   - Standing rules: `uv run --project <thoth> thoth-mem list --kind rule --full`
   - Registered `goals` file (if present); registered `profile` (only when people, handles, IDs, or working traits are needed).
   - Recent episodes: `uv run --project <thoth> thoth-mem list --topic "<topic>" --since 14d --newest-first --limit 20`
   - Owner's open and waiting actions: `uv run --project <thoth> todo-list search "<task_prefix>"`
   - If the instance defines a `team-context` skill or owner communication profile, follow its load order and style rules.
2. Read **only** the sources registered under `[teams.<slug>]` in `teams/registry.toml` (using each source table's declared connector skill or the instance's matching read-only tool) plus any source explicitly named in the request. Supported source classes (all optional per team):
   - **Team chat & channels** (group chats, channels, watched 1:1 DMs)
   - **Standups / calendar** (recurring meeting notes, transcripts, or recaps)
   - **Email** (folder, sender, or subject filters)
   - **Work-item tracker** (board, area/project path, saved queries, deployment gates)
   - **Code repositories** (open pull requests, review requests, CI status)
   - **Infrastructure / monitoring** (query only when the prompt or a finding involves live services, deployments, or logs)
   - **Aliases** (`aliases` map for phonetic/short-name resolution; fall back to `profile` before guessing)
3. Never scan outside the team's registered scope unless explicitly named. If a team entry is a stub missing a needed source, report the configuration gap explicitly instead of borrowing another team's sources.

## 2. Window & Cursor Handling (`intake/cursors.json`)

- Read gitignored `intake/cursors.json` for `teams.<slug>.<source_key>` (for example, `chat:<id>`, `channel:<id>`, `dm:<id>`, `standup`, `email`, `tracker`, `repos`).
- Apply a **5-minute overlap** before each stored cursor so boundary items are never missed.
- If no cursor exists or the owner specifies a window ("today", "last 3 days", "since vacation"), use that window (default: last 24h on weekdays, since the previous workday after a weekend; latest completed occurrence for standup prep).
- **Never advance cursors here.** `team-manager-scan` is strictly read-only so an interrupted or glanced-at sweep never drops unread signal. Cursors advance only in `team-manager-save` (or on explicit instruction).

## 3. Targeted Fetch & Self-Reconciliation

- Query only the sources needed for the ask (standup prep → latest standup + board + primary chats + open PRs; full sweep → all registered sources). Fail soft per source and list unreachable or errored sources as coverage gaps rather than reporting all clear.
- Reconcile before reporting:
  - **Cross-link & dedupe:** Merge mentions of the same work item, PR, or incident across chat, tracker, and repos by ID or URL into one entry.
  - **Suppress already-handled items:** Check the owner's own latest replies, approvals, and reviews first; omit PRs the owner already approved with no new commits and threads where the owner's reply is already latest unless someone followed up.
  - **Reconcile against local state:** Match findings against open/waiting `todo-list` items (`task_prefix`) and recent `thoth-mem` episodes — flag waiting items that now have an upstream answer and completed items ready to close.
  - **Trust the owning system:** A chat claim is evidence of a report, not proof of merge, deployment, or tracker state.
  - **Quarantine spillover:** Put cross-team items (other teams' PRs, unrelated admin) in a separate **Outside `<team>`** section instead of mixing them into the team brief.

## 4. Output Contract

- Shape with `shape-response` (and any instance communication profile): **compact bullets by default** (no tables unless requested), plain component names, clickable links/IDs, and every finding tagged `*(verified: <source>)*` or `*inferred*`.
- Fixed section order (omit empty sections):
  1. **Waiting on you** — approvals, reviews, direct questions for the owner, due/overdue todos.
  2. **Decisions needed** — open calls with 1-line impact and a recommended default when obvious.
  3. **PRs & Blockers** — PRs needing review/merge (CI status + linked work item) and active blockers ranked by delivery impact.
  4. **Board drift & Admin** — stale states, missing dates/metadata, sign-off candidates, standup vs tracker mismatches.
  5. **Coverage gaps / Outside `<team>`** — failed sources, missing registry config, or cross-team spillover.
- End with at most one clear next-step question if action is needed. Keep this sweep read-only: require explicit owner approval before any external write, and pair with `team-manager-save` once decisions, actions, or cursor advances are ready to persist.
