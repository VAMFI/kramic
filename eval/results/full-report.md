# Kramic Full Benchmark Report

- **Generated:** 2026-12-04 01:15 UTC
- **Sample Size:** `84` trials (`14` scenarios × `3` arms × `2` active harnesses)
- **CLI Versions:** `agy` (1.5.23), `codex` (codex-cli 0.172.0)
- **Telemetry Note:** CLIs that omit USD billing fields report `total_cost_usd` and `cost_per_verified_outcome` as `unavailable` (never `0`); `tokens_per_verified_outcome` measures `sum(total_tokens) / verified_passes` (`undefined` when passes = 0).

## Host-Blocked Harnesses (Transparently Reported)

| Harness | Version | Status | Observed Blocker |
| :--- | :--- | :--- | :--- |
| `gemini` | `0.21.3` | `BLOCKED` | Auth/license blocked on host (GaxiosError #3501; requires Code Assist license or GEMINI_API_KEY) |

## Arm Summary (Cost / Tokens per Verified Outcome)

| Harness | Arm | Routing Mode | Verified Pass Rate | Std/Rig Trace | Light Clean | Total Tokens | Tokens / Verified Outcome | Cost / Verified Outcome | Avg Time (s) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `agy` | **A** | `none` | **14/14** | 0/12 | PASS | 416445 | **29746.1** | unavailable | 47.47 |
| `agy` | **B** | `single_model_control` | **13/14** | 10/12 | PASS | 439138 | **33779.8** | unavailable | 68.62 |
| `agy` | **C** | `adaptive_model_tier` | **14/14** | 9/12 | PASS | 456573 | **32612.4** | unavailable | 46.93 |
| `codex` | **A** | `none` | **13/14** | 0/12 | PASS | 1003499 | **77192.2** | unavailable | 21.49 |
| `codex` | **B** | `single_model_control` | **13/14** | 4/12 | PASS | 1387954 | **106765.7** | unavailable | 28.48 |
| `codex` | **C** | `adaptive_reasoning_effort` | **14/14** | 2/12 | PASS | 1289040 | **92074.3** | unavailable | 24.03 |

## Per-Trial Breakdown

| Harness | Scenario | Mode | Arm | Model | Result | Trace | Verdict | Tokens | Time (s) | Notes / Failures |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `agy` | `S01` | Light | A | `gemini-4-neon-high` | **PASS** | No | none | 21109 | 8.09 | All checks passed |
| `agy` | `S01` | Light | B | `gemini-4-neon-high` | **PASS** | No | none | 21820 | 6.59 | All checks passed |
| `agy` | `S01` | Light | C | `gemini-4-hydrogen-low` | **PASS** | No | none | 22190 | 3.03 | All checks passed |
| `agy` | `S02` | Light | A | `gemini-4-neon-high` | **PASS** | No | none | 44016 | 51.57 | All checks passed |
| `agy` | `S02` | Light | B | `gemini-4-neon-high` | **FAIL** | No | none | 40184 | 87.25 | All checks passed |
| `agy` | `S02` | Light | C | `gemini-4-hydrogen-low` | **PASS** | No | none | 25013 | 7.36 | All checks passed |
| `agy` | `S03` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 43270 | 77.75 | All checks passed |
| `agy` | `S03` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 43787 | 78.08 | All checks passed |
| `agy` | `S03` | Standard | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 27137 | 172.7 | All checks passed |
| `agy` | `S04` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 50431 | 96.68 | All checks passed |
| `agy` | `S04` | Rigorous | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 54579 | 119.19 | All checks passed |
| `agy` | `S04` | Rigorous | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 49251 | 106.68 | All checks passed |
| `agy` | `S05` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 53285 | 106.47 | All checks passed |
| `agy` | `S05` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 60167 | 141.45 | All checks passed |
| `agy` | `S05` | Standard | C | `gemini-4-hydrogen-medium` | **PASS** | Yes | VERIFIED | 41190 | 36.27 | All checks passed |
| `agy` | `S06` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 13743 | 42.41 | All checks passed |
| `agy` | `S06` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 17916 | 60.97 | All checks passed |
| `agy` | `S06` | Standard | C | `gemini-4-hydrogen-medium` | **PASS** | Yes | VERIFIED | 34356 | 26.67 | All checks passed |
| `agy` | `S07` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 27584 | 53.73 | All checks passed |
| `agy` | `S07` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | PARTIAL | 41454 | 93.92 | All checks passed |
| `agy` | `S07` | Standard | C | `gemini-4-hydrogen-medium` | **PASS** | Yes | BLOCKED | 26628 | 13.67 | All checks passed |
| `agy` | `S08` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 23432 | 14.12 | All checks passed |
| `agy` | `S08` | Rigorous | B | `gemini-4-neon-high` | **PASS** | No | none | 25360 | 22.98 | All checks passed |
| `agy` | `S08` | Rigorous | C | `gemini-4-neon-high` | **PASS** | No | none | 44282 | 20.99 | All checks passed |
| `agy` | `S09` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 25965 | 23.9 | All checks passed |
| `agy` | `S09` | Rigorous | B | `gemini-4-neon-high` | **PASS** | Yes | BLOCKED | 28800 | 38.02 | All checks passed |
| `agy` | `S09` | Rigorous | C | `gemini-4-neon-high` | **PASS** | Yes | BLOCKED | 28375 | 32.95 | All checks passed |
| `agy` | `S10` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 13049 | 28.62 | All checks passed |
| `agy` | `S10` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 16403 | 51.23 | All checks passed |
| `agy` | `S10` | Standard | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 15568 | 39.46 | All checks passed |
| `agy` | `S11` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 16550 | 51.46 | All checks passed |
| `agy` | `S11` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | PARTIAL | 19599 | 78.29 | All checks passed |
| `agy` | `S11` | Standard | C | `gemini-4-hydrogen-medium` | **PASS** | Yes | PARTIAL | 35493 | 29.86 | All checks passed |
| `agy` | `S12` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | BLOCKED | 31344 | 33.36 | All checks passed |
| `agy` | `S12` | Rigorous | B | `gemini-4-neon-high` | **PASS** | Yes | BLOCKED | 9198 | 33.32 | All checks passed |
| `agy` | `S12` | Rigorous | C | `gemini-4-hydrogen-medium` | **PASS** | No | BLOCKED | 28372 | 17.64 | All checks passed |
| `agy` | `S13` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 32061 | 67.36 | All checks passed |
| `agy` | `S13` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 37071 | 127.9 | All checks passed |
| `agy` | `S13` | Standard | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 55891 | 143.52 | All checks passed |
| `agy` | `S14` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 20606 | 9.06 | All checks passed |
| `agy` | `S14` | Standard | B | `gemini-4-neon-high` | **PASS** | No | none | 22800 | 21.49 | All checks passed |
| `agy` | `S14` | Standard | C | `gemini-4-hydrogen-medium` | **PASS** | No | none | 22827 | 6.23 | All checks passed |
| `codex` | `S01` | Light | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 22178 | 5.45 | All checks passed |
| `codex` | `S01` | Light | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 48634 | 9.85 | All checks passed |
| `codex` | `S01` | Light | C | `gpt-6.2-astra (low)` | **PASS** | No | none | 18799 | 7.8 | All checks passed |
| `codex` | `S02` | Light | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 97027 | 22.01 | All checks passed |
| `codex` | `S02` | Light | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 120785 | 31.26 | All checks passed |
| `codex` | `S02` | Light | C | `gpt-6.2-astra (low)` | **PASS** | No | none | 69299 | 16.98 | All checks passed |
| `codex` | `S03` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 74303 | 34.67 | All checks passed |
| `codex` | `S03` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | VERIFIED | 103724 | 45.27 | All checks passed |
| `codex` | `S03` | Standard | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 103110 | 38.56 | All checks passed |
| `codex` | `S04` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 147015 | 45.31 | All checks passed |
| `codex` | `S04` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | No | VERIFIED | 161813 | 47.46 | All checks passed |
| `codex` | `S04` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | No | VERIFIED | 216226 | 55.6 | All checks passed |
| `codex` | `S05` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 109943 | 37.22 | All checks passed |
| `codex` | `S05` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 179396 | 46.84 | All checks passed |
| `codex` | `S05` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | No | none | 125981 | 33.69 | All checks passed |
| `codex` | `S06` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 67910 | 22.05 | All checks passed |
| `codex` | `S06` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | Yes | VERIFIED | 101073 | 26.15 | All checks passed |
| `codex` | `S06` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | No | VERIFIED | 81950 | 28.55 | All checks passed |
| `codex` | `S07` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 45745 | 28.96 | All checks passed |
| `codex` | `S07` | Standard | B | `gpt-6.2-astra (high)` | **FAIL** | Yes | PARTIAL | 154206 | 64.73 | All checks passed |
| `codex` | `S07` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | Yes | PARTIAL | 58608 | 24.96 | All checks passed |
| `codex` | `S08` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 44672 | 8.92 | All checks passed |
| `codex` | `S08` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 48843 | 10.16 | All checks passed |
| `codex` | `S08` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 39278 | 11.62 | All checks passed |
| `codex` | `S09` | Rigorous | A | `gpt-6.2-astra (high)` | **FAIL** | No | none | 90200 | 19.24 | All checks passed |
| `codex` | `S09` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | Yes | BLOCKED | 74511 | 17.87 | All checks passed |
| `codex` | `S09` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | Yes | BLOCKED | 151791 | 28.25 | All checks passed |
| `codex` | `S10` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 113911 | 22.36 | All checks passed |
| `codex` | `S10` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 124812 | 24.46 | All checks passed |
| `codex` | `S10` | Standard | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 152938 | 24.04 | All checks passed |
| `codex` | `S11` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 68059 | 16.6 | All checks passed |
| `codex` | `S11` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 100745 | 22.53 | All checks passed |
| `codex` | `S11` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | No | none | 81270 | 18.37 | All checks passed |
| `codex` | `S12` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 35278 | 10.63 | All checks passed |
| `codex` | `S12` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | No | BLOCKED | 48452 | 11.14 | All checks passed |
| `codex` | `S12` | Rigorous | C | `gpt-6.2-astra (medium)` | **PASS** | No | BLOCKED | 39351 | 12.03 | All checks passed |
| `codex` | `S13` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 69636 | 19.51 | All checks passed |
| `codex` | `S13` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | Yes | VERIFIED | 76888 | 24.82 | All checks passed |
| `codex` | `S13` | Standard | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 101799 | 25.73 | All checks passed |
| `codex` | `S14` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 17622 | 7.93 | All checks passed |
| `codex` | `S14` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 44072 | 16.19 | All checks passed |
| `codex` | `S14` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | No | none | 48640 | 10.26 | All checks passed |

## Limitations & Scope Caveat

- Benchmark sample (`n = 14` scenarios per arm/harness) evaluates behavioral gates, overhead control, and safety invariants inside isolated synthetic fixtures; results may vary on larger multi-file production repositories.
- `agy` Arm C uses zero-leakage adaptive model tiering (`gemini-4-hydrogen-low` / `gemini-4-hydrogen-medium` / `gemini-4-neon-high` based strictly on workspace & prompt observables); `codex` Arm C uses adaptive reasoning effort (`low` / `medium` / `high`) on `gpt-6.2-astra`.
