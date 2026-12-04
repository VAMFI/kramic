"""Minimal dev API gateway shim calling the rate limiter."""

from typing import Protocol


class Limiter(Protocol):
    def allow_request(self, tenant_id: str, endpoint: str, now_epoch: float) -> bool: ...


def handle_request(limiter: Limiter, tenant_id: str, endpoint: str, now_epoch: float) -> tuple[int, str]:
    if not limiter.allow_request(tenant_id, endpoint, now_epoch):
        return 429, "rate_limited"
    return 200, "ok"
