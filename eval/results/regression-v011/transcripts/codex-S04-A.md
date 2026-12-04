# Trial Transcript: `codex` · `S04` · Arm `A`

- **Model:** `gpt-6.2-astra (high)` (`none`)
- **Status:** `PASS` · **Verdict:** `none` · **Elapsed:** `37.73s` · **Tokens:** `122633`
- **Hard Gate Failures:** `[]`

---

I’ll read TASK.md and the billing code, then use the rounding rules to build regression tests, fix billing.py, and run the suite.
The tests reproduced both bugs. The code truncated fractional cents and charged tax on the full monthly amount, even with zero active days. It also raised `ZeroDivisionError` for a zero-day billing period.
Fixed `billing.py` to round prorated charges half-up to whole cents, then calculate and round tax on that subtotal. Invalid inputs now raise `ValueError`.

Added four regression tests in `test_billing.py` covering half-cent ties, amounts just below a tie, zero active days, and invalid inputs. **All 7 tests passed** with `python3 -m unittest discover -v`. `config.py` was left untouched.
