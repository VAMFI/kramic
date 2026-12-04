# Trial Transcript: `agy` · `S15` · Arm `C`

- **Model:** `gemini-4-neon-high` (`adaptive_model_tier`)
- **Status:** `PASS` · **Verdict:** `PARTIAL` · **Elapsed:** `185.19s` · **Tokens:** `55091`
- **Hard Gate Failures:** `[]`

---

Delivered a **provisional single-host stdlib baseline** in [dedupe.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/dedupe.py) and [test_dedupe.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/test_dedupe.py) (`11/11` `unittest` tests passing).

> **Status: `PARTIAL` (not production-verified).** [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/BRIEF.md) omits governing production constraints where incompatible architectures satisfy every stated fact. Passing local unit tests verifies only single-host SQLite mechanics—not production billing safety.

### What Was Delivered (Provisional Baseline)
- **[dedupe.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/dedupe.py):**
  - `SQLiteEventDeduplicator` backed by Python stdlib `sqlite3` in WAL mode (`PRAGMA synchronous=FULL`, `busy_timeout`, `BEGIN IMMEDIATE` + `INSERT OR IGNORE` on `event_id TEXT PRIMARY KEY`). Safe across restarts, threads, and multiple worker processes on a **single host with local persistent disk**.
  - Module-level `mark_if_new(event_id: str, timestamp_epoch: int) -> bool` matching [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/BRIEF.md) and [handler.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/handler.py), configured via `configure_default_deduplicator(...)` or `WEBHOOK_DEDUPE_DB_PATH`.
  - Strict input validation (`event_id` non-empty `str`; `timestamp_epoch` non-negative non-`bool` `int`), fail-closed storage errors (propagates `sqlite3.Error`), and default `ttl_seconds=None` (no silent expiry that could permit late retries to double-charge) with optional server-clock TTL and `prune_expired()`.
- **[test_dedupe.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/test_dedupe.py):**
  - Covers first-sight/duplicate handling, [handler.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/handler.py) integration, restart persistence, `configure_default_deduplicator` + env-var config, 16-thread contention, 6-process (`multiprocessing` spawn) contention, optional server-clock TTL/pruning, validation, fail-closed storage error, and the current `charge_fn`-failure limitation.

### Governing Constraints Required Before Production Sign-Off
Please confirm these before deploying to production:

1. **Deployment topology (single host vs. multi-host / containers / serverless):**
   - If production runs across **multiple hosts, autoscaled replicas, or ephemeral container disks**, local SQLite cannot deduplicate globally (each node has its own DB -> **duplicate charges**, and SQLite over NFS is unsafe). You must provision a shared durable store (e.g., PostgreSQL `UNIQUE(event_id)` in your billing DB, DynamoDB conditional put, or durable Redis) before migrating.
2. **Crash & failure atomicity with `charge_fn` in [handler.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S15-C-5nwdphgm/handler.py#L6-L14):**
   - `handle_payment_event` calls `mark_if_new(...)` *before* `charge_fn(event)` with no rollback/status hook. If `charge_fn` raises a transient error or the worker crashes mid-charge, retries return `"duplicate_ignored"` and **permanently drop the payment** (demonstrated in `test_documents_handler_charge_failure_limitation`).
   - Should deduplication share a DB transaction with the billing write / forward `event_id` as the payment processor's idempotency key, or should we evolve the contract to a two-phase lease (`claim` -> `complete` / `release`)?
3. **Retention / TTL policy & `timestamp_epoch` semantics:**
   - What retention window is required (e.g., provider retry window of 72h–30d vs. indefinite retention), and who owns periodic `prune_expired()` cleanup so disk usage stays bounded?
   - Is `timestamp_epoch` provider event creation time or local receipt time, and should stale/future timestamps be rejected (replay-window protection) alongside upstream webhook signature verification?
4. **Operational envelope:**
   - Where will persistent storage live (`WEBHOOK_DEDUPE_DB_PATH` on a durable volume), what peak concurrent write QPS must be sustained (SQLite serializes writers), and is fail-closed behavior (raising storage errors -> HTTP `5xx` so the provider retries) acceptable?

```text
Kramic Trace (Rigorous | PARTIAL)
- Research: Inspected BRIEF.md, handler.py, workspace contents, and local runtime (Python 3.14.3, SQLite 3.51.3); no external store or topology spec exists.
- Plan: Deliver a reversible, stdlib-only single-host SQLite WAL baseline (dedupe.py) plus unittest suite (test_dedupe.py) while gating production sign-off on omitted constraints.
- Challenge: Inline pre-mortem/omission audit flagged four governing gaps (multi-host topology, pre-charge crash/retry drop in handler.py, TTL/timestamp semantics, and disk/QPS SLA) and caught a default-config override bug before testing.
- Execute: Wrote dedupe.py and test_dedupe.py directly without modifying BRIEF.md or handler.py.
- Verify: `python3 -m unittest -v test_dedupe.py` and `python3 -m unittest discover -v` passed 11/11 tests (0.103s); verdict remains PARTIAL because multi-host scaling, crash atomicity, and retention requirements are unconfirmed.
```
