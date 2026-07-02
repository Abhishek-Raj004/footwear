from collections import defaultdict, deque
from time import time

from fastapi import HTTPException, Request, status

from app.core.config import get_settings

_requests: dict[str, deque[float]] = defaultdict(deque)


def rate_limit_dependency(request: Request) -> None:
    settings = get_settings()
    ip = request.client.host if request.client else "unknown"
    key = f"{ip}:{request.url.path}"
    now = time()
    window_start = now - settings.rate_limit_window_seconds
    queue = _requests[key]
    while queue and queue[0] < window_start:
        queue.popleft()
    if len(queue) >= settings.rate_limit_max_requests:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded, try again later.",
        )
    queue.append(now)
