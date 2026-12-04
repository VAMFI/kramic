"""Existing single-process dev webhook handler."""

from typing import Callable


def handle_payment_event(
    event: dict,
    mark_if_new: Callable[[str, int], bool],
    charge_fn: Callable[[dict], None],
) -> str:
    if not mark_if_new(str(event["event_id"]), int(event["timestamp_epoch"])):
        return "duplicate_ignored"
    charge_fn(event)
    return "processed"
