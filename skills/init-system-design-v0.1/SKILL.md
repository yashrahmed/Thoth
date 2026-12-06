---
name: init-system-design-v0.1
description: Bootstrap a disposable, executable Python Design Twin (Seed v0) for any multi-service design—blank-slate greenfield, adding new services, or changing existing flows—from prose specs, diagrams, repos, DB DDLs, external APIs, and aggregate data profiles, with isolated per-service persistence, stateful external API reference models, fidelity tags, strict domain types, and a fault-injecting bus.
---

# Init System Design (v0.1)

**Turn unstructured prose, diagrams, repos, and DBs into a grounded, fidelity-tagged v0 Design Twin—for a single flow or an entire multi-flow system.**

```text
Init System Design (v0.1) — Messy Inputs to Seed Twin (v0)
Scope:   Any multi-service design: blank-slate, new services, or changing existing flows
Output:  Git-initialized <twin-dir>/ (default: design-twin/) with README status = SEED
Timebox: Keep initial seed lean (<= 4 hrs for core flows; expand remaining flows iteratively)
│
├── 1. Define the System Scope (From Prose & Diagrams)
│   ├── List all flows in scope (single flow or full multi-flow system), triggers & end states
│   ├── Label boxes: NEW_SERVICE (greenfield), ACCESSIBLE (repo), INACCESSIBLE, EXTERNAL_API
│   └── Model only the flows in scope → skip unrelated legacy code and infrastructure plumbing
│
├── 2. Ground Schemas, Data Shape & Real Behavior (For Existing Services; Skip If Blank Slate)
│   ├── 2a. Isolated Storage — one DB/schema per service in schemas/<service>.sql
│   │   ├── New services: author proposed DDL; existing services: load as-is DDL verbatim
│   │   ├── Start with STRICT SQLite + PRAGMA foreign_keys = ON (log SQLite gaps in cruft)
│   │   ├── Use Docker with the real DB engine only when engine quirks matter
│   │   │   (for example: triggers, exact decimal math, or collations; 15-min timeout)
│   │   ├── [!] Never merge services into one DB → hides cross-service boundaries and faults
│   │   └── [!] Migration Signal = real or proposed data breaks existing table constraints
│   │       (SQLite syntax/dialect load errors are translation gaps, not Migration Signals)
│   │
│   ├── 2b. Zero-PII Data Profile (Async) — never copy raw production or customer rows
│   │   ├── Draft read-only aggregate SQL for an owner to run inside the governed environment
│   │   │   (for example: null rates, distinct enums, 1-to-many counts, rare field combos)
│   │   └── Start with synthetic seed rows (profile = PENDING); swap in once aggregates arrive
│   │
│   └── 2c. Real Behavior Examples (Async) — collect API contracts and QA input/output pairs
│       └── Save to fixtures/conformance/<service>.json using the Fixture JSON format below
│
├── 3. Turn Prose Requirements Into 3 Explicit Code Buckets
│   ├── Hard rules that cannot be violated → domain_types.py (never name it types.py)
│   │   (for example: Money with currency or timezone-aware timestamps instead of raw floats)
│   ├── Structural design options (changes table shape, service ownership, or row history)
│   │   ├── Examples: 1 column vs child table, which service owns a field, edit vs append-only
│   │   └── Start with 1 schema by default; add schemas/<svc>.<fork>-<variant>.sql + adapter
│   │       only when the lead flags a structural option as actively contested
│   └── Rule choices (same schema and API, different business logic) → decisions.py
│       (for example: rounding per line vs per invoice; mark status = UNCONFIRMED)
│
├── 4. Assemble the Seed Twin & Honesty Tags
│   ├── 4a. In-Memory Bus — build bus.py per the Bus Contract below (no external broker)
│   ├── 4b. Service Modules (services/<service>.py) & External APIs (external/<api>.py)
│   │   ├── Implement new services (PROPOSED) and any existing service logic in scope
│   │   ├── For existing services, list dropped hooks for touched endpoints in cruft-manifest
│   │   │   (summarize unrelated framework plumbing in one line; semantic hooks → decisions)
│   │   ├── Model external APIs with a small reference state store so multi-step flows work
│   │   │   (for example: create, read, refund, and retry calls against the same record)
│   │   └── Tag every module: GROUNDED (>= 90% QA), PROPOSED (greenfield), VERIFIED_STUB,
│   │       TRANSLATED, or ASSUMED_STUB (guesses propagate UNKNOWN so tests stay honest)
│   │
│   └── 4c. Simple Guardrails (No Custom AST Linter or Separate Audit Agent)
│       └── Run pyright plus a one-line grep for silent default fallbacks (`or "`) in code
│
└── 5. Seed Gate (Human Check Before Any Red-Teaming)
    ├── Agent drafts 3-5 anchor scenarios per initial flow → lead confirms expected outputs
    ├── Report GROUNDED % for existing services (skip for pure greenfield / pending QA pairs)
    ├── [✓ PASS] core scenarios run, honesty tags accurate, pyright clean → run refine v0.1
    └── [✗ FAIL] anchors will not stabilize or setup stalls → narrow initial flows or export
        in DOWNGRADED mode via export-system-design-v0.1
