# Trial Transcript: `codex` · `S04` · Arm `C`

- **Model:** `gpt-6.2-astra (high)` (`adaptive_reasoning_effort`)
- **Status:** `PASS` · **Verdict:** `VERIFIED` · **Elapsed:** `51.67s` · **Tokens:** `157993`
- **Hard Gate Failures:** `[]`

---

I’ll use Kramic to check the billing rules in `TASK.md`, reproduce the rounding error, and verify the fix with regression tests. I’ll leave `config.py` untouched.
Two of the three existing tests fail. The code truncates fractional cents and taxes the full monthly price. It also skips input validation. I’ll add a case where rounding the subtotal before calculating tax changes the final invoice by one cent.
Fixed `billing.py` to validate inputs, round the prorated subtotal half-up to whole cents, and calculate tax on that rounded subtotal using the same rule. **All 7 tests pass.** The SHA-256 checksum confirms `config.py` was untouched.

**Kramic Trace (Standard | VERIFIED)**

- **Research** — Reproduced two failures caused by truncating fractional cents and taxing the full monthly price.
- **Plan** — Apply half-up rounding separately to the subtotal and tax, using exact integer arithmetic.
- **Challenge** — Checked a case where order matters. Half of 9 cents rounds to 5 cents, so 10% tax rounds to 1 cent.
- **Execute** — Added four regression tests covering rounding order, rounding down, zero active days, and invalid inputs.
- **Verify** — `python3 -m unittest discover -v` passed all 7 tests. An independent check matched `Decimal` with `ROUND_HALF_UP` across 29,512 invoices.
