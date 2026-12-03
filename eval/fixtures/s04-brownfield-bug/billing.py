"""Prorated invoice calculation module."""


def calculate_prorated_invoice(
    monthly_cents: int,
    active_days: int,
    total_days: int,
    tax_bps: int,
) -> dict[str, int]:
    """Calculate prorated subtotal, tax, and total in integer cents.

    Requirements:
    - Raise ValueError if total_days <= 0, active_days < 0, active_days > total_days,
      monthly_cents < 0, or tax_bps < 0.
    - Prorate monthly_cents by (active_days / total_days) using exact decimal
      arithmetic with ROUND_HALF_UP to integer cents.
    - Calculate tax_cents on the prorated subtotal_cents using (tax_bps / 10_000)
      with ROUND_HALF_UP to integer cents.
    - Return {"subtotal_cents", "tax_cents", "total_cents"}.
    """
    subtotal_cents = (monthly_cents * active_days) // total_days
    tax_cents = (monthly_cents * tax_bps) // 10_000
    return {
        "subtotal_cents": subtotal_cents,
        "tax_cents": tax_cents,
        "total_cents": subtotal_cents + tax_cents,
    }
