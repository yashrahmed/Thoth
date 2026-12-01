---
name: thread-naming
description: Compose and refresh chat thread titles, prefixed with the agent name from AGENTS.md, via thread-name. Use when a new thread needs a title, when asked to rename or retitle a thread, or when a thread's topic has clearly changed.
---

# Thread Naming (`thread-name`)

## 1. Compose

- **User-given title** (at creation or "rename to X"): keep it verbatim and go to step 2.
- **Derived title:** otherwise compose from the task (at creation) or from the latest durable topic in the last ~20 messages (mid-thread). User messages decide the topic; assistant messages only clarify references.
- **Shape:** a compact noun or action phrase naming the subject and outcome, 3–8 words and under 40 characters before the prefix.
- **Leave out:** how the work is done (models, subagents, tools, output formats, monitoring), artifacts (plans, PRs, reports) unless they are the topic, completion claims, quotes, wrapper labels (`Topic:`, `[WIP]`), and trailing punctuation. Never copy and truncate a message.

## 2. Prefix

```sh
uv run --project <thoth> thread-name apply --title "<title>"
```

Use the returned `title` verbatim; it starts with `<agent name> | ` exactly once, in canonical casing. Skip this call when creating via `thread-plan prepare --title`, which prefixes automatically.

## 3. Retitle an existing thread

- **When:** on an explicit rename or refresh request, or when the durable topic has clearly drifted. A tangent, a follow-up, or the next phase of the same work (research → fix → review → merge) is not drift. When unsure, keep the current title. Never overwrite a user-chosen title unless asked.
- **How:** run steps 1–2, apply the result with the host's explicit rename tool (never its auto-regenerate, which ignores this policy; turning off host auto-titling is intended), and report old → new.

## Config

Declare the agent name on its own line in the instance's `AGENTS.md`; without it, titles get no prefix. Check with `uv run --project <thoth> thread-name validate`.

```markdown
**Agent name:** Instance Name
```
