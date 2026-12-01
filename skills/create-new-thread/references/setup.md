# Configuring `thoth.toml` (`[threads]` & `[auto_commit]`)

Create `thoth.toml` in the instance root and verify with `uv run --project <thoth> thread-plan validate` and `auto-commit validate`.

```toml
[auto_commit]
paths = ["memory/episodes/", "tasks/", "health/", "work-artifacts/"]

[threads]
workspace_default = "local"
default_model = { provider = "claudeAgent", model = "claude-opus-5-5", label = "Claude Opus 5.5" }
```

All sections and fields are optional:
- Without `[auto_commit]`, `auto-commit` defaults to `memory/episodes/`, `tasks/`, `health/`, `work-artifacts/`.
- Without `[threads]`, `thread-plan` uses `workspace_default = "local"` and the host's configured default model.
- The title prefix comes from the agent name in `AGENTS.md`, owned by the `thread-naming` skill.
