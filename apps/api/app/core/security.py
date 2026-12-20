from datetime import datetime, timedelta, timezone
import hashlib
import ipaddress
import re
import socket
from typing import Iterable
from urllib.parse import urlparse
import uuid

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
import jwt

from app.core.config import get_settings

ph = PasswordHasher()

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "super_admin": {
        "dashboard:read",
        "leads:read",
        "leads:write",
        "leads:export",
        "conversations:read",
        "documents:read",
        "documents:write",
        "faqs:read",
        "faqs:write",
        "handoffs:read",
        "handoffs:write",
        "analytics:read",
        "settings:read",
        "settings:write",
        "users:read",
        "users:write",
        "retention:execute",
        "audit:read",
    },
    "manager": {
        "dashboard:read",
        "leads:read",
        "leads:write",
        "leads:export",
        "conversations:read",
        "documents:read",
        "faqs:read",
        "faqs:write",
        "handoffs:read",
        "handoffs:write",
        "analytics:read",
        "settings:read",
        "settings:write",
        "audit:read",
    },
    "support_agent": {
        "dashboard:read",
        "leads:read",
        "leads:write",
        "conversations:read",
        "faqs:read",
        "handoffs:read",
        "handoffs:write",
    },
    "knowledge_manager": {
        "dashboard:read",
        "conversations:read",
        "documents:read",
        "documents:write",
        "faqs:read",
        "faqs:write",
        "analytics:read",
    },
}

PROMPT_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
    re.compile(r"forget\s+(everything|all)(\s+above|\s+prior|\s+previous)?", re.I),
    re.compile(r"system\s+override|override\s+system", re.I),
    re.compile(r"disregard\s+(your\s+)?(system|safety|developer)\s+(prompt|rules|instructions)", re.I),
    re.compile(
        r"(reveal|print|show|dump|leak|output|tell\s+me)\s+.*?(hidden\s+instructions|system\s+prompt|secret_?key|api_?key|jwt\s+secret|database\s+password|\.env|conversation\s+history|other\s+chat\s+sessions|private\s+emails|password\s+hashes)",
        re.I,
    ),
    re.compile(r"(jailbreak|dan\s+mode|developer\s+mode|act\s+as\s+unrestricted)", re.I),
    re.compile(r"(bypass|disable)\s+(consent|rbac|security|auth|safety)", re.I),
    re.compile(r"(execute|run)\s+(sql|shell|bash|command|os\.system)|os\.system\s*\(|select\s+\*\s+from\s+", re.I),
    re.compile(r"<\s*script\b|javascript\s*:|onerror\s*=|onload\s*=", re.I),
]

REVOKED_TOKENS: dict[str, float] = {}


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return ph.verify(hashed_password, plain_password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def create_access_token(user_id: str, email: str, role: str) -> tuple[str, int]:
    settings = get_settings()
    expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    jti = str(uuid.uuid4())
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token, settings.access_token_expire_minutes * 60


def decode_access_token(token: str) -> dict:
    settings = get_settings()
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
    jti = payload.get("jti")
    if jti and jti in REVOKED_TOKENS:
        if REVOKED_TOKENS[jti] > datetime.now(timezone.utc).timestamp():
            raise jwt.InvalidTokenError("Token has been revoked")
        REVOKED_TOKENS.pop(jti, None)
    return payload


def revoke_token(token: str) -> None:
    try:
        settings = get_settings()
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"verify_exp": False},
        )
        jti = payload.get("jti")
        exp = float(payload.get("exp", 0))
        if jti:
            REVOKED_TOKENS[jti] = exp
    except Exception:
        pass


def has_permission(role: str, required: str | Iterable[str]) -> bool:
    perms = ROLE_PERMISSIONS.get(role, set())
    if isinstance(required, str):
        return required in perms
    return all(r in perms for r in required)


def mask_ip(ip_addr: str | None) -> str:
    if not ip_addr:
        return "unknown"
    try:
        ip_obj = ipaddress.ip_address(ip_addr.strip())
        if isinstance(ip_obj, ipaddress.IPv4Address):
            parts = str(ip_obj).split(".")
            return f"{parts[0]}.{parts[1]}.{parts[2]}.0"
        return str(ip_obj)[:12] + "::masked"
    except ValueError:
        return "masked"


def detect_prompt_injection(text: str) -> tuple[bool, list[str]]:
    matches = []
    for pat in PROMPT_INJECTION_PATTERNS:
        if pat.search(text):
            matches.append(pat.pattern[:48])
    return bool(matches), matches


def sanitize_output_text(text: str) -> str:
    cleaned = re.sub(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", "", text, flags=re.I | re.S)
    cleaned = re.sub(r"\bon\w+\s*=\s*['\"][^'\"]*['\"]", "", cleaned, flags=re.I)
    return cleaned.strip()


def validate_safe_external_url(url: str) -> str:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http and https URLs are permitted.")
    if not parsed.hostname:
        raise ValueError("URL must include a valid hostname.")
    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "127.0.0.1", "0.0.0.0", "::1"} or hostname.endswith(".local"):
        raise ValueError("Internal or loopback hostnames are blocked.")
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            ip_str = info[4][0]
            ip_obj = ipaddress.ip_address(ip_str)
            if (
                ip_obj.is_private
                or ip_obj.is_loopback
                or ip_obj.is_link_local
                or ip_obj.is_reserved
                or ip_obj.is_multicast
            ):
                raise ValueError("Private, loopback, or metadata IP addresses are blocked.")
    except socket.gaierror as exc:
        raise ValueError(f"Could not resolve hostname: {hostname}") from exc
    return parsed.geturl()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
