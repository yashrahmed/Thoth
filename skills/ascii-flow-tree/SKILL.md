---
name: ascii-flow-tree
description: Draw top-to-bottom Unicode box-drawing trees for sequences, pipelines, timelines, and debugging or failure flows. Use when asked for an ASCII tree, sequence diagram, pipeline breakdown, chronological timeline, or step-by-step flow showing nested details, branches, or failure points.
---

# ASCII Flow Tree

Render sequences, pipelines, timelines, and failure analyses as a **single-column, top-to-bottom folder-style tree** using Unicode box-drawing glyphs inside a fenced ` ```text ` block.

## 1. Structure

- **Root header:** Put a clear title on line 1. Optionally add 1–3 aligned `Key: Value` context lines directly underneath (e.g., origins, inputs, scope), then a bare `│` trunk line before node 1.
- **Top-level nodes = ordered stages or events:**
  - Number them sequentially (`1.`, `2.`, `3.`, …).
  - **Timelines:** lead each node with timestamp/date + em-dash: `1. May 12, 10:00 AM — Event`.
  - **Sequences / pipelines:** name each stage (`1. Ingest`, `2. Transform`), using `2a.`, `2b.` for ordered sub-phases inside a stage.
  - Place one blank `│` spacer line between top-level nodes so stages scan cleanly.
- **Subtrees = details, sub-events, and branches:**
  - Indent 4 spaces per level (`│   ` under continuing siblings, `    ` after `└──`).
  - Keep leaves concise (inputs, outputs, IDs, outcomes); prefer 2–3 nesting levels.
  - Target ≤ 95 characters per line so trees stay readable in chat and mobile panes. If a leaf wraps, align continuation text cleanly under the leaf's text without breaking outer `│` pipes.

## 2. Glyph Set

Use Unicode box-drawing characters (not 7-bit `|--` / `` `-- ``), and avoid emojis inside the tree (variable glyph widths break monospace alignment):

| Glyph | Role |
|---|---|
| `│` `├──` `└──` | Trunk, continuing branch, final branch |
| `→` | Inline transition, output, or consequence (`input → output`) |
| `│` then `▼` | Vertical causal drop from one failure/event directly into the next |
| `◄── LABEL` | Right-hand inline callout for root cause, divergence, or anomaly |
| `[✓]` / `[✗]` / `[!]` | Pass or working branch / failure point / active risk or warning |

## 3. Failures, Branches, and Fixes

- **Separate cause from symptom:** when the root cause happens earlier than the visible error, mark both distinctly rather than merging them:
  - Across steps: tag the earlier step with `◄── ORIGIN` and the failing step with `[✗ FAILURE]`.
  - Chained inside one step: connect `[✗ FAILURE POINT 1 — ... (Root Cause)]` down through `│` / `▼` to `[✗ FAILURE POINT 2 — ... (Symptom / Masking)]`.
- **Show fixes clearly:** place an immediate workaround as a sibling `[✓ WORKAROUND — ...]` branch under the failing step, or add a final numbered top-level node (`N. Fix Plan`) for incident timelines.
- **Keep prose outside the block:** optionally lead with a one-line bold takeaway above the tree, and place evidence chains, *observed vs. inferred* notes, or file/thread links below it.

## 4. Reference Shapes

### Timeline with origin callout

```text
Sync Split-Brain Timeline & Fix Plan
│
├── 1. May 12, 10:00 PM — Scheduled job runs in isolated worktree  ◄── ORIGIN
│   ├── Forked from `main` @ `a1b2c3d` (identical at fork time)
│   └── Sync check returned `clean: true` → divergence went unnoticed
│
├── 2. May 13, 09:00 AM — Daytime edits land on `main` (local-only)
│   ├── 09:15 (`d4e5f6a`): Added entry A
│   └── 12:30 (`7890abc`): Added entry B
│
├── 3. May 13, 10:00 PM — Nightly sync reports FALSE CLEAN  ◄── SYMPTOM
│   └── Still running in stale worktree → blind to `main` commits
│
└── 4. Fix Plan
    ├── A. Immediate — rebind scheduled job to `main` checkout
    └── B. Structural — fail fast when CLI runs inside a linked worktree
```

### Sequence with chained failure points & workaround

```text
Account Registration Flow
Origin A (Frontend): https://app.example.com
Origin B (API):      https://api.example.com  [behind WAF]
│
├── 1. Step 1: Verify Account
│   ├── API: POST Origin B /api/validate
│   └── [✓] 200 OK + Access-Control-Allow-Origin
│
├── 2. Step 2: Create Credentials
│   ├── 2a. Preflight: OPTIONS Origin B /api/register
│   │   ├── Headers only — no body sent yet
│   │   └── [✓] PASSES
│   │
│   └── 2b. Submit: POST Origin B /api/register
│       ├── [✗ FAILURE POINT 1 — UPSTREAM REJECTION (Root Cause)]
│       │   ├── Special character in password triggers WAF block
│       │   └── Returns raw 403 WITHOUT Access-Control-Allow-Origin
│       │       │
│       │       ▼
│       │   [✗ FAILURE POINT 2 — BROWSER CORS GATE (Masking)]
│       │   ├── Browser hides 403 status/body → opaque `net::ERR_FAILED`
│       │   └── Frontend catches status 0 → redirects to generic `/error`
│       │
│       └── [✓ WORKAROUND — Alphanumeric-only password]
│           └── Passes WAF → 200 OK → continues to Step 3
│
└── 3. Step 3: Account Active
```

## 5. Avoid

- **No wide side-by-side boxed flowcharts** (`┌───┐   ┌───┐`): fold comparisons into sibling branches (`[✓ Path A]` vs. `[✗ Path B]`) under the shared step so lines stay narrow and nestable.
- **No paragraphs inside leaves:** keep each node to a single scannable clause; put explanations below the code block.
