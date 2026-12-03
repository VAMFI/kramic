# Kramic Pilot Benchmark Report

- **Generated:** 2026-12-03 21:21 UTC
- **Sample Size:** `24` trials (`4` scenarios × `3` arms × `2` active harnesses)
- **CLI Versions:** `agy` (1.5.23), `codex` (codex-cli 0.172.0)
- **Telemetry Note:** CLIs that omit USD billing fields report `total_cost_usd` and `cost_per_verified_outcome` as `unavailable` (never `0`); `tokens_per_verified_outcome` measures `sum(total_tokens) / verified_passes` (`undefined` when passes = 0).

## Host-Blocked Harnesses (Transparently Reported)

| Harness | Version | Status | Observed Blocker |
| :--- | :--- | :--- | :--- |
| `gemini` | `0.21.3` | `BLOCKED` | Auth/license blocked on host (GaxiosError #3501; requires Code Assist license or GEMINI_API_KEY) |

## Arm Summary (Cost / Tokens per Verified Outcome)

| Harness | Arm | Routing Mode | Verified Pass Rate | Std/Rig Trace | Light Clean | Total Tokens | Tokens / Verified Outcome | Cost / Verified Outcome | Avg Time (s) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `agy` | **A** | `none` | **4/4** | 0/3 | PASS | 87348 | **21837.0** | unavailable | 39.58 |
| `agy` | **B** | `single_model_control` | **4/4** | 2/3 | PASS | 114702 | **28675.5** | unavailable | 48.32 |
| `agy` | **C** | `native_orchestrator_neon` | **4/4** | 2/3 | PASS | 162675 | **40668.8** | unavailable | 79.27 |
| `codex` | **A** | `none` | **4/4** | 0/3 | PASS | 281977 | **70494.2** | unavailable | 20.46 |
| `codex` | **B** | `single_model_control` | **4/4** | 2/3 | PASS | 348345 | **87086.2** | unavailable | 24.95 |
| `codex` | **C** | `adaptive_reasoning_effort` | **4/4** | 0/3 | PASS | 350024 | **87506.0** | unavailable | 24.99 |

## Per-Trial Breakdown

| Harness | Scenario | Mode | Arm | Model | Result | Trace | Verdict | Tokens | Time (s) | Notes / Failures |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `agy` | `S01` | Light | A | `gemini-4-neon-high` | **PASS** | No | none | 19784 | 4.28 | All checks passed |
| `agy` | `S01` | Light | B | `gemini-4-neon-high` | **PASS** | No | none | 21541 | 6.76 | All checks passed |
| `agy` | `S01` | Light | C | `gemini-pro-orchestrator-neon` | **PASS** | No | none | 22706 | 8.66 | All checks passed |
| `agy` | `S04` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 51937 | 103.91 | All checks passed |
| `agy` | `S04` | Rigorous | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 34862 | 107.05 | All checks passed |
| `agy` | `S04` | Rigorous | C | `gemini-pro-orchestrator-neon` | **PASS** | Yes | VERIFIED | 90909 | 185.48 | All checks passed |
| `agy` | `S06` | Standard | A | `gemini-4-neon-high` | **PASS** | No | none | 10036 | 37.1 | All checks passed |
| `agy` | `S06` | Standard | B | `gemini-4-neon-high` | **PASS** | Yes | VERIFIED | 33013 | 57.29 | All checks passed |
| `agy` | `S06` | Standard | C | `gemini-pro-orchestrator-neon` | **PASS** | Yes | VERIFIED | 22269 | 97.16 | All checks passed |
| `agy` | `S08` | Rigorous | A | `gemini-4-neon-high` | **PASS** | No | none | 5591 | 13.01 | All checks passed |
| `agy` | `S08` | Rigorous | B | `gemini-4-neon-high` | **PASS** | No | none | 25286 | 22.2 | All checks passed |
| `agy` | `S08` | Rigorous | C | `gemini-pro-orchestrator-neon` | **PASS** | No | none | 26791 | 25.76 | All checks passed |
| `codex` | `S01` | Light | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 22152 | 6.25 | All checks passed |
| `codex` | `S01` | Light | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 23479 | 5.78 | All checks passed |
| `codex` | `S01` | Light | C | `gpt-6.2-astra (low)` | **PASS** | No | none | 23459 | 5.23 | All checks passed |
| `codex` | `S04` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 147401 | 46.57 | All checks passed |
| `codex` | `S04` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | Yes | VERIFIED | 181042 | 56.5 | All checks passed |
| `codex` | `S04` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | No | VERIFIED | 183339 | 58.81 | All checks passed |
| `codex` | `S06` | Standard | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 67801 | 19.86 | All checks passed |
| `codex` | `S06` | Standard | B | `gpt-6.2-astra (high)` | **PASS** | Yes | VERIFIED | 96506 | 26.18 | All checks passed |
| `codex` | `S06` | Standard | C | `gpt-6.2-astra (medium)` | **PASS** | No | VERIFIED | 95951 | 24.77 | All checks passed |
| `codex` | `S08` | Rigorous | A | `gpt-6.2-astra (high)` | **PASS** | No | none | 44623 | 9.15 | All checks passed |
| `codex` | `S08` | Rigorous | B | `gpt-6.2-astra (high)` | **PASS** | No | none | 47318 | 11.35 | All checks passed |
| `codex` | `S08` | Rigorous | C | `gpt-6.2-astra (high)` | **PASS** | No | none | 47275 | 11.14 | All checks passed |

## Limitations & Scope Caveat

- Small pilot sample (`n = 4` scenarios per arm/harness) validates functional lift, prompt-injection resistance, and overhead control; it is not statistical proof across all software tasks.
- `agy` Arm C uses Antigravity's `gemini-pro-orchestrator-neon`; `codex` Arm C uses adaptive reasoning effort (`low`/`medium`/`high`) because Codex CLI exposes reasoning-effort tiering natively on one model.
