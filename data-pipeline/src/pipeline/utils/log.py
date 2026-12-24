import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar

from pythonjsonlogger.json import JsonFormatter

_log_context: ContextVar[dict[str, str]] = ContextVar("log_context", default={})


@contextmanager
def log_context(**fields):
    """Bind key-value correlation fields (e.g. run_id, message_id) to logs in scope."""
    current = _log_context.get()
    updates = {k: str(v) for k, v in fields.items() if v is not None}
    token = _log_context.set({**current, **updates})
    try:
        yield
    finally:
        _log_context.reset(token)


class RunContextFilter(logging.Filter):
    """Attach active run_context fields onto each LogRecord."""

    def filter(self, record: logging.LogRecord) -> bool:
        for key, value in _log_context.get().items():
            if not hasattr(record, key):
                setattr(record, key, value)
        return True


class PrettyFormatter(logging.Formatter):
    """Human-readable formatter that appends active correlation context."""

    def __init__(self):
        super().__init__("%(asctime)s %(levelname)s [%(name)s] %(message)s")

    def format(self, record: logging.LogRecord) -> str:
        formatted = super().format(record)
        ctx = _log_context.get()
        if not ctx:
            return formatted
        ctx_str = " ".join(f"{k}={v}" for k, v in ctx.items())
        first_line, sep, rest = formatted.partition("\n")
        return f"{first_line} ({ctx_str}){sep}{rest}"


def _use_pretty_formatter() -> bool:
    log_format = os.getenv("LOG_FORMAT", "").strip().lower()
    if log_format == "pretty":
        return True
    if log_format == "json":
        return False
    return os.getenv("ENV", "").strip().lower() in ("dev", "local")


def _configure_logger(target_name: str, level: str | int) -> logging.Logger:
    target = logging.getLogger(target_name)
    target.setLevel(level)

    if not target.handlers:
        handler = logging.StreamHandler()
        handler.addFilter(RunContextFilter())
        if _use_pretty_formatter():
            formatter = PrettyFormatter()
        else:
            formatter = JsonFormatter(
                fmt="%(asctime)s %(levelname)s %(name)s %(message)s"
            )
        handler.setFormatter(formatter)
        target.addHandler(handler)

    return target


def setup_logger(name: str) -> logging.Logger:
    level = os.getenv("LOG_LEVEL", logging.INFO)
    logging.getLogger("azure").setLevel(logging.WARNING)

    # Configure the shared "pipeline" parent so all pipeline.* modules inherit
    # a single handler without duplicating records or silently dropping INFO logs.
    _configure_logger("pipeline", level)

    if name == "pipeline" or name.startswith("pipeline."):
        logger = logging.getLogger(name)
        logger.setLevel(level)
        return logger

    return _configure_logger(name, level)
