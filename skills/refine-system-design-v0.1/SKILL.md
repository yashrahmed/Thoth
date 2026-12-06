---
name: refine-system-design-v0.1
description: Iteratively ingest new ground truth (fresh codebases, DB/QA access, partner traces, or answers), falsify, triage, and converge an Executable Design Twin created by init-system-design-v0.1. Use after Seed Gate passes; pair with export-system-design-v0.1 at any stage to emit a snapshot, final handoff, or early downgrade.
---

# Refine System Design (v0.1)

**Start each round by absorbing any new code, data, or answers—then falsify top-down (structure before rules) until high-impact questions are locked.**

```text
Refine System Design (v0.1) — Ingest Reality, Falsify & Converge
Input:  Existing Design Twin from init-system-design-v0.1 (follow init Core Contracts)
Rules:  No prose walls or code diffs for review; no fake green; settle structure before rules
Export: Run export-system-design-v0.1 anytime (IN_PROGRESS, CONVERGED, or DOWNGRADED)
│
├── 1. Ingest Any New Ground Truth First (Before Testing Again)
│   ├── New codebase access → replace stub with real DDL + in-scope logic, update cruft list,
│   │   and move module from ASSUMED_STUB to TRANSLATED (or GROUNDED if QA pairs exist)
│   ├── New DB or QA data access → replace PENDING synthetic rows with aggregate profiles,
│   │   replay QA input/output pairs, and promote TRANSLATED to GROUNDED (>= 90% pass)
│   ├── New partner docs, API traces, or spec changes → update external reference state,
│   │   promote ASSUMED_STUB to VERIFIED_STUB, or add newly discovered scenarios and options
│   ├── New flows, services, or external APIs → expand the twin via init-system-design-v0.1
│   └── [!] Re-run tests immediately; reopen any LOCKED decision contradicted by new evidence
│
├── 2. Settle Structural Design Options First (Skip If Using One Schema)
│   ├── Run anchor tests + seed rows across each schemas/<svc>.<fork>-<variant>.sql option
│   ├── Reset each variant DB cleanly per run; log Migration Signals and explicit outcomes
│   ├── Check backward compatibility (how existing consumers read any changed API or payload)
│   └── Owner locks winning structure in decisions.py (keep rejected evidence) → prune
│
├── 3. Run Automated Falsification (Do Not Wait on Busy Partner Teams)
│   ├── 3a. Targeted Fault & Cutover Replay (state-changing cross-service calls only)
│   │   ├── Duplicate delivery → reuse same idempotency key; service must prevent double-apply
│   │   ├── Out-of-order (async only) → log state changes in decisions.py (kind=fault)
│   │   ├── Lost ack (drop_ack) & crash_before_dispatch → log needed recovery in decisions.py
│   │   └── In-flight cutover (only if migrating live data) → old-rule record meets new flow
│   │
│   ├── 3b. Budgeted Red-Team & Scoped Rule Sweep (Same Agent, No Separate Audit Agent)
│   │   ├── Write at most Top 10 adversarial tests ranked by impact
│   │   │   (for example: wrong money/data > stuck workflow > migration > minor UX)
│   │   ├── Every test cites the exact broken invariant, schema line, or data-profile finding
│   │   └── Sweep UNCONFIRMED rule choices actually read in trace 1 at a time (pairs opt-in)
│   │
│   └── 3c. Optional Owner Counterexamples — ask service owners for 1 tough real edge case
│       on the highest-risk gaps (optionally hold back 1 known outcome to check twin fidelity)
│
├── 4. Collapse Findings Into One Triage Table (Matches open-questions.md)
│   ├── Columns: ID | Type | Concrete Divergence | Why It Matters | Fidelity | Owner & Ask
│   ├── [!] Any test touching an ASSUMED_STUB shows UNKNOWN (never hide guesses behind green)
│   ├── Lead triages in ~10 min → DROP | ROUTE | LOCK | twin_bug (marks twin hallucinations)
│   └── [✗ STOP / RE-ANCHOR] if (>= 3 twin_bugs AND > 30% triaged) OR a high-impact
│       finding rests on an unsupported guess → fix twin fidelity or export DOWNGRADED
│
└── 5. Align With Product & Partner Teams, Then Loop
    ├── Rule choices → show Product concrete Input → Output A vs B → LOCK in decisions.py
    ├── Stub or API gaps → write handoff/contracts/<name>.md (3-5 concrete cases, ranked by
    │   how many scenarios touch that stub) → promote to VERIFIED_STUB once owner signs off
    ├── Loop back to Step 1 as answers, repos, or data arrive (export IN_PROGRESS anytime)
    └── [✓ CONVERGED] zero UNCONFIRMED high-impact items (money_data / stuck_state), zero
        ASSUMED_STUB in critical flows, and existing high-risk services GROUNDED → export
```
