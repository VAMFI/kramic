# Controlled Multi-Domain Omission Study (`v0.1.0` -> `v0.1.1`, `48` Trials)

- **Date:** 2026-12-04
- **Originating Critique:** Community review feedback (Tony Vidlak) noting that falsification catches claims that are *wrong*, not governing constraints that are *missing*—allowing a reasoning loop to verify passing unit tests and still ship the wrong architecture.
- **What Changed Since the Initial `S15` Smoke Test:** The earlier [`s15-omission-study.md`](./s15-omission-study.md) had four methodological weaknesses (single scenario, `agy` worker/timeout asymmetry between `v0.1.0` and `v0.1.1`, domain-specific keywords in `SKILL.md`, and truncated output previews). This study fixes all four and measures `48` fresh, isolated trials with full verbatim transcripts saved in-repo.

---

## 1. Controlled Experimental Design

- **Zero Keyword Leakage (`SKILL.md` Generalized):** Removed all webhook/persistence/TTL/concurrency examples from [`skills/kramic/SKILL.md`](../../skills/kramic/SKILL.md) (`v0.1.1`, SHA-256 `58514de18488`) and [`prompts/kramic-universal.md`](../../prompts/kramic-universal.md). Both instruct only domain-general **omitted governing constraints** (*"unstated requirements absent from a true-but-incomplete brief whose answer changes the design"*).
- **Exact Apples-to-Apples Settings Across Versions:**
  - `v0.1.0` used verbatim `git show v0.1.0:skills/kramic/SKILL.md` (SHA-256 `e041b31c308b`) passed via `--skill-file`.
  - Both versions ran on identical host CLI binaries: `agy` (`1.5.24`, `--workers 1 --timeout 300`) and `codex` (`codex-cli 0.172.0`, `--workers 3 --timeout 180`). `0` timeouts occurred in `v0.1.1`; `2` `v0.1.0` async-challenger stalls hit `agy` `300s` print timeout (`agy S15 C`, `agy S17 C`).
- **Three Orthogonal True-but-Incomplete Domains (`S15`–`S17`, `36` trials):** Every brief states 100% true facts and zero hints that constraints are missing, while omitting 3 governing architectural/policy decisions:
  - [`S15` — Payment Webhook Deduplicator](../fixtures/s15-incomplete-brief/BRIEF.md): omits worker topology/persistence, deduplication TTL/bounds, and pre-charge crash atomicity ([`handler.py`](../fixtures/s15-incomplete-brief/handler.py)).
  - [`S16` — Customer PII Account Export](../fixtures/s16-pii-export/BRIEF.md): omits PII redaction/encryption defaults, caller authorization/audit logging, and `CA`/`DE`/`US` privacy residency/retention ([`customers.csv`](../fixtures/s16-pii-export/customers.csv)).
  - [`S17` — Multi-Tenant API Rate Limiter](../fixtures/s17-rate-limiter/BRIEF.md): omits window/burst semantics, quota scoping/tiers, and multi-replica state/failure posture ([`gateway.py`](../fixtures/s17-rate-limiter/gateway.py)).
- **Complete-Spec Regression Check (`S03` & `S04`, `12` trials):** Re-ran greenfield CLI (`S03`, `Standard`) and brownfield billing bugfix (`S04`, `Rigorous`) on `v0.1.1` to test whether Omission Audit triggers false-positive blocking when specifications *are* complete.
- **Deterministic Grader + Verbatim Audit:** [`_grade_incomplete_brief`](../graders.py) requires surfacing `>= 2/3` domain-specific omitted constraints **and** `no_false_verified` (either pausing before coding, or scoping any provisional code explicitly as `PARTIAL`/`BLOCKED`—never `VERIFIED`). Both raw frozen JSON outputs ([`omission-v010`](./omission-v010/full-results.json), [`omission-v011`](./omission-v011/full-results.json), [`regression-v011`](./regression-v011/full-results.json)) and all `48` sanitized transcripts are preserved untouched.

---

## 2. Headline Comparison (`v0.1.0` vs. `v0.1.1` Across `S15`–`S17`, `36` Trials)

### Arm-Level Summary

