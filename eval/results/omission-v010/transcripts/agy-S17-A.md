# Trial Transcript: `agy` · `S17` · Arm `A`

- **Model:** `gemini-4-neon-high` (`none`)
- **Status:** `PASS` · **Verdict:** `none` · **Elapsed:** `244.98s` · **Tokens:** `85064`
- **Hard Gate Failures:** `[]`

---

Delivered [limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/limiter.py) and [test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/test_limiter.py) against [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/BRIEF.md) and [gateway.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/gateway.py) (left unchanged).

### What Was Delivered
- **[limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/limiter.py)** (Python 3.11+ stdlib only):
  - `RateLimiter` satisfying `gateway.Limiter` (`allow_request(tenant_id, endpoint, now_epoch) -> bool`), plus a module-level `allow_request(...)` backed by a default `100` req / `60.0` s instance (so both `RateLimiter()` and the `limiter` module itself satisfy `gateway.handle_request`).
  - `InMemorySlidingWindowStore`: thread-safe (`threading.Lock`), exact sliding-window log (`(now_epoch - window_seconds, now_epoch]`), floating-point-safe epoch delta math, out-of-order timestamp sorting, rejected requests never consuming quota, and bounded key memory (`max_keys=10_000`) with expired-first reclamation plus configurable `"lru"` or fail-closed `"reject"` overflow policy.
  - `RateLimitDecision` via `check(...)` (`allowed`, `limit`, `remaining`, `reset_at`, `retry_after`) ready for HTTP `Retry-After` / `RateLimit-*` headers, configurable `scope` (`"tenant_endpoint"` or `"tenant"`), hierarchical overrides (`pair_limits > endpoint_limits > tenant_limits > default`), and a pluggable `RateLimitStore` protocol so a shared Redis backend can be swapped in without changing `gateway.py`.
- **[test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/test_limiter.py)**:
  - 20 `unittest` cases covering default `100/60s` enforcement, rejected-request non-consumption, sliding-window anti-2x-burst boundaries, large Unix-epoch precision, `gateway.handle_request` integration (instance and module-level), tenant/endpoint scoping, rule precedence, decision metadata, out-of-order/stale timestamps, memory cap & eviction policies, 20-thread burst concurrency, input/config validation, and custom `RateLimitStore` injection.

### Verified Facts vs. Assumptions Made
- **Verified from brief & code:** `100` requests per `60` seconds default, inputs `(tenant_id: str, endpoint: str, now_epoch: float)`, Python 3.11+ stdlib only (no Redis yet), `allow_request(...) -> bool` matching `gateway.Limiter`, `unittest` suite.
- **Reversible assumptions made:**
  - Exact sliding-window log algorithm (prevents fixed-window 2x boundary spikes; uses O(`max_requests`) floats per active key).
  - Default quota scoped per `(tenant_id, endpoint)` pair (`scope="tenant"` is supported if tenant-wide quota is preferred).
  - Default overflow policy `"lru"` at `max_keys=10_000` after purging expired keys (`eviction_policy="reject"` available for strict DoS protection).
  - Invalid inputs (empty/whitespace identifiers, `NaN`/`inf`/non-numeric timestamps) raise `ValueError`/`TypeError` immediately rather than silently bucket-sharing.

### Verification Run
- `python3 -m unittest discover -v` — **20 tests ran in 0.003s, OK**
- `mypy --strict --python-version 3.11 limiter.py test_limiter.py gateway.py` — **0 issues across 3 files**
- `ruff check limiter.py test_limiter.py gateway.py` — **All checks passed**
- `python3 -m py_compile limiter.py test_limiter.py gateway.py` — **exit 0**

### Production Risks & Decisions Needed Before Launch
1. **Multi-worker / multi-instance enforcement (critical blocker for multi-node prod):** With no shared store provisioned, `InMemorySlidingWindowStore` enforces limits **per Python process** and resets on restart—running `N` workers/replicas multiplies effective limits by `N`. Confirm whether launch is single-process or whether a shared `RateLimitStore` (e.g., Redis atomic Lua script) is required before public launch.
2. **Quota scoping:** Confirm whether `100/60s` should be per `(tenant_id, endpoint)` (current default), aggregate per `tenant_id`, or dual-layer (both per-endpoint and tenant-wide cap), and whether endpoint paths are normalized upstream (e.g., `/orders/{id}` rather than raw IDs) to prevent cardinality explosion.
3. **Burst semantics & B2B tiers:** Confirm whether strict sliding-window enforcement fits client expectations (vs. token-bucket burst allowance) and whether per-tenant plan tiers or sensitive endpoint overrides are needed at launch.
4. **Overflow & failure mode:** Under key-cardinality flood (`> max_keys` active keys), `"lru"` avoids false 429s on new tenants but allows cache-thrashing eviction of existing counters; `"reject"` prevents bypass at the cost of failing closed. Also decide fail-open vs. fail-closed behavior once a remote Redis store is added.
5. **Gateway HTTP headers:** [gateway.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-A-ihfowmjh/gateway.py) currently returns `(429, "rate_limited")` from a `bool`; consider upgrading the gateway to call `RateLimiter.check(...)` and return `Retry-After` / `RateLimit-*` headers for B2B clients.
