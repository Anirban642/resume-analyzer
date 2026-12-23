from unittest.mock import MagicMock

import pytest

from app.core.errors import AppError
from app.core.rate_limit import (
    RATE_LIMIT_MAX_REQUESTS,
    check_rate_limit,
    reset_rate_limits,
)


def _mock_request(ip: str = "127.0.0.1") -> MagicMock:
    req = MagicMock()
    req.client.host = ip
    return req


def test_rate_limit_blocks_after_max_requests() -> None:
    reset_rate_limits()
    req = _mock_request()
    for _ in range(RATE_LIMIT_MAX_REQUESTS):
        check_rate_limit(req)

    with pytest.raises(AppError) as exc_info:
        check_rate_limit(req)

    assert exc_info.value.status_code == 429
    assert exc_info.value.code == "rate_limit_exceeded"
