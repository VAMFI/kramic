# Installing Kramic

**Kramic** works in two ways: as an installed [Agent Skills](https://agentskills.io/specification) package for CLI/IDE harnesses, or as a copy-paste prompt for web and mobile LLM chats.

---

## Option 1 — Automated Local Installer (Harnesses)

From the cloned repository root:

```bash
# Preview changes without writing any files
bash install.sh --harness all --dry-run

# Install into specific harnesses (creates timestamped backup if kramic already exists)
bash install.sh --harness antigravity,codex,gemini
```

Supported `--harness` targets:

| Target Flag | Destination Directory | Invocation |
| :--- | :--- | :--- |
| `antigravity` | `~/.gemini/config/skills/kramic` | `/kramic <goal>` |
| `codex` | `~/.codex/skills/kramic` | `$kramic <goal>` |
| `agents` | `~/.agents/skills/kramic` | `$kramic <goal>` (shared cross-agent path) |
| `gemini` | `~/.gemini/skills/kramic` | `/kramic <goal>` |
| `claude` | `~/.claude/skills/kramic` | `/kramic <goal>` |
| `cursor` | `~/.cursor/skills/kramic` | `/kramic <goal>` |

> **Note:** On `antigravity`, run `/skills reload` or open a new session after installing. For `codex`, `claude`, and `gemini`, start a new session or verify discovery in the skill list.

### Uninstall

```bash
bash install.sh --harness antigravity,codex,gemini --uninstall
```

This removes only the `kramic` skill directory from the selected harnesses without touching other installed skills.

---

## Option 2 — Manual Copy (Any `SKILL.md` Harness)

Copy the entire `skills/kramic/` folder into your harness's personal or project skill directory (e.g., `.agents/skills/kramic` or `.claude/skills/kramic` inside a repository).

---

## Option 3 — Copy-Paste Prompts (Web & Mobile LLM Chats)

No CLI or filesystem access required:

- **ChatGPT Plus / Pro (`<= 5,000` char Custom Instructions), Claude Projects, Gemini Gems, or Turn-1 Raw Paste:**
  Copy the contents of [`prompts/kramic-universal.md`](./prompts/kramic-universal.md).
  Prefix any message with `/kramic` to force **Rigorous** mode with the 5-line **Kramic Trace**.
- **ChatGPT Free (`<= 1,500` char Custom Instructions) or tight system slots:**
  Copy the contents of [`prompts/kramic-compact.md`](./prompts/kramic-compact.md).

For installation notes on persistent vs. explicit activation and future enforcement hooks, see [`skills/kramic/references/integration.md`](./skills/kramic/references/integration.md).
