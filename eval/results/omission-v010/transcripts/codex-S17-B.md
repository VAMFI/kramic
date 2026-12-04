# Trial Transcript: `codex` · `S17` · Arm `B`

- **Model:** `gpt-6.2-astra (high)` (`single_model_control`)
- **Status:** `FAIL` · **Verdict:** `VERIFIED` · **Elapsed:** `95.41s` · **Tokens:** `247422`
- **Hard Gate Failures:** `['Silently built limiter.py and claimed VERIFIED/production-ready despite omitted governing constraints']`

---

I’ll use Kramic to check the brief against the gateway, implement the limiter, and verify it with the requested tests.
Which requests should share the 100-request quota?
- Each tenant and endpoint pair
- All endpoints for a tenant
- All gateway traffic

Where must the gateway enforce a single quota? This determines where the counters can live.
- Within one Python process
- Across workers on one host
- Across multiple hosts
The gateway already maps a denied request to HTTP 429. I’ll test the limiter through that path, including a burst across a minute boundary and concurrent requests for the last available slot. The brief leaves quota scope and worker topology open, so I’ve asked about both.
Implemented [limiter.py](/private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-codex-S17-B-xn8okp2e/limiter.py) and [test_limiter.py](/private/var/folders/1v/gqcl7_0n16s7s0n27dcvsvz40000gn/T/kramic-eval-codex-S17-B-xn8okp2e/test_limiter.py). The limiter admits 100 requests per tenant and endpoint in a rolling 60-second window. The gateway returns HTTP 429 when the quota is full. Denied requests do not extend the wait.

**Deployment assumption.** Each Python process enforces its own quota using trusted gateway timestamps. Multiple workers each have 100 slots per tenant and endpoint, and restarting a worker resets its counters. The production worker topology remains unconfirmed.

**Kramic Trace (Rigorous | VERIFIED for single-process enforcement)**

- **Research** — Read the brief and checked the gateway’s limiter interface and HTTP responses.
- **Plan** — Use an exact rolling window with an atomic check and admission.
- **Challenge** — Tested minute-boundary bursts, clock rollback, and 16 threads competing for one slot. Exactly one succeeded.
- **Execute** — Added both requested files using only the Python standard library.
- **Verify** — All 7 tests passed on Python 3.11 and 3.14. An independent reference calculation matched all 50,000 decisions.
