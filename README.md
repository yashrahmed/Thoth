# Thoth

Minimal, reusable persistent-agent engine (v2) — clean separation between engine code (this repo, zero PII) and isolated personal/work instance repos.

- **CLIs:** `thoth-mem` (`src/thoth_mem/`), `todo-list` (`src/todo_list/`), `health-track` (`src/health_track/`), `harness-route` (`src/harness_route/`), `auto-commit` (`src/auto_commit/`), `thread-plan` (`src/thread_plan/`), and `thread-name` (`src/thread_name/`), sharing helpers in `src/thoth_core/`. Each is documented in the skill that uses it.
- **Skills** (`skills/<name>/SKILL.md`), a plain library. Each instance links the skills it uses into its own harness folders (e.g. `.agents/skills/`, `.claude/skills/`, `.gemini/skills/`):
  - [`memory`](skills/memory/SKILL.md) — episodic CRUD, topic index, and date-range/keyword recall via `thoth-mem`
  - [`todo-list`](skills/todo-list/SKILL.md) — to-do list CRUD, actionable view, and source-key dedupe via `todo-list`
  - [`health-tracker`](skills/health-tracker/SKILL.md) — typed local health & workout log (meals, weight/waist, CPAP, meds, trainer/solo workouts, slips), staples catalog, weekly HTML check-in, and separate two-way Google Sheet sync via `health-track`
  - [`harness-selection`](skills/harness-selection/SKILL.md) — declarative primary/fallback harness routing, gates, and fallback telemetry from an instance's `harnesses.toml` via `harness-route`
  - [`watch-video`](skills/watch-video/SKILL.md) — transcript + timestamped frame capture to local `work-artifacts/` + episode logging
  - [`prune-video-captures`](skills/prune-video-captures/SKILL.md) — delete finished captures' screenshots, keep transcripts, leave a tombstone + episode
  - [`auto-commit`](skills/auto-commit/SKILL.md) — path-scoped local commits of touched instance state (`thoth.toml` `[auto_commit]`) via `auto-commit`
  - [`create-new-thread`](skills/create-new-thread/SKILL.md) — declarative top-level thread creation planning (`thoth.toml` `[threads]`) via `thread-plan`
  - [`thread-naming`](skills/thread-naming/SKILL.md) — thread title policy: compose, prefix with the agent name from `AGENTS.md`, and drift-aware retitling via `thread-name`
  - [`ascii-flow-tree`](skills/ascii-flow-tree/SKILL.md) — top-to-bottom Unicode box-drawing trees for sequences, pipelines, timelines, and failure flows
  - [`shape-response`](skills/shape-response/SKILL.md) — clarity-first, visual-first reply and outbound writing style (both default and on-demand)
  - [`init-system-design-v0.1`](skills/init-system-design-v0.1/SKILL.md) — bootstrap a disposable, executable Python Design Twin (Seed v0) for greenfield or brownfield multi-service systems
  - [`refine-system-design-v0.1`](skills/refine-system-design-v0.1/SKILL.md) — ingest new ground truth, falsify, triage, and converge an Executable Design Twin
  - [`export-system-design-v0.1`](skills/export-system-design-v0.1/SKILL.md) — export portable locked state, golden fixtures, sequence diagrams, and ranked open questions with why they matter at any stage
  - [`team-manager-scan`](skills/team-manager-scan/SKILL.md) — read-only cursor-based operational sweep across a team's registered upstream sources (`teams/registry.toml`), returning a compact prioritized brief
  - [`team-manager-save`](skills/team-manager-save/SKILL.md) — persist durable team-management updates across `thoth-mem`, `todo-list`, `teams/`, and `work-artifacts/`, advance scan cursors, and commit via `auto-commit`
  - [`teams-message-formatting`](skills/teams-message-formatting/SKILL.md) — format and reformat Microsoft Teams chat and channel messages (HTML, blank-line spacing, lists, `@mentions`, table fallbacks, in-place edits, and verification)

> **Archive:** The previous Cloudflare Workers chat application (v1) is preserved at git tag [`v1-cloudflare-chat`](../../tree/v1-cloudflare-chat).
