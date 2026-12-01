from collections import defaultdict, deque
import time

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.presentation.schemas.health_schema import ErrorResponse

EXEMPT_PATHS = {"/", "/docs", "/redoc", "/openapi.json"}


class InMemoryRateLimitMiddleware(BaseHTTPMiddleware):
    """Lightweight sliding-window rate limiter returning controlled HTTP 429 (RNF-002)."""

    def __init__(self, app, max_requests: int = 120, window_seconds: int = 60) -> None:
        super().__init__(app)
        self._max_requests = max_requests
        self._window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        if request.url.path in EXEMPT_PATHS or request.method in ("OPTIONS", "HEAD"):
            return await call_next(request)

        forwarded_for = request.headers.get("x-forwarded-for", "").strip()
        if forwarded_for:
            client_key = forwarded_for.split(",")[0].strip() or "unknown"
        else:
            client_key = request.client.host if request.client else "unknown"
        now = time.monotonic()
        cutoff = now - self._window_seconds
        bucket = self._buckets[client_key]

        while bucket and bucket[0] < cutoff:
            bucket.popleft()

        if len(bucket) >= self._max_requests:
            payload = ErrorResponse(
                code="RATE_LIMIT_EXCEEDED",
                message="Se recibieron demasiadas solicitudes. Espere unos segundos e intente nuevamente.",
                details=None,
            )
            return JSONResponse(status_code=429, content=payload.model_dump())

        bucket.append(now)
        return await call_next(request)
