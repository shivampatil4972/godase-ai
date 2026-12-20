import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any

_SECRET_URL_RE = re.compile(r"([?&]key=)[^&\s\"']+", re.IGNORECASE)
_BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.IGNORECASE)


def _redact_secrets(text: str) -> str:
    text = _SECRET_URL_RE.sub(r"\1[REDACTED]", text)
    return _BEARER_RE.sub(r"\1[REDACTED]", text)


class StructuredJsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": _redact_secrets(record.getMessage()),
        }
        extra_keys = (
            "request_id",
            "session_ref",
            "processing_ms",
            "retrieval_ms",
            "ai_provider",
            "tokens_input",
            "tokens_output",
            "source_ids",
            "tool_status",
            "error_category",
        )
        for key in extra_keys:
            val = getattr(record, key, None)
            if val is not None:
                payload[key] = val
        if record.exc_info:
            payload["exception"] = _redact_secrets(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False)


def configure_logging(level: str = "INFO") -> None:
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredJsonFormatter())
    root.handlers.clear()
    root.addHandler(handler)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
