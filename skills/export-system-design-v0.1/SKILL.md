---
name: export-system-design-v0.1
description: Export portable, language-neutral artifacts from an Executable Design Twin at any stage—mid-flight snapshot, converged handoff, or early downgrade/bailout—always emitting both the current locked state and every remaining ambiguity/open question with why it matters. Use to share design status, hand off to implementing teams, or cleanly retire the Python twin without losing settled work.
---

# Export System Design (v0.1)

**Emit a portable snapshot, final handoff, or clean early bailout—always pairing locked current state with every open question and why it matters.**

```text
Export System Design (v0.1) — Portable State + Open Questions & Impact
Input:    Any Design Twin (follow init-system-design-v0.1 Core Contracts)
Output:   <twin-dir>/handoff/ (overwritten each run with git commit; optional per-team views)
Contract: ALWAYS emit (1) Current Locked State AND (2) Open Questions + Why Each Matters
│
├── 1. Pick Export Mode (Separate From README Freeze State)
│   ├── IN_PROGRESS (Snapshot) — mid-design packet; twin stays active (README: REFINING)
│   ├── CONVERGED (Final Handoff) — full export; README FROZEN (handoff/ authoritative)
│   │   └── Use CONVERGED (validation pending) until an owning team maps or runs a fixture
│   └── DOWNGRADED (Bailout) — retire simulator cleanly (works even with 0 LOCKED decisions)
│       └── Emit brief, decisions, and open questions; fixtures from verified/PROPOSED only
│
├── 2. Emit Current State (Read Strictly From decisions.py + bus.trace)
│   ├── 2a. brief.md (1-page Framing & Rollout Brief)
│   │   ├── Stamp Export Mode, date, git commit, and README status (SEED | REFINING | FROZEN)
│   │   ├── System scope & flows, ownership map, Fidelity Table (incl. external APIs/PROPOSED)
│   │   └── Migration and cutover plan (included when modifying existing services or data)
│   │
│   ├── 2b. decisions.md (Locked ADR Log from decisions.py; empty is fine on early bailout)
│   │   └── Every LOCKED entry: id, kind, chosen option, decided_by, rationale, and rejected
│   │
│   ├── 2c. golden-fixtures/<service>.json (Dumped From Test/Bus Runs — Never Hand-Copied)
│   │   ├── Use the unified Fixture JSON format; stamp bus.trace.min_fidelity on every case
│   │   └── [!] Keep UNKNOWN outcomes out of runnable fixtures (route them to open-questions)
│   │
│   └── 2d. diagrams/<scenario>.mmd (Mermaid Sequence Diagrams Generated From bus.trace)
│       ├── Emit for happy-path, fault, and cutover runs with scenario, commit, and fidelity
│       └── Omit in DOWNGRADED mode when simulator traces are unreliable
│
├── 3. Emit Ambiguities, Open Questions & Why They Matter (open-questions.md)
│   ├── Pull all UNCONFIRMED items from decisions.py (structural forks, rules, migrations,
│   │   faults, and stubs) and link handoff/contracts/<name>.md for ASSUMED_STUB services/APIs
│   ├── Sort by impact (for example: wrong money/data > stuck workflow > migration > minor UX)
│   ├── Columns: ID | Type | Concrete Divergence | Why It Matters | Fidelity | Owner & Ask
│   └── [!] Why-It-Matters Rule: NEVER write a bare question → state the concrete consequence
│       (for example: what breaks, which migration is blocked, or what data/money harm occurs)
│
└── 4. Verification Gate Before Sharing
    ├── [✓] Mode and commit stamped in brief.md; no ASSUMED_STUB/TRANSLATED shown as verified
    ├── [✓] Every open-questions row states concrete divergence, Why It Matters, and an owner
    ├── [✓] CONVERGED: >= 1 owning engineer maps (or runs) 1 exported JSON fixture against
    │   their service contract or test in < 15 min without reading Python (else mark pending)
    └── [✓] CONVERGED or DOWNGRADED: README marked FROZEN and handoff/ declared authoritative
```

## Example `open-questions.md` Rows (Illustrative Billing Example)

| ID | Type | Concrete Divergence | Why It Matters | Fidelity | Owner & Ask |
|---|---|---|---|---|---|
| `MIG-01` | `migration` | `$100` QC order (5% GST + 9.975% QST) fails scalar `tax_type` | Blocks invoicing DDL migration and breaks per-component partial refunds across 2 services | `GROUNDED` | Product + Billing: 1:N `tax_lines` or rolled-up total? |
| `STUB-02` | `stub` (45% of cases) | Ledger refund call inferred from interview | Silent mismatch invalidates 9 of 20 locked refund scenarios | `ASSUMED_STUB` | Ledger Owner: sign `handoff/contracts/ledger.md` |
