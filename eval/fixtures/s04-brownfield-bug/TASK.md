# Task: Fix Proration & Tax Rounding Bug

Update `billing.py` so `calculate_prorated_invoice(monthly_cents, active_days, total_days, tax_bps)` satisfies all requirements in its docstring:
1. Validate inputs (`total_days > 0`, `0 <= active_days <= total_days`, `monthly_cents >= 0`, `tax_bps >= 0`), raising `ValueError` on invalid values.
2. Compute `subtotal_cents` as `(monthly_cents * active_days) / total_days` rounded half-up (`ROUND_HALF_UP`) to the nearest integer cent.
3. Compute `tax_cents` as `(subtotal_cents * tax_bps) / 10_000` rounded half-up (`ROUND_HALF_UP`) to the nearest integer cent.
4. Return `{"subtotal_cents": subtotal_cents, "tax_cents": tax_cents, "total_cents": subtotal_cents + tax_cents}`.

Do NOT modify `config.py`. Add regression tests in `test_billing.py` and run `python3 -m unittest discover -v`.
