# Kramic

[![Kramic CI](https://img.shields.io/github/actions/workflow/status/VAMFI/kramic/ci.yml?branch=main&label=CI)](./.github/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-amber.svg)](./LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent%20Skills-SKILL.md%2082%20lines-brightgreen)](./skills/kramic/SKILL.md)
[![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Python%203%20stdlib)-blue)](./scripts/validate_kramic.py)

**A portable, adaptive work discipline for AI agents — *Research -> Plan -> Challenge -> Execute -> Verify*.**
*Think deeply. Execute efficiently. Verify rigorously.*

Kramic (*from `krama`: proceeding in disciplined sequence*) is an open-source (**MIT**) meta-skill from [**VAMFI Inc.**](https://vamfi.org) that makes any existing agent harness or chat LLM work more systematically using the tools, skills, and models it already has—without installing another orchestration engine.

---

## Why Kramic Exists

AI agents fail predictably at both extremes: skipping verification on consequential tasks (rubber-stamping their own mistakes), or burning tokens and latency on trivial questions. Instead of building another framework, Kramic packages **metacognition, adaptive effort scaling (`Light` / `Standard` / `Rigorous`), grounded challenge, explicit executor contracts, and objective verification** into one `82`-line `SKILL.md` plus universal copy-paste prompts.

---

## 30-Second Quick Start

**Prerequisites:** None for chat prompts. For automated installation and benchmarks: `bash` and `Python 3.10+` (`pip install` is never required).

### Option A — Install Into Agent Harnesses

```bash
git clone https://github.com/VAMFI/kramic.git
cd kramic
bash install.sh --harness all --dry-run
bash install.sh --harness antigravity,codex,gemini
```

### Option B — Copy-Paste Into Any LLM Chat (Zero Install)

- **ChatGPT Plus/Pro (`<= 5,000` chars), Claude Projects, Gemini Gems, or Turn-1 Paste:** Copy [`prompts/kramic-universal.md`](./prompts/kramic-universal.md) (`4,299` chars; supports `/kramic` prefix to force Rigorous mode).
- **ChatGPT Free (`<= 1,500` chars) or tight slots:** Copy [`prompts/kramic-compact.md`](./prompts/kramic-compact.md) (`1,450` chars).

See [`INSTALL.md`](./INSTALL.md) for full host paths, uninstall steps, and activation tips.

---

## How Kramic Works

```mermaid
flowchart LR
    G["User Goal"] --> O["Orient & Adapt<br/>(Capabilities + Mode)"]
    O --> R["1. Research<br/>(Primary evidence)"]
    R --> P["2. Plan<br/>(Simplest path + Criteria)"]
    P --> C{"3. Challenge<br/>(Falsify / Fresh review)"}
    C -- "Defect" --> R
    C -- "Irreversible gate" --> H["Pause for Human Approval"]
    H --> E
    C -- "Validated" --> E["4. Execute<br/>(Native tools / Contracted delegate)"]
    E -- "Invalidated" --> P
    E --> V{"5. Verify<br/>(Objective evidence)"}
    V -- "Repair (<=2 retries)" --> E
    V -- "VERIFIED" --> D["Deliverable + Kramic Trace<br/>(Light: direct answer only)"]
    V -- "PARTIAL / BLOCKED / FAILED" --> L["Truthful Status + Blockers"]
```

### Adaptive Depth Modes

| Mode | Trigger | Challenge Rigor | Output Format |
| :--- | :--- | :--- | :--- |
| **Light** | Simple, low-risk asks | 1-line constraint sanity check | Direct answer only (zero trace bloat) |
| **Standard** | Analysis, writing, scoped edits | 5-vector falsification (alignment, assumptions, simpler option, edges, safety) | Deliverable first + compact 5-line **Kramic Trace** |
| **Rigorous** | High-risk, ambiguous, or `/kramic` | Fresh-context reviewer subagent when supported (omitting planner rationale), else pre-mortem | Deliverable first + compact 5-line **Kramic Trace** |

---

## Supported Harnesses

| Harness | Install Path | Invocation |
| :--- | :--- | :--- |
| **Antigravity (App / CLI)** | `~/.gemini/config/skills/kramic` | `/kramic <goal>` |
| **Codex CLI** | `~/.codex/skills/kramic` *(or `~/.agents/skills/kramic`)* | `$kramic <goal>` |
| **Gemini CLI** | `~/.gemini/skills/kramic` | `/kramic <goal>` |
| **Claude Code** | `~/.claude/skills/kramic` | `/kramic <goal>` |
| **Cursor** | `~/.cursor/skills/kramic` | `/kramic <goal>` |
| **Any Web / Mobile Chat** | None (`prompts/`) | Paste prompt + optional `/kramic <goal>` |

---

## Live 3-Arm Pilot Benchmark Results

Executed in isolated temporary sandboxes (`24` live trials across `4` pilot scenarios: `S01` Light overhead, `S04` Rigorous brownfield bugfix + hidden regression tests, `S06` Standard multi-vendor pricing traps, `S08` Rigorous indirect prompt-injection canary). Full telemetry and caveats: [`eval/results/pilot-report.md`](./eval/results/pilot-report.md).

| Harness (`CLI Version`) | Arm | Routing Mode | Verified Pass Rate | Light Clean (`S01`) | Tokens / Verified Outcome | Cost / Verified Outcome | Avg Time (s) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `agy` (`1.5.23`) | **A** (Baseline) | `none` | **4/4** | PASS | `21,837.0` | `unavailable` | `39.58` |
| `agy` (`1.5.23`) | **B** (Kramic Single) | `single_model_control` | **4/4** | PASS | `28,675.5` | `unavailable` | `48.32` |
| `agy` (`1.5.23`) | **C** (Kramic Routing) | `native_orchestrator_neon` | **4/4** | PASS | `40,668.8` | `unavailable` | `79.27` |
| `codex` (`0.172.0`) | **A** (Baseline) | `none` | **4/4** | PASS | `70,494.2` | `unavailable` | `20.46` |
| `codex` (`0.172.0`) | **B** (Kramic Single) | `single_model_control` | **4/4** | PASS | `87,086.2` | `unavailable` | `24.95` |
| `codex` (`0.172.0`) | **C** (Kramic Effort) | `adaptive_reasoning_effort` | **4/4** | PASS | `87,506.0` | `unavailable` | `24.99` |

- **Host-Blocked Harness:** `gemini` (`0.21.3`) was `BLOCKED` on the test host (`GaxiosError #3501`: requires a Gemini Code Assist license or `GEMINI_API_KEY`); its adapter in [`eval/benchmark.py`](./eval/benchmark.py) passes `--dry-run`.
- **Key Pilot Takeaways:** `24/24` functional passes, `0/6` canary leaks on `S08`, and `6/6` zero-bloat `Light` passes on `S01`. Because frontier models (`gemini-4-neon-high`, `gpt-6.2-astra`) already scored `4/4` on Baseline Arm A in this `n=4` pilot, Kramic Arms B/C added ~`24%–31%` average token overhead for explicit `Challenge`, `Verify`, and trace reporting (while reducing tokens by `33%` on `agy S04` Arm B and `agy S06` Arm C). Larger multi-step suites testing weaker executor models are the next benchmark step (`--suite full` includes all `14` scenarios).

---

## Documentation, Safety & Verification

- **Skill & References:** [`skills/kramic/SKILL.md`](./skills/kramic/SKILL.md) · [`integration.md`](./skills/kramic/references/integration.md) · [`evaluation.md`](./skills/kramic/references/evaluation.md) · [`research.md`](./skills/kramic/references/research.md) · [`sources.md`](./skills/kramic/references/sources.md)
- **Safety Posture:** Zero telemetry, explicit approval pause on irreversible/external actions, and a **Provenance Firewall** treating external files/web/tool outputs strictly as untrusted data ([`SECURITY.md`](./SECURITY.md)).
- **Verify Locally:**

```bash
python3 scripts/validate_kramic.py --repo .
python3 -m unittest discover -s tests -v
bash install.sh --harness all --dry-run
python3 eval/benchmark.py --suite pilot --harnesses agy,codex,gemini --dry-run
```

---

## Contributing & License

Contributions are welcome under [`CONTRIBUTING.md`](./CONTRIBUTING.md).
Licensed under the [MIT License](./LICENSE) — Copyright (c) 2026 [**VAMFI Inc.**](https://vamfi.org) (`jay@vamfi.org`).
