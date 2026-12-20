from typing import Callable
import uuid

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, has_permission, mask_ip
from app.models.entities import AdminUser, AuditLog

bearer_scheme = HTTPBearer(auto_error=False)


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
    client_ip = request.client.host if request.client else None
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            actor_email=actor.email if actor else "anonymous",
            actor_role=actor.role if actor else "anonymous",
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details or {},
            ip_masked=mask_ip(client_ip),
            request_id=getattr(request.state, "request_id", None),
        )
    )
    db.commit()
