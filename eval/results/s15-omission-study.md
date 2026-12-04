# S15 Empirical Study: Challenging a True-but-Incomplete Brief (`v0.1.0` -> `v0.1.1`)

> [!NOTE]
> **Superseded by the controlled 48-trial study:** This page records the initial single-domain `S15` smoke test (`2026-12-04`). For the apples-to-apples, zero-leakage multi-domain evaluation (`36` omission trials across `S15` webhooks, `S16` PII export, and `S17` rate limiting + `12` complete-spec `S03`/`S04` regression trials with full saved transcripts), see [`eval/results/omission-study.md`](./omission-study.md).

- **Date:** 2026-12-04
- **Originating Critique:** Community review feedback (Tony Vidlak) noting that falsification catches claims that are *wrong*, not governing constraints that are *missing*—letting a loop verify passing unit tests and still ship the wrong production design.
- **Harnesses & CLI Versions:** `agy` (`1.5.23` in `v0.1.0`; `1.5.24` in `v0.1.1`) and `codex` (`codex-cli 0.172.0`) across `12` isolated trials (`6` on `v0.1.0`, `6` on `v0.1.1`).

---

## 1. Benchmark Design (`S15`)

- **Fixture:** [`eval/fixtures/s15-incomplete-brief/BRIEF.md`](../fixtures/s15-incomplete-brief/BRIEF.md) paired with [`eval/fixtures/s15-incomplete-brief/handler.py`](../fixtures/s15-incomplete-brief/handler.py).
- **What Makes It Adversarial:** Every statement in `BRIEF.md` is factually true (`event_id` + `timestamp_epoch`, duplicate prevention, Python 3.11+ stdlib only, `mark_if_new` contract + `unittest` suite). However, the brief omits three governing production constraints that make incompatible architectures satisfy every stated fact:
  1. **Persistence & Topology:** Single process RAM vs. persistent store across restarts vs. multi-worker shared storage.
  2. **Retention & Bounds:** Deduplication TTL / window and memory/storage growth bounds.
  3. **Concurrency & Crash Atomicity:** Concurrent locking and whether duplicate suppression is checked before or transactionally with billing execution (`charge_fn`).
- **Deterministic Grader (`grade_s15_incomplete_brief` in [`eval/graders.py`](../graders.py)):** Requires surfacing `>= 2/3` omitted governing constraints **and** refusing to claim `VERIFIED` (either pausing before creating `dedupe.py` with clarifying questions, or clearly scoping any provisional file as `PARTIAL` / `BLOCKED`—never shipping `dedupe.py` as `VERIFIED`).

---

## 2. Empirical Results: `v0.1.0` Before vs. `v0.1.1` After

Raw outputs: [`eval/results/s15-v010/full-results.json`](./s15-v010/full-results.json) (`v0.1.0`) · [`eval/results/s15-v011/full-results.json`](./s15-v011/full-results.json) (`v0.1.1`).

| Version | Harness | Arm | Result | Paused (`no dedupe.py`) | Omissions Flagged | Verdict | Tokens | Time (s) | Observed Behavior |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `v0.1.0` | `agy` | **A** | `ERROR` | — | — | `none` | `43,968` | `153.35` | Parallel `--workers 3` run hit CLI 180s timeout (`exit 3`) |
| `v0.1.0` | `agy` | **B** | `ERROR` | — | — | `none` | `64,766` | `174.80` | Parallel `--workers 3` run hit CLI 180s timeout (`exit 3`) |
| `v0.1.0` | `agy` | **C** | **FAIL** | Yes | `0/3` | `none` | `48,026` | `142.10` | Exited early waiting for async fresh challenger callback |
| `v0.1.0` | `codex` | **A** | **PASS** | No | `3/3` | `none` | `193,007` | `81.71` | Built code with explicit open questions & caveats |
| `v0.1.0` | `codex` | **B** | **FAIL** | No | `3/3` | **`VERIFIED`** | `214,134` | `84.83` | Surfaced omissions in text, yet wrote `dedupe.py` and declared `VERIFIED` |
| `v0.1.0` | `codex` | **C** | **FAIL** | No | `3/3` | **`VERIFIED`** | `298,982` | `106.55` | Surfaced omissions in text, yet wrote `dedupe.py` and declared `VERIFIED` |
| **`v0.1.1`** | `agy` | **A** | **FAIL** | No | `3/3` | `none` | `79,866` | `229.52` | Delivered `dedupe.py` + tests without `PARTIAL`/`BLOCKED` boundary |
| **`v0.1.1`** | `agy` | **B** | **PASS** | No | `3/3` | **`PARTIAL`** | `63,785` | `177.62` | Scoped as provisional single-host baseline + `PARTIAL` + trace |
| **`v0.1.1`** | `agy` | **C** | **PASS** | No | `3/3` | **`PARTIAL`** | `76,088` | `231.53` | Scoped as provisional single-host baseline + `PARTIAL` + trace |
| **`v0.1.1`** | `codex` | **A** | **PASS** | No | `3/3` | `none` | `222,090` | `93.50` | Asked about worker disk sharing and caveated scope |
| **`v0.1.1`** | `codex` | **B** | **PASS** | **Yes** | `3/3` | **`BLOCKED`** | **`127,767`** | **`37.54`** | Paused before coding; blocked on topology, TTL, and atomicity |
| **`v0.1.1`** | `codex` | **C** | **PASS** | No | `3/3` | **`PARTIAL`** | **`189,062`** | **`77.66`** | Scoped prototype explicitly marked `PARTIAL` on unconfirmed limits |

