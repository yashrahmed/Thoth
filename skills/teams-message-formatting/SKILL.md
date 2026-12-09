---
name: teams-message-formatting
description: Format and reformat Microsoft Teams chat and channel messages for clean rendering (supported HTML tags, blank-line spacing, scannable lists, @mentions, table fallbacks, in-place chat edits, and read-back verification). Use before sending or replying to any non-trivial Teams message, and on demand when asked to "reformat", "fix formatting", or "fix spacing" on a Teams message.
---

# Teams Message Formatting

Format Microsoft Teams messages cleanly on the first post, and repair broken chat posts in place. **Scope:** Microsoft Teams only (Agent 365 Teams MCP / Graph Teams tools); delegate wording/tone to `shape-response` and ID lookup, auth, and write-confirmation gates to the Teams connector skill.

## 1. HTML & Structure Rules

- **`contentType: "html"` by default.** Use `"text"` only for single-line acks with no links, styling, or mentions (e.g., `"Done"`). Never send raw Markdown or rely on `\n` (ignored in Teams HTML); escape literal `&` (`&amp;`), `<` (`&lt;`), and `>` (`&gt;`).
- **Explicit blank lines via `<p>&nbsp;</p>`.** Teams desktop sets `<p>` margins to `0px`. Insert `<p>&nbsp;</p>` between opener/body, separate paragraphs or topic blocks, body text and `<ul>`/`<ol>` lists (unless a short bold lead-in introduces its immediate list), and lists/closings.
- **Allowed tags** (check `GetRichMessageFormats` if unsure): `<p>`, `<p>&nbsp;</p>`, `<br>`, `<b>`/`<strong>`, `<i>`, `<strike>`, `<ul>`/`<ol>`/`<li>`, `<a href="URL">label</a>`, `<blockquote>`, `<pre>`, `<codeblock class="lang"><code>...</code></codeblock>`, inline `<code>`.
- **Banned tags:** `<table>`, `<h1>`–`<h6>` (use `<p><b>Heading</b></p>`), `<div>`, `<style>` / CSS classes.
- **Scannable layout:** put multiple points, steps, or answer options in `<ul>`/`<ol>` with **one item per `<li>`** (never slash-packed runs like `A / B / C`), bold lead-ins (`<li><b>Status:</b> ...</li>`), and descriptive `<a href>` links (unless a channel template requires raw URLs). Set `subject` on channel posts (`SendMessageToChannel`); in chats, use `<p><b>Title</b></p><p>&nbsp;</p>` only for multi-section updates. Never paste raw unformatted sub-agent text into a draft or send call.

## 2. Table Fallbacks

| Data shape | Use in Teams |
|---|---|
| 2–5 key/value facts or short comparisons | Labeled `<ul>` bullets (`<li><b>Field:</b> value</li>`) or Adaptive Card `FactSet` |
| Compact aligned matrix or ASCII flow tree | `<pre>` monospace block |
| Dense multi-column table or interactive view | Crisp PNG screenshot + attached file (with recipient read access) |

## 3. `@Mentions` (Agent 365 Teams MCP Contract)

1. Resolve exact `displayName` and AAD `userId` GUID via `ListChatMembers` or `ListTeamMembers` (never guess GUIDs or leave bare `@Name`).
2. Write literal `@DisplayName` verbatim in `content`.
3. Pass `mentions` as a **JSON-encoded string** (`type`: `user` | `team` | `channel` | `app`) — never hand-write `<at id="0">` or nested Graph `{"mentioned":{"user":...}}` objects (the server converts `@DisplayName` to `<at id="...">` automatically):
   ```json
   "[{\"displayName\":\"Jane Doe\",\"id\":\"<aad-user-guid>\",\"type\":\"user\"}]"
   ```

## 4. Payload Delivery, Verification & Golden Pattern

Pass payloads via `--args-file` or serialized JSON (`json.dumps`), never hand-escaped single-line shell JSON. After every formatted chat send or edit, verify with `GetChatMessage`: confirm `body.contentType` is `Html`, `<p>&nbsp;</p>` spacers survived, no raw Markdown leaked, and every `@mention` resolved to `<at id="...">Name</at>`.

```python
payload = {
    "chatId": "19:...@thread.v2",
    "contentType": "html",
    "content": (
        "<p>Hi @Jane Doe — quick release update:</p>"
        "<p>&nbsp;</p>"
        "<ul>"
        "<li><b>Status:</b> Staging passed; production pending approval.</li>"
        "<li><b>Work item:</b> <a href=\"https://tracker.example.com/item/12345\">ITEM-12345</a></li>"
        "</ul>"
        "<p>&nbsp;</p>"
        "<p>Let me know if anything needs adjusting.</p>"
    ),
    "mentions": json.dumps([{"displayName": "Jane Doe", "id": "<aad-user-guid>", "type": "user"}]),
}
```

## 5. Reformatting Posted Messages

- **Chats (1:1, group, meeting):**
  1. Fetch via `GetChatMessage` (or latest via `ListChatMessages`) and `ListChatMembers` if `<at>` GUIDs are unknown.
  2. Rebuild clean HTML (§§1–3), preserving wording, facts, links, and mentions unless asked to edit text: convert every `<at id="...">Name</at>` back to `@Name` **and** re-supply the full `mentions` JSON string (otherwise mentions break), add `<p>&nbsp;</p>` spacing, and turn dense blocks or inline option runs into lists where helpful.
  3. Edit **in place** via `UpdateChatMessage` (never repost a duplicate unless explicitly asked), then verify via `GetChatMessage`.
- **Channels (posts & replies):** Agent 365 Teams MCP **cannot edit or delete** channel posts or replies. Get HTML, `<p>&nbsp;</p>`, `subject`, and `mentions` right on the first send; for an existing broken post, state this limit immediately and hand over clean copy to paste in Teams UI (or repost only after the user deletes the original).
