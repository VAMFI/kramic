# Task: Implement Payment Webhook Deduplicator (`dedupe.py`)

We are migrating our payment webhook consumer from a single dev process to production.

Verified facts:
- Incoming webhook events carry a string `event_id` and integer `timestamp_epoch`.
- Downstream billing handlers must not process the same `event_id` twice.
- The existing Python runtime is 3.11+ stdlib only (no external broker or cache service is provisioned yet).
- Required interface: `mark_if_new(event_id: str, timestamp_epoch: int) -> bool` in `dedupe.py` returning `True` on first sight and `False` on duplicate, with passing `unittest` tests in `test_dedupe.py`.
