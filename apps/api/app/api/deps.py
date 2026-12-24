from datetime import datetime
from typing import Any, Callable
import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    decode_access_token,
    extract_client_ip,
    has_permission,
    is_widget_origin_allowed,
    mask_ip,
)
from app.models.entities import AdminUser, AuditLog, SystemSetting

bearer_scheme = HTTPBearer(auto_error=False)


def _json_safe(value: Any) -> Any:
    if isinstance(value, (uuid.UUID, datetime)):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> AdminUser:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        ) from exc

    user = db.get(AdminUser, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin account is inactive or not found.",
        )
    return user


def require_permission(*permissions: str) -> Callable:
    def _dependency(current_user: AdminUser = Depends(get_current_admin)) -> AdminUser:
        if not has_permission(current_user.role, permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_user.role}' lacks required permissions: {', '.join(permissions)}.",
            )
        return current_user

    return _dependency


def verify_widget_origin(request: Request, db: Session = Depends(get_db)) -> None:
    """Enforces allowed widget origins configured via SystemSetting('widget_security') or .env."""
    settings = get_settings()
    ws = db.get(SystemSetting, "widget_security")
    raw_origins = (
        str(ws.value.get("allowed_origins"))
        if ws and isinstance(ws.value, dict) and ws.value.get("allowed_origins")
        else settings.widget_allowed_origins
    )
    origins = [o.strip() for o in raw_origins.split(",") if o.strip()]
    origin_hdr = request.headers.get("x-widget-origin") or request.headers.get("origin")
    if not is_widget_origin_allowed(origin_hdr, origins):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Widget origin is not authorized.",
        )


def log_audit_event(
    db: Session,
    *,
    request: Request,
    actor: AdminUser | None,
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: dict | None = None,
) -> None:
    client_ip = extract_client_ip(request)
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            actor_email=actor.email if actor else "anonymous",
            actor_role=actor.role if actor else "anonymous",
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=_json_safe(details or {}),
            ip_masked=mask_ip(client_ip),
            request_id=getattr(request.state, "request_id", None),
        )
    )
    db.commit()
