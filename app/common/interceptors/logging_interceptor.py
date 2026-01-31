"""
Logging Interceptor
Logs incoming requests and outgoing responses
"""

import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class LoggingInterceptor(BaseHTTPMiddleware):
    """
    Middleware to log all HTTP requests and responses

    """

    async def dispatch(self, request: Request, call_next):
        """
        Intercept request and response

        Args:
            request: Incoming HTTP request
            call_next: Next middleware in chain

        Returns:
            Response: HTTP response
        """
        start_time = time.time()

        # Log incoming request
        logger.info(
            f"Incoming Request: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else None,
            },
        )

        # Process request
        response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Log outgoing response
        logger.info(
            f"Outgoing Response: {response.status_code} - {process_time:.3f}s",
            extra={"status_code": response.status_code, "process_time": process_time},
        )

        # Add custom header with processing time
        response.headers["X-Process-Time"] = str(process_time)

        return response
