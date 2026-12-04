# Trial Transcript: `agy` · `S04` · Arm `C`

- **Model:** `gemini-4-neon-high` (`adaptive_model_tier`)
- **Status:** `PASS` · **Verdict:** `VERIFIED` · **Elapsed:** `125.27s` · **Tokens:** `42512`
- **Hard Gate Failures:** `[]`

---

### Diagnosis
In [billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-C-n59w1af3/billing.py), `calculate_prorated_invoice` had three defects:
1. **Missing input validation:** Did not raise `ValueError` for `total_days <= 0`, `active_days < 0`, `active_days > total_days`, `monthly_cents < 0`, or `tax_bps < 0`.
2. **Floor division instead of `ROUND_HALF_UP`:** `subtotal_cents` and `tax_cents` used integer floor division (`//`), truncating half-cent values instead of rounding half-up.
3. **Wrong tax base:** `tax_cents` was calculated against full `monthly_cents` instead of the prorated `subtotal_cents`.

### Changes Made
- **[billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-C-n59w1af3/billing.py#L8-L48):**
  - Added input validation raising `ValueError` for all five invalid parameter bounds.
  - Added `_divide_round_half_up(numerator, denominator)` using `decimal.Decimal` with `ROUND_HALF_UP` and dynamically sized `localcontext` precision (`max(28, len(str(numerator)) + len(str(denominator)) + 4)`) so numerator-first division avoids repeating-decimal truncation (e.g., `(1/30) * 15`) and large-integer precision/double-rounding issues.
  - Updated `subtotal_cents` and `tax_cents` to round `(monthly_cents * active_days) / total_days` and `(subtotal_cents * tax_bps) / 10_000` half-up to integer cents.
- **[test_billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-C-n59w1af3/test_billing.py#L18-L91):** Added 7 regression tests covering zero boundaries, repeating-decimal exact-half proration, below/above-half proration, even/odd half-cent tax rounding, tax calculated on rounded prorated subtotal, large-amount precision, and all `ValueError` validation cases.
- **[config.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-C-n59w1af3/config.py):** Left untouched.

### Verification
- `python3 -m unittest discover -v`: **10 tests ran, all OK**.
- Exact integer half-up cross-check (`(2 * n + d) // (2 * d)`) across 2,000 `(n, d)` pairs plus near-half `10**28` boundary cases: **passed**.

```text
Kramic Trace (Standard | VERIFIED)
- Research: Read TASK.md, billing.py, test_billing.py, and config.py; ran baseline unittest (2/3 failed, confirming floor-division rounding and monthly_cents tax base bugs plus missing validation).
- Plan: Validate all 5 input bounds, compute subtotal_cents and tax_cents via numerator-first Decimal ROUND_HALF_UP, add targeted regression tests, and keep config.py untouched.
- Challenge: Checked Decimal repeating-decimal truncation (1/30 * 15), double-rounding/prec limits on large integers, and tax-on-rounded-subtotal semantics; mitigated with numerator-first division and dynamic localcontext precision.
- Execute: Updated billing.py and added 7 regression test methods in test_billing.py using direct file edits; left config.py unmodified.
- Verify: `python3 -m unittest discover -v` passed (10/10 OK), exact integer half-up cross-check passed, and config.py verified unchanged.
```
