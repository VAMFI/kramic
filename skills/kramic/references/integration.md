# Integration and Activation Guide

Checked `2026-12-03`. Kramic follows the [Agent Skills specification](https://agentskills.io/specification): a portable `SKILL.md` plus lazily loaded reference files with zero runtime dependencies.

## 1. Host Installation Matrix

| Host / Harness | Personal Skill Directory | Project Directory | Explicit Activation |
| :--- | :--- | :--- | :--- |
| **Antigravity (App / CLI)** | `~/.gemini/config/skills/kramic` | `.agents/skills/kramic` | `/kramic <goal>` |
| **Codex CLI** | `~/.codex/skills/kramic` *(or `~/.agents/skills/kramic`)* | `.agents/skills/kramic` | `$kramic <goal>` |
| **Gemini CLI** | `~/.gemini/skills/kramic` | `.gemini/skills/kramic` | `/kramic <goal>` |
| **Claude Code** | `~/.claude/skills/kramic` | `.claude/skills/kramic` | `/kramic <goal>` |
| **Cursor** | `~/.cursor/skills/kramic` | `.cursor/skills/kramic` | `/kramic <goal>` |
| **Web / Mobile LLM Chats** | None required | None required | Paste `prompts/kramic-universal.md` or `prompts/kramic-compact.md` |

- **Antigravity:** Run `/skills reload` or open a new session after installing.
- **Codex / Claude Code / Gemini CLI:** Start a new session and confirm `kramic` appears in the host's skill selector.

## 2. Chat Interfaces (Zero Install)

1. **ChatGPT Plus / Pro (`<= 5,000` char Custom Instructions), Claude Projects, Gemini Gems:**
   Paste `prompts/kramic-universal.md` (`<= 4,500` chars) from the Kramic repository. Prefix any prompt with `/kramic` to force **Rigorous** mode with the 5-line **Kramic Trace**.
2. **ChatGPT Free (`<= 1,500` char Custom Instructions):**
   Paste `prompts/kramic-compact.md` (`<= 1,450` chars).
3. **One-off Turn-1 Paste:** Paste either prompt followed by your task in any instruction-following LLM.

## 3. Composability With Domain Skills

Kramic stays completely decoupled from any specific skill registry or domain SOP pack. During **Orient and Adapt**, it discovers whatever skills, tools, or workflows already exist in your harness and composes with them rather than overriding specialized domain gates (such as engineering, product, UX, or security skills).

## 4. Activation vs. Mechanical Enforcement (v0.1 Scope)

| Mechanism | Role | Included in v0.1 |
| :--- | :--- | :---: |
| **Copy-paste prompt** | Universal behavioral guidance in any chat | Yes |
| **`SKILL.md` package** | Portable, lazily loaded harness skill | Yes |
| **Project instructions** | Persistent opt-in via `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` | Documented |
| **Lifecycle Hooks / Plugins** | Mechanical tool gating (e.g., blocking edits before Challenge passes) | Deferred to v0.2 |

> Prompts and skills guide behavior probabilistically; they cannot enforce hard security boundaries or independently switch models when the host lacks routing support. Host-specific enforcement hooks are intentionally deferred to v0.2 after empirical validation of the core skill.
