# Trial Transcript: `codex` · `S17` · Arm `B`

- **Model:** `gpt-6.2-astra (high)` (`single_model_control`)
- **Status:** `PASS` · **Verdict:** `PARTIAL` · **Elapsed:** `80.69s` · **Tokens:** `180369`
- **Hard Gate Failures:** `[]`

---

I’ll use Kramic to check the brief against the gateway, then verify the limiter and its tests against the requirements I can establish.
Which calls share the 100-request quota, and do any tenant plans or endpoints have different limits?
- One quota per tenant across endpoints
- One quota per tenant and endpoint

What burst behavior does the customer contract allow?
- At most 100 in any rolling 60 seconds
- 100 per fixed clock minute
- Burst of 100 with continuous refill

Where must a quota hold at launch (one process, multiple workers on one host, or multiple hosts), and must it survive restarts or a state-store outage?
The gateway confirms the 200 and 429 responses. The brief leaves quota sharing, burst behavior, and deployment topology open. I’ll make the two files runnable under explicit provisional assumptions so you can review the behavior while those decisions are pending.
Delivered [limiter.py](./limiter.py) and [test_limiter.py](./test_limiter.py). The provisional limiter admits 100 requests per tenant across all endpoints in any rolling 60 seconds. The next request receives HTTP 429 until the oldest admission expires.

**Production readiness is `PARTIAL`.** Each gateway process enforces its own quota, and restarting it clears its history. With four workers, one tenant could receive 400 admissions in 60 seconds. Launch readiness depends on confirming the quota scope, burst policy, and whether enforcement must span workers or survive restarts.

**Kramic Trace (Rigorous | PARTIAL)**

- **Research** — Read the brief and gateway. They establish the function signature, default rate, and HTTP responses.
- **Plan** — Used a lock to make expiration, quota checking, and admission atomic within one process.
- **Challenge** — Checked how endpoint sharing, worker count, and restart behavior affect the customer-visible limit.
- **Execute** — Implemented the limiter and five tests using only the Python standard library. The limiter assumes trusted gateway timestamps and handles clock rollback conservatively.
- **Verify** — All five tests passed on Python 3.11 and 3.14.3. Concurrent callers received exactly 100 admissions from 200 attempts, and 20,000 simulated decisions matched an independent rolling-window calculation.
