from __future__ import annotations

import time
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from loguru import logger

RequestHandler = Callable[[Request], Awaitable[Response]]


async def request_logging_middleware(request: Request, call_next: RequestHandler) -> Response:
    """Log basic request/response information using Loguru defaults."""
    started_at = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        elapsed_ms = (time.perf_counter() - started_at) * 1000
        logger.exception(
            "request_failed method={} path={} elapsed_ms={:.2f}",
            request.method,
            request.url.path,
            elapsed_ms,
        )
        raise

    elapsed_ms = (time.perf_counter() - started_at) * 1000
    logger.info(
        "request method={} path={} status={} elapsed_ms={:.2f}",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response
