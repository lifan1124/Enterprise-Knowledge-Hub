from collections import defaultdict, deque
from time import monotonic

from fastapi import HTTPException, Request

from app.core.config import settings

_requests: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(request: Request) -> None:
    client_host = (
        request.client.host
        if request.client
        else "unknown"
    )

    now = monotonic()
    window_start = now - 60
    timestamps = _requests[client_host]

    while timestamps and timestamps[0] <= window_start:
        timestamps.popleft()

    if len(timestamps) >= settings.RATE_LIMIT_PER_MINUTE:
        raise HTTPException(
            status_code=429,
            detail="Too many requests",
        )

    timestamps.append(now)
