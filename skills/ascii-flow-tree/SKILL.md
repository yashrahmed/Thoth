---
name: ascii-flow-tree
description: Draw top-to-bottom Unicode box-drawing trees for sequences, pipelines, timelines, and debugging or failure flows. Use when asked for an ASCII tree, sequence diagram, pipeline breakdown, chronological timeline, or step-by-step flow showing nested details, branches, or failure points.
---

# ASCII Flow Tree

Draw one single-column, top-to-bottom Unicode tree in a ` ```text ` block, shaped like §3 — never 7-bit `|--` / `` `-- ``, wide side-by-side boxes (`┌───┐   ┌───┐`), or emojis (uneven widths break alignment).

## 1. Structure

- **Header:** title on line 1, optional 1–3 aligned `Key: Value` context lines, then a bare `│`.
- **Top-level nodes:** numbered stages or events separated by a `│` spacer (also optional between major sub-branches).
  - **Pipelines:** `1. Ingest`; ordered sub-phases as `2a.`, `2b.`.
  - **Timelines:** `1. May 12, 10:00 AM — Event`.
- **Subtrees:** 4 columns per level, ideally ≤ 3 levels deep. Fold comparisons into sibling branches (`[✓ Path A]` / `[✗ Path B]`). One clause per leaf, ≤ 95 chars/line; align wraps under leaf text without breaking outer `│` pipes.
- **Glyphs:** `│` `├──` `└──` for structure, `→` for inline results (`input → output`), `[✓]` / `[✗]` / `[!]` for pass / failure / warning.

## 2. Failures & Framing

- **Cause ≠ symptom:** never merge them.
  - Across steps: append `◄── ORIGIN` to the cause step and `◄── SYMPTOM` to the visible failure.
  - Chained in one step: `[✗ … (Root Cause)]`, then `│` / `▼` (keeping outer `│` pipes unbroken), then `[✗ … (Masking)]`.
- **Fixes:** sibling `[✓ WORKAROUND — …]` under the failing step, or a final `N. Fix Plan` node on timelines.
- **Prose stays outside:** optional one-line bold takeaway above; explanations, evidence, *observed vs. inferred*, and links below — never paragraphs in leaves.

## 3. Reference Shapes

### Timeline with origin callout

```text
Sync Split-Brain Timeline & Fix Plan
│
├── 1. May 12, 10:00 PM — Scheduled job runs in isolated worktree  ◄── ORIGIN
│   ├── Forked from `main` @ `a1b2c3d` (identical at fork time)
│   └── [!] Sync check returned `clean: true` → divergence went unnoticed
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
├── 1. Verify Account
│   ├── POST Origin B /api/validate
│   └── [✓] 200 OK + Access-Control-Allow-Origin
│
├── 2. Create Credentials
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
│           └── Passes WAF → 200 OK → continues to step 3
│
└── 3. Account Active
```
