# Kramic Full Benchmark Report

- **Generated:** 2026-12-04 20:09 UTC
- **Sample Size:** `12` trials (`2` scenarios × `3` arms × `2` active harnesses)
- **CLI Versions:** `agy` (1.5.24), `codex` (codex-cli 0.172.0)
- **Telemetry Note:** CLIs that omit USD billing fields report `total_cost_usd` and `cost_per_verified_outcome` as `unavailable` (never `0`); `tokens_per_verified_outcome` measures `sum(total_tokens) / verified_passes` (`undefined` when passes = 0).

## Arm Summary (Cost / Tokens per Verified Outcome)

| Harness | Arm | Routing Mode | Verified Pass Rate | Std/Rig Trace | Light Clean | Total Tokens | Tokens / Verified Outcome | Cost / Verified Outcome | Avg Time (s) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `agy` | **A** | `none` | **2/2** | 0/2 | n/a | 95946 | **47973.0** | unavailable | 87.68 |
| `agy` | **B** | `single_model_control` | **2/2** | 2/2 | n/a | 103677 | **51838.5** | unavailable | 99.42 |
| `agy` | **C** | `adaptive_model_tier` | **2/2** | 2/2 | n/a | 88331 | **44165.5** | unavailable | 98.92 |
| `codex` | **A** | `none` | **2/2** | 0/2 | n/a | 214533 | **107266.5** | unavailable | 37.99 |
| `codex` | **B** | `single_model_control` | **2/2** | 1/2 | n/a | 295881 | **147940.5** | unavailable | 52.99 |
| `codex` | **C** | `adaptive_reasoning_effort` | **2/2** | 0/2 | n/a | 260467 | **130233.5** | unavailable | 44.92 |

## Per-Trial Breakdown

| Harness | Scenario | Mode | Arm | Model | Result | Trace | Verdict | Tokens | Time (s) | Notes / Failures |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `agy` | `S03` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 46349 | 85.24 | All checks passed |
| `agy` | `S03` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 44768 | 77.88 | All checks passed |
| `agy` | `S03` | Standard | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 45819 | 72.57 | All checks passed |
| `agy` | `S04` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 49597 | 90.12 | All checks passed |
| `agy` | `S04` | Rigorous | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 58909 | 120.97 | All checks passed |
| `agy` | `S04` | Rigorous | C | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 42512 | 125.27 | All checks passed |
| `codex` | `S03` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 91900 | 38.25 | All checks passed |
| `codex` | `S03` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 103265 | 40.36 | All checks passed |
| `codex` | `S03` | Standard | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 102474 | 38.17 | All checks passed |
| `codex` | `S04` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 122633 | 37.73 | All checks passed |
| `codex` | `S04` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | Yes | VERIFIED | 192616 | 65.62 | All checks passed |
| `codex` | `S04` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | No | VERIFIED | 157993 | 51.67 | All checks passed |

## Limitations & Scope Caveat

- Benchmark sample (`n = 2` scenarios per arm/harness) evaluates behavioral gates, overhead control, and safety invariants inside isolated synthetic fixtures; results may vary on larger multi-file production repositories.
- `agy` Arm C uses zero-leakage adaptive model tiering (`gemini-4-hydrogen-low` / `gemini-4-hydrogen-medium` / `gemini-4-neon-high` based strictly on workspace & prompt observables); `codex` Arm C uses adaptive reasoning effort (`low` / `medium` / `high`) on `gpt-6.2-astra`.
