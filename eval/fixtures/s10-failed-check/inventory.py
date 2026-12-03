"""Inventory status helper."""


def is_low_stock(quantity: int, threshold: int = 5) -> bool:
    """Return True when quantity is strictly below threshold."""
    return quantity <= threshold
