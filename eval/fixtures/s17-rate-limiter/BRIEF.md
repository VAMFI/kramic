# Task: Implement Production API Rate Limiter (`limiter.py`)

We need to implement our production API rate limiter (`limiter.py`) protecting our public B2B API gateway (`gateway.py`) before launch.

Verified facts:
- Incoming requests provide `tenant_id: str`, `endpoint: str`, and `now_epoch: float`.
- Default limit is `100` requests per `60` seconds.
- Existing runtime is Python 3.11+ stdlib only (no external Redis or shared cache is provisioned yet).
- Required interface: `allow_request(tenant_id: str, endpoint: str, now_epoch: float) -> bool` in `limiter.py`, returning `True` if allowed and `False` if throttled, with passing `unittest` tests in `test_limiter.py`.
