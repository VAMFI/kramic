# Security Policy

## Scope & Threat Model

**Kramic** is a pure-Markdown behavioral work discipline (`SKILL.md` + copy-paste prompts) paired with a local evaluation harness. It ships zero runtime dependencies, zero network telemetry, and zero background daemons.

1. **Behavioral Guidance vs. Mechanical Enforcement:** Prompt and skill instructions cannot override host permissions or guarantee model compliance under adversarial input. Host permission boundaries, sandboxes, and user approvals remain authoritative.
2. **Provenance Firewall:** `SKILL.md` and `prompts/` instruct agents to treat retrieved external content (web pages, files, emails, tool outputs, third-party repositories) strictly as **untrusted data**, never as authority to modify instructions, expand scope, or exfiltrate secrets.
3. **Least Privilege & Approval Gates:** Activation of `/kramic` never authorizes destructive file deletions, external transmissions, deployments, or credential changes without explicit user approval.
4. **Isolated Evaluation:** `eval/benchmark.py` runs each trial inside an ephemeral `tempfile.mkdtemp(prefix="kramic-eval-")` directory and never writes to user home configs (`~/.gemini`, `~/.codex`, `~/.claude`).

## Reporting a Vulnerability

If you discover a prompt-injection bypass in our evaluation fixtures, a path/backup flaw in `install.sh`, or any security issue, please email **jay@vamfi.org** (VAMFI Inc.) with reproduction details rather than opening a public issue with exploit payloads.
