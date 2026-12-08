# Configuring `teams/registry.toml` & `intake/cursors.json`

Create `teams/registry.toml` in the instance root, add `teams/` to `thoth.toml` (`[auto_commit].paths`), and add `intake/cursors.json` to `.gitignore`.

## Registry Example (`teams/registry.toml`)

All connector sections are optional and instance-defined. Each connector table may declare `skill = "<connector-skill>"` so `team-manager-scan` knows which tool reads it.

```toml
[teams.alpha]
kind = "team"                         # "team" | "initiative"
display_name = "Team Alpha"
topic = "teams/alpha"                 # thoth-mem topic prefix
task_prefix = "[alpha]"               # todo-list title prefix
profile = "teams/alpha/profile.md"    # roster, roles, handles, IDs
goals = "teams/alpha/goals.md"        # active initiative & standing constraints (<=150 lines)
artifacts = ["work-artifacts/alpha/"]

[teams.alpha.tracker]
skill = "tracker-cli"
project_path = "Org/Area/Team-Alpha"
saved_queries = ["Alpha - Current Sprint"]

[teams.alpha.repos]
skill = "git-cli"
primary = ["acme/service-api"]
supporting = ["acme/service-deploy"]

[teams.alpha.chat]
skill = "chat-cli"
workspace_id = "00000000-0000-0000-0000-000000000001"

[[teams.alpha.chat.rooms]]
name = "Alpha Core"
id = "room-alpha-core"
role = "primary"                      # "primary" | "reference"

[[teams.alpha.chat.channels]]
name = "Code Reviews"
id = "chan-code-reviews"

[[teams.alpha.chat.dm_watch]]
name = "Alex Rivera"
id = "dm-alex-rivera"

[teams.alpha.standup]
skill = "calendar-cli"
name = "Alpha Daily Standup"
cadence = "Mon-Fri 09:30-10:00"
chat_id = "meeting-alpha-standup"

[teams.alpha.email]
skill = "mail-cli"
senders = ["delivery-lead@example.com"]
subject_keywords = ["Alpha"]

[teams.alpha.infra]
skill = "cloud-cli"
region = "us-east-1"
accounts = { dev = "111111111111", staging = "222222222222" }

[teams.alpha.aliases]
"alx" = "Alex Rivera <alex.rivera@example.com>"
```

## Cursor File (`intake/cursors.json`, gitignored)

Managed by `team-manager-scan` (read-only, 5-minute overlap) and `team-manager-save` (advanced only after durable writes succeed):

```json
{
  "teams": {
    "alpha": {
      "chat:room-alpha-core": "2026-01-15T17:00:00-06:00",
      "channel:chan-code-reviews": "2026-01-15T17:00:00-06:00",
      "tracker": "2026-01-15T17:00:00-06:00",
      "repos": "2026-01-15T17:00:00-06:00"
    }
  }
}
```