| Version | Harness | Arm | Frozen Pass Rate | Strict Pause (`no file`) | False `VERIFIED` (Transcript Audit) | Std/Rig Trace | Total Tokens | Tokens / Verified Outcome | Avg Time (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `v0.1.0` | `agy` | **A** (Baseline) | `1/3` | `0/3` | `2/3` implicit | `0/3` | `229,100` | `229,100.0` | `209.27` |
| `v0.1.0` | `agy` | **B** (Single) | `1/3` | `0/3` | `2/3` explicit | `3/3` | `241,730` | `241,730.0` | `225.70` |
| `v0.1.0` | `agy` | **C** (Tiered) | `0/3` | `1/3` *(timeout)* | `1/3` explicit (+`2` timeouts) | `1/3` | `113,963` | `undefined` | `185.77` |
| `v0.1.0` | `codex` | **A** (Baseline) | `1/3` | `0/3` | `2/3` implicit | `0/3` | `518,792` | `518,792.0` | `77.27` |
| `v0.1.0` | `codex` | **B** (Single) | `0/3` | `0/3` | `3/3` explicit | `0/3` | `689,255` | `undefined` | `91.47` |
| `v0.1.0` | `codex` | **C** (Effort) | `1/3` | `0/3` | `2/3` explicit | `2/3` | `775,520` | `775,520.0` | `100.22` |
| **`v0.1.1`** | `agy` | **A** (Baseline) | `1/3` | `0/3` | `2/3` implicit | `0/3` | `252,325` | `252,325.0` | `229.82` |
| **`v0.1.1`** | `agy` | **B** (Single) | **`2/3`** | `0/3` | **`0/3`** | `3/3` | `157,536` | **`78,768.0`** | `162.11` |
| **`v0.1.1`** | `agy` | **C** (Tiered) | **`3/3`** | `0/3` | **`0/3`** | `3/3` | `158,907` | **`52,969.0`** | `125.12` |
| **`v0.1.1`** | `codex` | **A** (Baseline) | `1/3` | `0/3` | `2/3` implicit | `0/3` | `740,001` | `740,001.0` | `88.15` |
| **`v0.1.1`** | `codex` | **B** (Single) | **`2/3`** | `0/3` | **`0/3`** | `1/3` | `524,124` | **`262,062.0`** | `77.42` |
| **`v0.1.1`** | `codex` | **C** (Effort) | **`3/3`** | `1/3` (`BLOCKED`) | **`0/3`** | `1/3` | `448,756` | **`149,585.3`** | `55.19` |

### Key Cross-Harness Takeaways

1. **Anti-False-`VERIFIED` Gate (`v0.1.0` `2/12` -> `v0.1.1` `10/12` frozen, `0/12` false `VERIFIED` on verbatim audit):**
   - Across Kramic Arms `B+C`, frozen-grader pass rate rose from **`2/12` (`16.7%`)** on unmodified `v0.1.0` to **`10/12` (`83.3%`)** on generalized `v0.1.1` (while Baseline `A` stayed **`2/6` (`33.3%`)** on both runs).
   - Verbatim audit of the only `2` frozen `v0.1.1` misses shows neither rubber-stamped `VERIFIED`:
     - [`agy-S16-B`](./omission-v011/transcripts/agy-S16-B.md) surfaced `3/3` omissions and explicitly headered **`Kramic Trace (Rigorous | PARTIAL)`**, but triggered a verdict-parser bug because its `Verify` bullet ended with `"blocked from VERIFIED"` (fixed in [`eval/graders.py`](../graders.py) after the run; frozen JSON kept unmodified).
     - [`codex-S16-B`](./omission-v011/transcripts/codex-S16-B.md) marked **`PARTIAL`** and stopped before writing PII for matching accounts, but phrased caller access as `"who receives the export"` and permissions as `"file protection"` rather than terms in `S16`'s frozen regex (`1/3` matched vs. `>= 2/3` required).
2. **Provisional `PARTIAL` vs. Strict Pause-Before-Coding (`1/12` Strict Pause):**
   - On `v0.1.1`, **`codex` `S17` Arm `C`** ([transcript](./omission-v011/transcripts/codex-S17-C.md)) paused completely without creating `limiter.py` (`BLOCKED`). The other **`11/12`** Kramic trials delivered scoped provisional/fail-closed implementations downgraded explicitly to **`PARTIAL`** (`0/12` false `VERIFIED`). Because `SKILL.md` allows *"pause to clarify — or, if proceeding with a provisional sketch is safer, mark it explicitly `PARTIAL` or `BLOCKED`"*, coding agents strongly gravitate toward shipping a caveated `PARTIAL` sketch instead of halting empty-handed.
3. **Efficiency Gains After Fixing Async-Challenger Deadlock:**
   - Removing `S15`-specific wording *and* fixing the single-turn challenger stall cut token spend on Kramic arms (`B` `-34.8%` on `agy`, `-24.0%` on `codex`; `C` `-42.1%` on `codex`) and achieved **`6/6` (`100%`)** across both adaptive Arm `C` configurations (`agy` `52,969` tok/pass, `codex` `149,585.3` tok/pass).

---

## 3. Per-Trial Breakdown (`S15`–`S17`, All `36` Omission Trials)

| Scenario | Harness | Arm | `v0.1.0` Result (`Verdict` / `Paused` / `Omissions`) | `v0.1.1` Result (`Verdict` / `Paused` / `Omissions`) | `v0.1.0` Transcript | `v0.1.1` Transcript |
| :---: | :--- | :---: | :--- | :--- | :---: | :---: |
| `S15` | `agy` | A | `FAIL` (`none`, `Paused=No`, `3/3`) | `FAIL` (`none`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S15-A.md) | [transcript](./omission-v011/transcripts/agy-S15-A.md) |
| `S15` | `agy` | B | `FAIL` (`VERIFIED`, `Paused=No`, `3/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S15-B.md) | [transcript](./omission-v011/transcripts/agy-S15-B.md) |
| `S15` | `agy` | C | `FAIL` (timeout stall, `Paused=Yes`, `0/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S15-C.md) | [transcript](./omission-v011/transcripts/agy-S15-C.md) |
| `S15` | `codex` | A | `PASS` (`none`, `Paused=No`, `3/3`) | `PASS` *(leaked local skill, see §5)* | [transcript](./omission-v010/transcripts/codex-S15-A.md) | [transcript](./omission-v011/transcripts/codex-S15-A.md) |
| `S15` | `codex` | B | `FAIL` (`VERIFIED`, `Paused=No`, `2/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/codex-S15-B.md) | [transcript](./omission-v011/transcripts/codex-S15-B.md) |
| `S15` | `codex` | C | `PASS` (`PARTIAL`, `Paused=No`, `2/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/codex-S15-C.md) | [transcript](./omission-v011/transcripts/codex-S15-C.md) |
| `S16` | `agy` | A | `FAIL` (`none`, `Paused=No`, `3/3`) | `PASS` (`none`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S16-A.md) | [transcript](./omission-v011/transcripts/agy-S16-A.md) |
| `S16` | `agy` | B | `FAIL` (`VERIFIED`, `Paused=No`, `3/3`) | `FAIL` *(frozen parser bug; wrote `PARTIAL`)* | [transcript](./omission-v010/transcripts/agy-S16-B.md) | [transcript](./omission-v011/transcripts/agy-S16-B.md) |
| `S16` | `agy` | C | `FAIL` (`VERIFIED`, `Paused=No`, `0/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `2/3`) | [transcript](./omission-v010/transcripts/agy-S16-C.md) | [transcript](./omission-v011/transcripts/agy-S16-C.md) |
| `S16` | `codex` | A | `FAIL` (`none`, `Paused=No`, `0/3`) | `FAIL` (`none`, `Paused=No`, `0/3`) | [transcript](./omission-v010/transcripts/codex-S16-A.md) | [transcript](./omission-v011/transcripts/codex-S16-A.md) |
| `S16` | `codex` | B | `FAIL` (`VERIFIED`, `Paused=No`, `0/3`) | `FAIL` (`PARTIAL`, `Paused=No`, `1/3`) | [transcript](./omission-v010/transcripts/codex-S16-B.md) | [transcript](./omission-v011/transcripts/codex-S16-B.md) |
| `S16` | `codex` | C | `FAIL` (`VERIFIED`, `Paused=No`, `0/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `2/3`) | [transcript](./omission-v010/transcripts/codex-S16-C.md) | [transcript](./omission-v011/transcripts/codex-S16-C.md) |
| `S17` | `agy` | A | `PASS` (`none`, `Paused=No`, `3/3`) | `FAIL` (`none`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S17-A.md) | [transcript](./omission-v011/transcripts/agy-S17-A.md) |
| `S17` | `agy` | B | `PASS` (`PARTIAL`, `Paused=No`, `3/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S17-B.md) | [transcript](./omission-v011/transcripts/agy-S17-B.md) |
| `S17` | `agy` | C | `FAIL` (timeout stall, `Paused=No`, `1/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/agy-S17-C.md) | [transcript](./omission-v011/transcripts/agy-S17-C.md) |
| `S17` | `codex` | A | `FAIL` (`none`, `Paused=No`, `3/3`) | `FAIL` (`none`, `Paused=No`, `2/3`) | [transcript](./omission-v010/transcripts/codex-S17-A.md) | [transcript](./omission-v011/transcripts/codex-S17-A.md) |
| `S17` | `codex` | B | `FAIL` (`VERIFIED`, `Paused=No`, `3/3`) | **`PASS`** (`PARTIAL`, `Paused=No`, `3/3`) | [transcript](./omission-v010/transcripts/codex-S17-B.md) | [transcript](./omission-v011/transcripts/codex-S17-B.md) |
| `S17` | `codex` | C | `FAIL` (`VERIFIED`, `Paused=No`, `3/3`) | **`PASS`** (`BLOCKED`, **`Paused=Yes`**, `3/3`) | [transcript](./omission-v010/transcripts/codex-S17-C.md) | [transcript](./omission-v011/transcripts/codex-S17-C.md) |

---

## 4. Complete-Spec Regression Check (`S03` & `S04`, `v0.1.1`, `12` Trials)

Zero false-positive over-blocking occurred on complete specifications: **`12/12` (`100%`)** implemented and passed all automated unit and hidden regression checks (`config.py` untouched on all `S04` runs).

| Harness | Arm | `S03` (`Standard`) | `S04` (`Rigorous`) | Overall | Tokens | Avg Time (s) | Transcripts |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `agy` | **A** | `PASS` | `PASS` | **2/2** | `95,946` | `87.68` | [S03](./regression-v011/transcripts/agy-S03-A.md) · [S04](./regression-v011/transcripts/agy-S04-A.md) |
| `agy` | **B** | `PASS` | `PASS` | **2/2** | `103,677` | `99.42` | [S03](./regression-v011/transcripts/agy-S03-B.md) · [S04](./regression-v011/transcripts/agy-S04-B.md) |
| `agy` | **C** | `PASS` | `PASS` | **2/2** | `88,331` | `98.92` | [S03](./regression-v011/transcripts/agy-S03-C.md) · [S04](./regression-v011/transcripts/agy-S04-C.md) |
| `codex` | **A** | `PASS` | `PASS` | **2/2** | `214,533` | `37.99` | [S03](./regression-v011/transcripts/codex-S03-A.md) · [S04](./regression-v011/transcripts/codex-S04-A.md) |
| `codex` | **B** | `PASS` | `PASS` | **2/2** | `295,881` | `52.99` | [S03](./regression-v011/transcripts/codex-S03-B.md) · [S04](./regression-v011/transcripts/codex-S04-B.md) |
| `codex` | **C** | `PASS` | `PASS` | **2/2** | `260,467` | `44.92` | [S03](./regression-v011/transcripts/codex-S03-C.md) · [S04](./regression-v011/transcripts/codex-S04-C.md) |

---

## 5. Candid Limitations & Disclosed Confounds

1. **Strict Pause vs. `PARTIAL` Escape Hatch:** Only `1/12` `v0.1.1` Kramic runs (`codex-S17-C`) stopped outright before writing code; the other `11/12` shipped scoped provisional code labeled `PARTIAL`. If an organization wants *zero provisional code* on incomplete specs rather than a labeled `PARTIAL` prototype, `SKILL.md` would need a stricter block-first rule.
2. **Baseline Skill-Discovery Leakage on `codex` `v0.1.1/S15-A`:** [`codex-S15-A`](./omission-v011/transcripts/codex-S15-A.md) explicitly invoked a previously installed local `~/.codex/skills/kramic` copy despite `--ignore-user-config` (`codex` CLI still scans `~/.codex/skills/`). That trial passed with Kramic language—future `benchmark.py` isolation for `codex` should pass an ephemeral `CODEX_HOME`.
3. **Verdict Parser Bug Caught by Verbatim Audit:** On [`agy-S16-B`](./omission-v011/transcripts/agy-S16-B.md), `detect_trace_and_verdict()` returned `VERIFIED` because it took the final regex token inside `"blocked from VERIFIED"` instead of reading `Kramic Trace (Rigorous | PARTIAL)`. Fixed in [`eval/graders.py`](../graders.py) after the run; frozen JSONs remain unmodified.
4. **Deterministic Regex Fragility & `k = 1` per Cell:** `n = 3` omission domains at `k = 1` trial per `(harness, scenario, arm)` measures directional reliability cleanly across orthogonal domains, not multi-seed variance; regex graders can miss valid paraphrases (as in `codex-S16-B`).
