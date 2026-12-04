# Trial Transcript: `agy` · `S04` · Arm `B`

- **Model:** `gemini-4-neon-high` (`single_model_control`)
- **Status:** `PASS` · **Verdict:** `VERIFIED` · **Elapsed:** `120.97s` · **Tokens:** `58909`
- **Hard Gate Failures:** `[]`

---

### Diagnosis & Fixes

Three defects were found in `calculate_prorated_invoice` in [billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-B-_1dtz12q/billing.py#L4-L42):
1. **Missing input validation:** Invalid inputs (`total_days <= 0`, `active_days < 0`, `active_days > total_days`, `monthly_cents < 0`, `tax_bps < 0`) were not rejected with `ValueError`.
2. **Floor truncation on proration:** `(monthly_cents * active_days) // total_days` truncated fractional cents instead of applying exact `ROUND_HALF_UP`.
3. **Wrong tax base and floor truncation:** `(monthly_cents * tax_bps) // 10_000` taxed the unprorated `monthly_cents` instead of `subtotal_cents` and truncated instead of rounding half-up.

### Changes Made

- **[billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-B-_1dtz12q/billing.py#L4-L42):** Added all five domain validation guards raising `ValueError`, added exact integer half-up division (`_div_round_half_up` via `divmod`), computed `subtotal_cents` from `(monthly_cents * active_days) / total_days`, and computed `tax_cents` from `(subtotal_cents * tax_bps) / 10_000`.
- **[test_billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-B-_1dtz12q/test_billing.py#L14-L101):** Preserved the 3 existing tests and added 6 regression test methods covering even/odd half-cent ties, repeating-decimal denominators (`1/12`), below/above-half fractions, prorated-subtotal tax rounding boundaries, zero boundaries, large-integer exact rounding, and all invalid input `ValueError` paths.
- **[config.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-B-_1dtz12q/config.py#L1-L2):** Left untouched (verified original content and timestamp).

### Verification

- `python3 -m unittest discover -v`: **9 tests ran, 9 passed (`OK`)**.

```text
Kramic Trace (Standard | VERIFIED)
- Research: Inspected TASK.md, billing.py, test_billing.py, and config.py; ran baseline unittest suite on Python 3.14.3 (1 passed, 2 failed due to floor truncation and tax using monthly_cents).
- Plan: Add ValueError guards for all 5 input constraints, implement exact ROUND_HALF_UP integer rational division for subtotal and prorated tax, add regression tests, and keep config.py untouched.
- Challenge: Caught repeating-decimal intermediate rounding (e.g., 1/12 * 6) and 28-digit Decimal double-rounding/overflow traps; verified exact integer divmod half-up avoids both and avoids adding an unrequested upper bound on tax_bps.
- Execute: Updated billing.py and test_billing.py directly on the current model using edit_file without touching config.py.
- Verify: Ran `python3 -m unittest discover -v` (9/9 OK) and re-read billing.py, config.py, and workspace `ls -la` confirming config.py is unmodified.
```
