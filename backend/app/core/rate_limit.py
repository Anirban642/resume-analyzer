import time
from collections import defaultdict, deque

from fastapi import Request

from app.core.config import get_settings
from app.core.errors import AppError

RATE_LIMIT_MAX_REQUESTS = get_settings().rate_limit_max_requests
RATE_LIMIT_WINDOW_SECONDS = 60

_request_timestamps: dict[str, deque[float]] = defaultdict(deque)


def reset_rate_limits() -> None:
    """Clear stored timestamps (used by unit tests)."""
    _request_timestamps.clear()


def check_rate_limit(request: Request) -> None:
    """Allow up to RATE_LIMIT_MAX_REQUESTS per client IP within the sliding window."""
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    cutoff = now - RATE_LIMIT_WINDOW_SECONDS

    timestamps = _request_timestamps[client_ip]
    while timestamps and timestamps[0] <= cutoff:
        timestamps.popleft()

    if len(timestamps) >= RATE_LIMIT_MAX_REQUESTS:
        raise AppError(
            429,
            "rate_limit_exceeded",
            "Too many analysis requests. Please wait a minute and try again.",
        )

    timestamps.append(now)
