"""
Input validation and sanitization middleware.
"""

import json as _json
from collections.abc import Awaitable, Callable, Mapping
from typing import Any
from urllib.parse import unquote

import bleach
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.core.logging import get_logger
from src.app.schemas.errors import create_validation_error

logger = get_logger(__name__)


class ValidationMiddleware(BaseHTTPMiddleware):
    """Middleware for input validation and sanitization."""

    def __init__(self, app: Any) -> None:
        """Initialize validation middleware."""
        super().__init__(app)
        self.max_content_length = 10 * 1024 * 1024  # 10MB

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Validate and sanitize request data."""
        # Check content length
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > self.max_content_length:
            logger.warning(
                f"Request too large: {content_length} bytes",
                extra={"url": str(request.url)},
            )
            return Response(
                content='{"detail": "Request entity too large"}',
                status_code=413,
                media_type="application/json",
            )

        # Get correlation ID if available
        correlation_id = getattr(request.state, "correlation_id", None)

        # Validate URL parameters
        if self._validate_url_params(str(request.url)):
            logger.warning(
                "Malicious URL parameters detected",
                extra={"correlation_id": correlation_id, "url": str(request.url)},
            )
            error_response = create_validation_error(
                "Invalid URL parameters detected",
                details={"url": str(request.url)},
            )
            return Response(
                content=_json.dumps({"detail": error_response.detail}),
                status_code=422,
                media_type="application/json",
            )

        # Validate request headers for XSS
        if self._validate_headers(request.headers):
            logger.warning(
                "Malicious headers detected",
                extra={"correlation_id": correlation_id, "headers": dict(request.headers)},
            )
            error_response = create_validation_error(
                "Malicious headers detected",
                details={"headers": dict(request.headers)},
            )
            return Response(
                content=_json.dumps({"detail": error_response.detail}),
                status_code=422,
                media_type="application/json",
            )

        # Validate request body for XSS
        if await self._validate_request_body(request):
            logger.warning(
                "Malicious request body detected",
                extra={"correlation_id": correlation_id, "url": str(request.url)},
            )
            error_response = create_validation_error(
                "Malicious request body detected",
                details={"url": str(request.url)},
            )
            return Response(
                content=_json.dumps({"detail": error_response.detail}),
                status_code=422,
                media_type="application/json",
            )

        # Process request
        response = await call_next(request)

        # Add correlation ID to response if not already present
        if correlation_id and "X-Correlation-ID" not in response.headers:
            response.headers["X-Correlation-ID"] = correlation_id

        return response

    def _validate_url_params(self, url: str) -> bool:
        """Validate URL parameters for XSS content using bleach."""
        try:
            decoded_url = unquote(url)
        except Exception:
            return True

        # Check for XSS using bleach
        if self._detect_xss(decoded_url):
            return True

        return False

    def _validate_headers(self, headers: Mapping[str, str]) -> bool:
        """Validate request headers for XSS content."""
        for _header_name, header_value in headers.items():
            if header_value and self._detect_xss(str(header_value)):
                return True
        return False

    async def _validate_request_body(self, request: Request) -> bool:
        """Validate request body for XSS content."""
        try:
            # Get content type
            content_type = request.headers.get("content-type", "")

            # Only validate text-based content
            if content_type.startswith(
                ("application/json", "application/x-www-form-urlencoded", "text/")
            ):
                body = await request.body()
                if body:
                    body_text = body.decode("utf-8", errors="ignore")
                    if self._detect_xss(body_text):
                        return True

        except Exception:
            # If we can't read the body, err on safe side
            return True

        return False

    def _detect_xss(self, text: str) -> bool:
        """Detect XSS attempts using bleach."""
        if not text:
            return False

        # Check for HTML tags that shouldn't be in URLs/headers/body
        dangerous_tags = [
            "script",
            "iframe",
            "object",
            "embed",
            "link",
            "meta",
            "form",
            "input",
            "style",
        ]

        for tag in dangerous_tags:
            if f"<{tag}" in text.lower() or f"</{tag}" in text.lower():
                return True

        # Check for JavaScript patterns
        js_patterns = [
            "javascript:",
            "vbscript:",
            "data:",
            "onload=",
            "onerror=",
            "onclick=",
            "onmouseover=",
            "onfocus=",
            "onblur=",
            "onchange=",
            "onsubmit=",
            "onkeydown=",
            "onkeyup=",
            "onkeypress=",
            "eval(",
        ]

        text_lower = text.lower()
        for pattern in js_patterns:
            if pattern in text_lower:
                return True

        # Use bleach to clean and compare
        cleaned = bleach.clean(text, tags=[], attributes={})
        if cleaned != text:
            # If cleaning changed the text, there was likely HTML/XSS content
            return True

        return False