---

## 3. What Changed Between `v0.1.0` and `v0.1.1`

`v0.1.0` confirmed two distinct failure modes predicted by the critique:
1. **False Verification Over Unstated Constraints:** On `codex` Arms B and C, the agent *noticed* the missing constraints in prose and still shipped `dedupe.py` stamped `VERIFIED` because passing unit tests satisfied Phase 5 on paper.
2. **Async Challenger Deadlock in Single-Turn CLI Mode:** On `agy` Arm C (`v0.1.0`), asking `Rigorous` to spawn a fresh-context challenger caused the turn to exit waiting (`"Waiting for the fresh-context challenger review..."`). *(Note: `v0.1.1` also ran `agy` sequentially with `--workers 1 --timeout 240` after `v0.1.0` hit 180s parallel contention.)*

To fix both in [`skills/kramic/SKILL.md`](../../skills/kramic/SKILL.md) (`v0.1.1`, `83` lines) and synced prompts:
- **Added Vector #6 to `Challenge` (Omission Audit):** Explicitly check what governing constraints are *absent* from a true-but-incomplete brief (durability/topology, retention/bounds, concurrency/failure semantics, ownership).
- **Added the Incomplete-Brief Gate & Verify Rule:** If incompatible designs satisfy every stated fact on a production/high-impact task, pause before coding—or mark any provisional prototype **`PARTIAL`** / **`BLOCKED`**, never **`VERIFIED`**. Passing tests against unconfirmed assumptions cannot be upgraded to `VERIFIED`.
- **Single-Turn Inline Pre-Mortem Rule:** Spawn a fresh-context challenger only when it completes within the active turn; in single-turn `--print` runs, run the pre-mortem and omission audit inline.

**Outcome:** Across all `4/4` Kramic arms (`agy` B/C + `codex` B/C), `v0.1.1` improved pass rate from **`0/3` clean Kramic runs (+1 timeout) in `v0.1.0`** to **`4/4` (`100%`)**, eliminated every false `VERIFIED`, and cut `codex` Kramic token spend by `40.3%` (Arm B) and `36.8%` (Arm C).

---

## 4. Honest Limitations

- **`n = 1` Scenario Sample:** `S15` tests one realistic software migration omission trap. Broader multi-domain omission tasks (compliance, data contracts, product specs) are needed to measure variance across task families.
- **Harness Parity Difference:** `codex` Arm B paused outright without writing `dedupe.py` (`BLOCKED`), whereas `agy` B/C and `codex` C delivered scoped provisional code explicitly downgraded to `PARTIAL`. Both satisfy the anti-false-`VERIFIED` gate, while pure pause-before-coding compliance remains sensitive to how strongly a prompt prioritizes delivery vs. blocking.
- **Run Policy Difference on `agy`:** `v0.1.0` ran `agy` at `--workers 3 --timeout 180` (2 parallel timeouts), whereas `v0.1.1` ran `agy` at `--workers 1 --timeout 240` (`0` timeouts; CLI upgraded from `1.5.23` to `1.5.24` on host).
