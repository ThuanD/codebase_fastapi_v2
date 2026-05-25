"""
Audit middleware for automatic security event logging.
"""

from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from src.app.core.logging import get_logger
from src.app.services.audit import (
    AuditEventType,
    AuditService,
    AuditSeverity,
)

logger = get_logger(__name__)


class AuditMiddleware(BaseHTTPMiddleware):
    """Middleware for automatic audit logging of security events."""

    def __init__(self, app: Any) -> None:
        """Initialize audit middleware."""
        super().__init__(app)
        self.audit_service = AuditService()

        # Paths that require audit logging
        self.audit_paths = {
            "/api/v1/auth/login": AuditEventType.LOGIN_SUCCESS,
            "/api/v1/auth/register": AuditEventType.USER_CREATED,
            "/api/v1/auth/refresh": AuditEventType.TOKEN_REFRESH,
            "/api/v1/users": AuditEventType.USER_MANAGEMENT,
        }

        # HTTP methods to audit
        self.audit_methods = {"POST", "PUT", "DELETE", "PATCH"}

        # Status codes that indicate security events
        self.security_status_codes = {
            401: AuditEventType.ACCESS_DENIED,
            403: AuditEventType.ACCESS_DENIED,
            429: AuditEventType.RATE_LIMIT_EXCEEDED,
        }

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        """Process request and log audit events."""
        # Get request information
        ip_address = self._get_client_ip(request)
        user_agent = request.headers.get("User-Agent")

        # Get user ID if available (from JWT token or session)
        user_id = self._get_user_id(request)

        # Process request
        response = await call_next(request)

        # Log audit events based on request/response (best-effort)
        try:
            self._log_audit_event(
                request,
                response,
                user_id,
                ip_address,
                user_agent,
            )
        except Exception:
            logger.debug("Audit logging failed (non-critical)", exc_info=True)

        return response

    def _log_audit_event(
        self,
        request: Request,
        response: Response,
        user_id: str | None,
        ip_address: str | None,
        user_agent: str | None,
    ) -> None:
        """Log appropriate audit event."""
        method = request.method
        path = str(request.url.path)
        status_code = response.status_code

        # Check for security-related status codes
        if status_code in self.security_status_codes:
            self.audit_service.log_security_event(
                event_type=self.security_status_codes[status_code],
                severity=AuditSeverity.HIGH,
                details={
                    "method": method,
                    "path": path,
                    "status_code": status_code,
                    "user_id": user_id,
                },
                ip_address=ip_address,
                user_agent=user_agent,
            )
            return

        # Check for authentication events
        if path in self.audit_paths:
            if path == "/api/v1/auth/login":
                success = status_code == 200
                self.audit_service.log_authentication_event(
                    event_type=AuditEventType.LOGIN_SUCCESS
                    if success
                    else AuditEventType.LOGIN_FAILED,
                    severity=AuditSeverity.LOW if success else AuditSeverity.MEDIUM,
                    user_id=user_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    details={
                        "method": method,
                        "path": path,
                        "status_code": status_code,
                        "success": success,
                    },
                )

            elif path == "/api/v1/auth/register":
                success = status_code == 201
                self.audit_service.log_user_management_event(
                    event_type=AuditEventType.USER_CREATED if success else AuditEventType.API_ERROR,
                    severity=AuditSeverity.MEDIUM,
                    user_id=user_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    details={
                        "method": method,
                        "path": path,
                        "status_code": status_code,
                        "success": success,
                    },
                )

            elif path == "/api/v1/auth/refresh":
                success = status_code == 200
                self.audit_service.log_authentication_event(
                    event_type=AuditEventType.TOKEN_REFRESH,
                    severity=AuditSeverity.LOW,
                    user_id=user_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    details={
                        "method": method,
                        "path": path,
                        "status_code": status_code,
                        "success": success,
                    },
                )

        # Log data access events for sensitive operations
        if method in self.audit_methods and path.startswith("/api/v1/"):
            self.audit_service.log_data_access_event(
                user_id=user_id or "anonymous",
                resource=path,
                action=method,
                ip_address=ip_address,
                user_agent=user_agent,
                details={
                    "status_code": status_code,
                    "path": path,
                },
            )

        # Log API errors
        if status_code >= 400:
            self.audit_service.log_event(
                event_type=AuditEventType.API_ERROR,
                severity=AuditSeverity.MEDIUM if status_code < 500 else AuditSeverity.HIGH,
                user_id=user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                resource=path,
                action=method,
                details={
                    "status_code": status_code,
                    "error": True,
                },
            )

    def _get_client_ip(self, request: Request) -> str | None:
        """Get client IP address from request."""
        # Check for forwarded headers first
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # Fall back to client IP
        return request.client.host if request.client else None

    def _get_user_id(self, request: Request) -> str | None:
        """Get user ID from request (JWT token or session)."""
        # Check for Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            # Placeholder: would parse JWT token and extract user_id
            pass

        return None

    def _get_event_severity(self, method: str, status_code: int) -> AuditSeverity:
        """Get audit event severity based on method and status code."""
        if status_code >= 500:
            return AuditSeverity.HIGH
        elif status_code >= 400:
            return AuditSeverity.MEDIUM
        elif method in ["DELETE", "PUT", "PATCH"]:
            return AuditSeverity.MEDIUM
        else:
            return AuditSeverity.LOW


class AuditLogger:
    """Helper class for manual audit logging."""

    def __init__(self) -> None:
        """Initialize audit logger."""
        self.audit_service = AuditService()

    def log_login_attempt(
        self,
        email: str,
        success: bool,
        ip_address: str | None = None,
        user_agent: str | None = None,
        user_id: str | None = None,
    ) -> None:
        """Log login attempt."""
        event_type = AuditEventType.LOGIN_SUCCESS if success else AuditEventType.LOGIN_FAILED

        self.audit_service.log_authentication_event(
            event_type=event_type,
            severity=AuditSeverity.LOW if success else AuditSeverity.MEDIUM,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"email": email, "success": success},
        )

    def log_user_action(
        self,
        action: str,
        user_id: str,
        resource: str,
        details: dict[str, Any] | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> None:
        """Log user action."""
        self.audit_service.log_data_access_event(
            user_id=user_id,
            resource=resource,
            action=action,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    def log_security_breach(
        self,
        details: dict[str, Any],
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> None:
        """Log security breach."""
        self.audit_service.log_security_event(
            event_type=AuditEventType.SECURITY_BREACH,
            severity=AuditSeverity.CRITICAL,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent,
        )


# Global audit logger instance
audit_logger = AuditLogger()
