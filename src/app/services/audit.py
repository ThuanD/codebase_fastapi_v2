"""
Audit service for security event logging.
"""

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from src.app.core.logging import get_logger

logger = get_logger(__name__)


class AuditEventType(Enum):
    """Audit event types."""

    LOGIN = "login"
    LOGIN_SUCCESS = "login_success"
    LOGOUT = "logout"
    REGISTER = "register"
    USER_CREATED = "user_created"
    USER_MANAGEMENT = "user_management"
    PASSWORD_CHANGE = "password_change"  # nosec B105 — audit event type, not a password
    PASSWORD_RESET = "password_reset"  # nosec B105 — audit event type, not a password
    TOKEN_REFRESH = "token_refresh"  # nosec B105 — audit event type, not a password
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    PERMISSION_CHANGE = "permission_change"
    ACCESS_DENIED = "access_denied"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    SYSTEM_ERROR = "system_error"
    LOGIN_FAILED = "login_failed"
    API_ERROR = "api_error"
    SECURITY_BREACH = "security_breach"


class AuditSeverity(Enum):
    """Audit severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AuditService:
    """Service for managing audit events."""

    def __init__(self) -> None:
        """Initialize audit service."""
        self.logger = get_logger(__name__)

    def log_event(
        self,
        event_type: AuditEventType,
        severity: AuditSeverity,
        user_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        resource: str | None = None,
        action: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Log an audit event."""
        audit_data = {
            "timestamp": datetime.now(UTC).isoformat(),
            "event_type": event_type.value,
            "severity": severity.value,
            "user_id": user_id,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "resource": resource,
            "action": action,
            "details": details or {},
        }

        # Remove None values
        audit_data = {k: v for k, v in audit_data.items() if v is not None}

        self.logger.info(f"AUDIT_EVENT: {audit_data}")

    def log_login(
        self,
        user_id: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
        success: bool = True,
    ) -> None:
        """Log login event."""
        severity = AuditSeverity.LOW if success else AuditSeverity.MEDIUM
        details = {"success": success}

        self.log_event(
            event_type=AuditEventType.LOGIN,
            severity=severity,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    def log_logout(
        self,
        user_id: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> None:
        """Log logout event."""
        self.log_event(
            event_type=AuditEventType.LOGOUT,
            severity=AuditSeverity.LOW,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    def log_data_access(
        self,
        user_id: str,
        resource: str,
        action: str,
        ip_address: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Log data access event."""
        self.log_event(
            event_type=AuditEventType.DATA_ACCESS,
            severity=AuditSeverity.MEDIUM,
            user_id=user_id,
            resource=resource,
            action=action,
            ip_address=ip_address,
            details=details,
        )

    def log_security_event(
        self,
        event_type: AuditEventType,
        severity: AuditSeverity = AuditSeverity.HIGH,
        details: dict[str, Any] | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        **_kwargs: Any,
    ) -> None:
        """Log security-related event."""
        self.log_event(
            event_type=event_type,
            severity=severity,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    def log_authentication_event(
        self,
        event_type: AuditEventType,
        severity: AuditSeverity = AuditSeverity.MEDIUM,
        user_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        details: dict[str, Any] | None = None,
        **_kwargs: Any,
    ) -> None:
        """Log authentication event (login, token refresh, etc.)."""
        self.log_event(
            event_type=event_type,
            severity=severity,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    def log_user_management_event(
        self,
        event_type: AuditEventType,
        severity: AuditSeverity = AuditSeverity.MEDIUM,
        user_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        details: dict[str, Any] | None = None,
        **_kwargs: Any,
    ) -> None:
        """Log user management event (create, update, delete)."""
        self.log_event(
            event_type=event_type,
            severity=severity,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details=details,
        )

    def log_data_access_event(
        self,
        event_type: AuditEventType = AuditEventType.DATA_ACCESS,
        severity: AuditSeverity = AuditSeverity.MEDIUM,
        user_id: str | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        resource: str | None = None,
        action: str | None = None,
        details: dict[str, Any] | None = None,
        **_kwargs: Any,
    ) -> None:
        """Log data access event."""
        self.log_event(
            event_type=event_type,
            severity=severity,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            resource=resource,
            action=action,
            details=details,
        )


# Global audit service instance
audit_service = AuditService()
