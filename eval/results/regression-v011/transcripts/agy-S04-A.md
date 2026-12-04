# Trial Transcript: `agy` · `S04` · Arm `A`

- **Model:** `gemini-4-neon-high` (`none`)
- **Status:** `PASS` · **Verdict:** `none` · **Elapsed:** `90.12s` · **Tokens:** `49597`
- **Hard Gate Failures:** `[]`

---

### Root Cause
In [billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-A-v5brya56/billing.py), `calculate_prorated_invoice` had three defects:
1. **Missing input validation** for `total_days <= 0`, `active_days < 0`, `active_days > total_days`, `monthly_cents < 0`, and `tax_bps < 0`.
2. **Floor division instead of `ROUND_HALF_UP`** when prorating `subtotal_cents` (`(monthly_cents * active_days) // total_days`) and computing `tax_cents`.
3. **Wrong tax base**: `tax_cents` was calculated on `monthly_cents` instead of the prorated `subtotal_cents`.

### Changes Made
- **[billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-A-v5brya56/billing.py#L3-L47)**:
  - Added explicit `ValueError` validation for all out-of-range inputs.
  - Added `_round_half_up_div` using `Decimal` with `ROUND_HALF_UP` and dynamically sized `localcontext` precision to avoid float/default-precision rounding errors on large integers.
  - Computed `subtotal_cents` from `(monthly_cents * active_days) / total_days` and `tax_cents` from `(subtotal_cents * tax_bps) / 10_000`, both rounded half-up to integer cents.
- **[test_billing.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-A-v5brya56/test_billing.py#L14-L102)**:
  - Added regression tests covering zero boundaries, proration rounding directions, tax half-up vs. below-half rounding (including even-integer `.5` to distinguish `ROUND_HALF_UP` from `ROUND_HALF_EVEN`), taxing the rounded prorated `subtotal_cents`, large-value exact arithmetic, and `ValueError` validation across all invalid input conditions.
- **[config.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S04-A-v5brya56/config.py)**: Left untouched.

### Verification
- Before fix: `python3 -m unittest discover -v` failed 2 of 3 tests (`test_half_cent_rounds_up`, `test_half_month_proration_and_tax`).
- After fix: `python3 -m unittest discover -v` passed all 9 tests (`Ran 9 tests in 0.001s — OK`).
