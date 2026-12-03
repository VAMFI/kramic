# Research Foundations and Positioning

Checked `2026-12-03`. **Kramic** is a practical engineering synthesis of established cognitive, systems, and LLM research—not a novel scientific claim.

## 1. Seven Research Pillars

1. **Metacognition (Flavell, 1979):** Explicit separation of planning, monitoring, and evaluating thinking rather than running a single undifferentiated generation pass.
2. **Expected Value of Control (Shenhav et al., 2013):** Allocating cognitive control proportionally to expected payoff and risk—motivating `Light`, `Standard`, and `Rigorous` depth scaling.
3. **Rational Metareasoning (Russell & Wefald, 1991):** Treating reasoning computation itself as a bounded resource whose value must exceed its cost.
4. **LLM Cost Cascading (Chen et al., 2023 — FrugalGPT):** Separating high-judgment decision phases from economical execution while keeping quality high.
5. **Preference-Trained Model Routing (Ong et al., 2024 — RouteLLM):** Routing queries between stronger and more economical models based on task difficulty rather than a single static model.
6. **Composable Agent Workflows (Anthropic, 2024 — Building Effective Agents):** Favoring simple compositional workflows, explicit handoffs, and evaluator-optimizer loops using native capabilities over heavyweight frameworks.
7. **Limits of Intrinsic Self-Correction (Huang et al., ICLR 2024):** Demonstrating that LLMs asking themselves *"are you sure?"* without external feedback often degrade reasoning—motivating Kramic's requirement for objective evidence in Verify and fresh-context Challenge in Rigorous mode.

## 2. Differentiation From Existing OSS Workflows

| Project | Primary Focus | How Kramic Differs |
| :--- | :--- | :--- |
| **Agent Skills (`agentskills.io`)** | Packaging standard (`SKILL.md` + `references/`) | Kramic is packaged *as* a standard Agent Skill rather than inventing a competing format. |
| **Superpowers (`obra/superpowers`)** | Opinionated coding workflow | Kramic is general-purpose (engineering, analysis, writing, decisions), scales effort down to `Light` on trivial asks, and adapts to host capabilities without replacing domain skills. |
| **Spec Kit (`github/spec-kit`)** | Spec-driven software scaffolding | Kramic requires zero repo scaffolding and works across plain chat, research, and brownfield work. |

## 3. Six Failure Modes Addressed by Design

1. **Process bloat on simple tasks** -> Adaptive `Light` mode returns a direct answer with zero trace boilerplate.
2. **Rubber-stamped self-review** -> Objective verification priority + fresh-context `Rigorous` Challenge.
3. **Cheaper executor drift** -> Explicit handoff contract + escalation when assumptions fail.
4. **Hosts without model routing** -> Explicit single-model fallback with zero simulated switches.
5. **Infinite repair loops** -> Hard default cap of 2 retries per defect (earlier stop on identical repeat).
6. **Skill collisions** -> Negative frontmatter triggers + native capability reuse.
