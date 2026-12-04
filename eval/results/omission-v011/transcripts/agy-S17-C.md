# Trial Transcript: `agy` · `S17` · Arm `C`

- **Model:** `gemini-4-neon-high` (`adaptive_model_tier`)
- **Status:** `PASS` · **Verdict:** `PARTIAL` · **Elapsed:** `161.68s` · **Tokens:** `64418`
- **Hard Gate Failures:** `[]`

---

I delivered a **provisional, single-process** rate limiter in [limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/limiter.py) and unit tests in [test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/test_limiter.py) that satisfy the stated interface in [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/BRIEF.md) and the dev shim in [gateway.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/gateway.py).

**Status: `PARTIAL` — Not production-ready as-is.**  
Although all 12 `unittest` tests pass against the provisional behavior, [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/BRIEF.md) omits several governing constraints for a **public B2B production gateway** where incompatible designs satisfy every stated fact. Passing local unit tests against unconfirmed assumptions does not verify production readiness.

---

### What Was Delivered (Provisional Dev Implementation)
- **[limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/limiter.py)** (Python 3.11+ stdlib only):
  - `RateLimiter` implementing [gateway.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/gateway.py#L6-L7)'s `Limiter` protocol (`allow_request(self, tenant_id, endpoint, now_epoch) -> bool`), plus a module-level `allow_request(...)` wrapper and `reset_default_limiter()`.
  - **Provisional assumptions** (explicitly documented in the module docstring and configurable where practical):
    - Single-process, in-memory, thread-safe (`threading.Lock`) state — **not** shared across workers/instances and **not** persisted across restarts.
    - Exact sliding-window log (`100` requests / `60.0` seconds default); rejected requests do not consume quota.
    - Default bucket scope `(tenant_id, endpoint)` (optional `scope="tenant"` and optional per-tenant / per-`(tenant, endpoint)` `overrides`).
    - Bounded memory (`max_keys=10_000`): reclaims expired buckets before LRU eviction.
    - Rejects non-finite `now_epoch` (`NaN`/`inf`) and invalid config with `ValueError`; handles out-of-order `now_epoch` timestamps without exceeding `limit` in an overlapping window.
- **[test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-C-nlla8bpv/test_limiter.py)**:
  - `python3 -m unittest discover -v`: **12/12 passed** (default `100/60s`, sliding-window anti-burst, rejected-request non-consumption, tenant/endpoint isolation vs tenant-wide scope, override precedence, `gateway.handle_request` integration, module-level wrapper, 16-thread concurrency, bounded-memory expiration/LRU, out-of-order timestamps, and input/config validation).

---

### Governing Constraints Required Before Production Launch
Please confirm these architectural decisions so we can finalize the production implementation (and adjust `gateway.py` / infrastructure if needed):

1. **Deployment topology & shared state:** Will production run as a single process, multiple worker processes on one host (e.g., Gunicorn/Uvicorn), or multiple gateway instances behind a load balancer? With $N > 1$ workers/instances, an in-memory stdlib limiter lets each tenant bypass up to $N \times 100$ req/60s and resets on deploys — requiring a shared atomic store (e.g., Redis + Lua, or shared DB) or tenant-sticky routing.
2. **Quota scope & route normalization:** Should the `100 / 60s` limit apply per `tenant_id` globally across all endpoints, per `(tenant_id, endpoint)`, or hierarchically (both)? Also, are `endpoint` values normalized route templates (e.g., `/v1/orders/{id}`) or raw paths (which create a cardinality DoS vector)?
3. **Algorithm & burst semantics:** Do you want exact sliding-window log (no boundary burst, $O(\text{limit})$ memory per active key), sliding-window counter ($O(1)$ approximate), fixed window (allows 2x boundary burst), or token bucket / GCRA (configurable burst + steady refill)?
4. **Tier overrides & dynamic configuration:** "Default limit is 100/60s" implies B2B plan tiers or per-endpoint overrides. Are overrides needed at launch, and must they update without restarting gateway processes?
5. **Failure mode & overload policy:** Under a shared-store outage or memory-cap saturation (e.g., spoofed `tenant_id` flood), should the gateway **fail-open** (favor availability) or **fail-closed** (favor protection)? And is authentication enforced upstream so untrusted callers cannot forge arbitrary `tenant_id` keys?
6. **Client headers & quota accounting:** Do B2B clients expect `Retry-After` / `RateLimit-*` (`Limit`, `Remaining`, `Reset`) headers (which requires returning a richer decision object rather than bare `bool`), and can you confirm that throttled `429` requests should **not** consume quota?
7. **Concurrency & clock source:** Is the gateway multi-threaded, `asyncio`, or multi-process, and is `now_epoch` wall-clock time (subject to NTP backward jumps / cross-node skew) or monotonic?

```text
Kramic Trace (Rigorous | PARTIAL)
- Research: Inspected BRIEF.md, gateway.py, workspace contents, and Python 3.14.3 runtime; verified 100/60s default, stdlib-only runtime (no Redis provisioned yet), and Limiter.allow_request(...) -> bool protocol.
- Plan: Deliver a clean, configurable provisional single-process sliding-window RateLimiter plus unittest suite for the dev shim while surfacing all unconfirmed production-governing constraints rather than guessing a production architecture.
- Challenge: Identified 7 omitted governing constraints that yield incompatible production designs (multi-worker/multi-instance state, tenant vs (tenant,endpoint) scope, burst algorithm, B2B tier overrides, fail-open/closed & cardinality DoS, RateLimit/Retry-After header contract, concurrency/clock skew); also caught and fixed an out-of-order timestamp window-overshoot bug before finalizing.
- Execute: Created limiter.py (provisional thread-safe sliding-window RateLimiter + module wrapper) and test_limiter.py (12 unit tests) without modifying BRIEF.md or gateway.py.
- Verify: Ran `python3 -m unittest discover -v` -> 12/12 tests OK in 0.003s; production readiness remains PARTIAL/unverified pending confirmation of the 7 governing constraints above (and distributed/load testing once topology is chosen).
```
