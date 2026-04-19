"""Structured audit logging for security-sensitive events."""

import json
import logging
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from starlette.requests import Request


class AuditAction(str, Enum):
    LOGIN_SUCCESS = "auth.login.success"
    LOGIN_FAILURE = "auth.login.failure"
    LOGOUT = "auth.logout"
    LOGOUT_ALL = "auth.logout_all"
    TOKEN_REFRESH = "auth.token.refresh"
    TOKEN_REFRESH_FAILURE = "auth.token.refresh_failure"
    SWAP_EXECUTED = "market.swap"
    TRANSFER_EXECUTED = "market.transfer"
    USER_DEACTIVATED = "user.deactivated"
    RATE_LIMIT_HIT = "security.rate_limit"
    WS_AUTH_FAILURE = "security.ws_auth_failure"


_audit_logger = logging.getLogger("audit")

if not _audit_logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    _audit_logger.addHandler(handler)
    _audit_logger.setLevel(logging.INFO)
    _audit_logger.propagate = False


def audit_log(
    action: AuditAction,
    *,
    user_id: str | None = None,
    request: Request | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    """Emit a structured JSON audit log entry."""
    entry: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action.value,
    }

    if user_id:
        entry["user_id"] = user_id

    if request:
        entry["ip"] = request.client.host if request.client else "unknown"
        entry["user_agent"] = request.headers.get("user-agent", "")
        entry["method"] = request.method
        entry["path"] = str(request.url.path)

    if details:
        entry["details"] = details

    _audit_logger.info(json.dumps(entry))
