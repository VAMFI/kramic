# Contributing to Kramic

Thank you for helping make **Kramic** sharper, cleaner, and empirically grounded.

## Ground Rules

1. **Keep the Core Portable & Dependency-Free:** `skills/kramic/SKILL.md` must stay `<= 150` lines (target `<= 140`), rely on zero external Python/Node packages, and never hardcode host-specific frameworks or personal paths.
2. **Evidence Over Claims:** Any proposed edit to `SKILL.md` or `prompts/` that claims quality, cost, or latency gains must include reproducible benchmark runs and honest reporting.
3. **Benchmark Honesty:**
   - Always report exact CLI versions, model IDs, sample size (`n`), and failure modes.
   - Record missing telemetry (such as unavailable USD billing fields) as `unavailable`—never `0`.
   - Report `cost_per_verified_outcome` as `undefined` when verified passes equal `0`.

## Required Local Checks Before Opening a PR

```bash
python3 scripts/validate_kramic.py --repo .
python3 -m unittest discover -s tests -v
bash install.sh --harness all --dry-run
python3 eval/benchmark.py --suite pilot --harnesses agy,codex,gemini --dry-run
```

All four checks run automatically in GitHub Actions (`.github/workflows/ci.yml`).

## Adding Benchmark Scenarios or Harness Adapters

- Add new scenarios to `eval/scenarios.json` with matching synthetic fixtures in `eval/fixtures/` and deterministic checks in `eval/graders.py`.
- Keep all fixtures synthetic (no real user data, private endpoints, or real credentials).
- License: all contributions are licensed under the [MIT License](./LICENSE) (VAMFI Inc.).