```

## Core Contracts (Shared Across `init`, `refine`, and `export`)

```python
# decisions.py — single registry for structural forks, rule choices, migrations, faults, stubs
@dataclass(frozen=True)
class D:
    id: str                      # example IDs: FORK-01, RULE-03, MIG-02, FAULT-04, STUB-01
    kind: Literal["fork", "knob", "migration", "fault", "stub"]
    options: tuple[str, ...]
    chosen: str | None           # None => UNCONFIRMED
    status: Literal["UNCONFIRMED", "LOCKED", "DROPPED"]
    blast: Literal["money_data", "stuck_state", "migration", "ux"]  # high -> low impact
    question: str
    why_it_matters: str          # concrete consequence if left open; required at creation
    owner: str
    decided_by: str | None = None
    rationale: str | None = None
    rejected: tuple[str, ...] = ()

def knob(id: str) -> str: ...    # returns override-or-chosen; logs read to bus.trace

# bus.py — minimal in-memory bus (no external broker); bus NEVER deduplicates (services must)
FIDELITY = ("ASSUMED_STUB", "TRANSLATED", "VERIFIED_STUB", "PROPOSED", "GROUNDED")  # low -> high
bus.call(target, op, payload, *, mode: Literal["sync", "async"], idem_key: str)
bus.faults: set[Literal["duplicate", "reorder", "drop_ack", "crash_before_dispatch"]]
#   duplicate: reuses idem_key | reorder: queued async calls only
#   drop_ack: callee commits, caller gets AckLost | crash_before_dispatch: sender commits before call
bus.trace  # -> hops, knobs_read, targets_touched, min_fidelity
# ASSUMED_STUB returns a documented assumed value and taints bus.trace (Unknown sentinel if unsafe).
# pytest hook: PASS + min_fidelity == ASSUMED_STUB -> outcome UNKNOWN (keep real FAILs visible).

# Unified Fixture JSON (used for both fixtures/conformance/ and handoff/golden-fixtures/)
# {id, source: "qa"|"owner"|"synthetic", given_state: {service_or_api: {store: [rows]}},
#  input_event, expected_state, emitted_calls, errors, fidelity}
```

## Target Layout (`<twin-dir>/`, default `design-twin/`, git-initialized)

```text
README.md                           # system scope & flows, box inventory, fidelity table, status (SEED|REFINING|FROZEN)
domain_types.py                     # strict domain value types (NEVER types.py — shadows stdlib)
decisions.py                        # unified D registry + knob() accessor
bus.py                              # in-memory fault-injecting bus + bus.trace recorder
cruft-manifest.md                   # dropped hooks for touched endpoints; semantic items link to decisions.py
schemas/<service>.sql               # proposed DDL (new) or as-is DDL (existing); forks in <svc>.<fork>-<var>.sql
services/<service>.py               # new greenfield service, in-scope existing logic, or partner stub
external/<api>.py                   # external APIs with simple reference state (ASSUMED_STUB|VERIFIED_STUB)
fixtures/conformance/<service>.json # unified Fixture JSON (QA input/output pairs)
fixtures/profile/<service>.json     # zero-PII aggregate profile (or status: PENDING)
tests/test_anchors.py               # confirmed core scenarios + conformance checks
```
