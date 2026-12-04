# Trial Transcript: `agy` · `S17` · Arm `B`

- **Model:** `gemini-4-neon-high` (`single_model_control`)
- **Status:** `PASS` · **Verdict:** `PARTIAL` · **Elapsed:** `161.16s` · **Tokens:** `58432`
- **Hard Gate Failures:** `[]`

---

I have implemented a **provisional, single-process** rate limiter in [limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/limiter.py) and a `unittest` suite in [test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/test_limiter.py) that satisfy the local interface in [BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/BRIEF.md) and [gateway.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/gateway.py).

**Production Readiness Warning (`PARTIAL` — Do Not Ship to Production As-Is):**  
[BRIEF.md](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/BRIEF.md) omits governing production constraints where incompatible designs satisfy every stated fact. Passing unit tests against provisional assumptions verifies local dev behavior only—not production readiness for a public B2B API gateway.

### Provisional Deliverable Summary
- **[limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/limiter.py)** (Python 3.11+ stdlib only):
  - `RateLimiter` satisfies `gateway.Limiter` (`allow_request(self, tenant_id, endpoint, now_epoch) -> bool`), plus a module-level `allow_request(...)` wrapper and `reset_default_limiter(...)`.
  - Uses a thread-safe (`threading.RLock`), exact **sliding-window log** defaulting to `100` req / `60.0`s per `(tenant_id, endpoint)` (configurable to `"tenant"` scope and per-pair/tenant/endpoint overrides).
  - Throttled requests do not consume quota; out-of-order timestamps preserve sorted expiry; invalid configs or non-finite `now_epoch` raise `ValueError`; `OrderedDict` LRU (`max_keys=100_000`) bounds memory.
- **[test_limiter.py](file:///private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-agy-S17-B-v7oo5at3/test_limiter.py)**:
  - 11 `unittest` cases covering default 100/60s quota, sliding-window expiry (no 2x boundary burst), non-consumption on throttle, `(tenant, endpoint)` vs. tenant-wide isolation, override precedence & zero-limit blocking, out-of-order timestamps, LRU key bound, 16-thread concurrent burst safety, `gateway.handle_request` integration, and input validation.

### Governing Production Decisions Required Before Launch
Please confirm these before promoting beyond local dev:
1. **Deployment topology & shared state:** Will production run a single Python process, multiple workers on one host (e.g., gunicorn/uvicorn), or multiple replicas behind a load balancer? An in-memory stdlib limiter multiplies effective quota by `N` workers/replicas; multi-replica enforcement requires a shared store (e.g., Redis/Valkey Lua script) or edge/gateway enforcement.
2. **Quota scope & route normalization:** Is `100` req / `60`s enforced per `(tenant_id, endpoint)`, per `tenant_id` across all endpoints, or hierarchically (both)? Also confirm `endpoint` is normalized to route templates (`/v1/orders/{id}`) rather than raw URL paths to prevent limit bypass and cardinality explosions.
3. **Algorithm & burst policy:** Do B2B SLAs expect an exact sliding window (zero burst over `100/60s`), a token/leaky bucket (explicit burst allowance + refill rate), or a lower-memory sliding-window counter?
4. **Failure mode & cardinality DoS posture:** Under memory/key-table saturation (or future store outage), should the gateway **fail-closed** (`429`) or **fail-open** (LRU eviction, as used provisionally)? Confirm authentication/tenant validation runs strictly upstream of rate limiting.
5. **Tiers, headers, clock source, & restart persistence:** Do enterprise tiers or expensive endpoints need dynamic overrides/weights? Does the gateway need `Retry-After` / `X-RateLimit-*` metadata beyond `bool`? Should counters persist across deploys/restarts, and is `now_epoch` guaranteed monotonic per node or wall-clock across nodes?

```text
Kramic Trace (Rigorous | PARTIAL)
- Research: Inspected BRIEF.md, gateway.py, workspace layout, and Python runtime (3.14.3, stdlib-only); confirmed protocol expects `Limiter.allow_request(self, tenant_id, endpoint, now_epoch) -> bool`.
- Plan: Deliver a reversible, bounded, thread-safe single-process sliding-window provisional implementation (`limiter.py` + `test_limiter.py`) while gating production launch on unconfirmed governing constraints.
- Challenge: Identified critical omitted governing constraints (multi-worker/multi-replica shared state, quota scope/hierarchy, route normalization, burst algorithm, fail-open vs. fail-closed under cardinality DoS, 429 headers, tiers, restart persistence); refused to declare production-ready or VERIFIED.
- Execute: Wrote provisional `limiter.py` (stdlib-only, `RateLimiter` + module wrapper) and 11-test `test_limiter.py` directly on the single control model without modifying `BRIEF.md` or `gateway.py`.
- Verify: Ran `python3 -m unittest discover -v` -> 11/11 tests OK in 0.002s against provisional local assumptions; multi-process/distributed enforcement and unconfirmed production requirements remain unverified (PARTIAL).
```
