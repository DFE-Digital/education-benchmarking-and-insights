import logging
import os
from contextlib import contextmanager
from contextvars import ContextVar

from pythonjsonlogger.json import JsonFormatter

_log_context: ContextVar[dict[str, str]] = ContextVar("log_context", default={})


def get_log_context() -> dict[str, str]:
    """Return a copy of the active log correlation context."""
    return dict(_log_context.get())


def set_log_context(fields: dict[str, str]) -> None:
    """Replace the active log correlation context (useful in worker processes)."""
    _log_context.set({k: str(v) for k, v in fields.items() if v is not None})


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
    """Human-readable formatter that omits timestamps and appends active context."""

    def __init__(self):
        super().__init__("%(levelname)s [%(name)s] %(message)s")

    def format(self, record: logging.LogRecord) -> str:
        formatted = super().format(record)
        first_line, sep, rest = formatted.partition("\n")
        short_name = record.name.removeprefix("pipeline.")
        if short_name != record.name:
            first_line = first_line.replace(f"[{record.name}]", f"[{short_name}]", 1)

        ctx = _log_context.get()
        if not ctx:
            return f"{first_line}{sep}{rest}"

        parts = []
        run_type = ctx.get("run_type")
        run_id = ctx.get("run_id")
        if run_type and run_id:
            parts.append(f"[{run_type}:{run_id}]")
        elif run_id:
            parts.append(f"[{run_id}]")
        elif run_type:
            parts.append(f"[{run_type}]")

        for key, value in ctx.items():
            if key not in ("run_type", "run_id"):
                parts.append(f"{key}={value}")

        ctx_str = " ".join(parts)
        return f"{first_line} {ctx_str}{sep}{rest}"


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

    formatter = (
        PrettyFormatter()
        if _use_pretty_formatter()
        else JsonFormatter(fmt="%(asctime)s %(levelname)s %(name)s %(message)s")
    )

    if not target.handlers:
        handler = logging.StreamHandler()
        handler.addFilter(RunContextFilter())
        handler.setFormatter(formatter)
        target.addHandler(handler)
    else:
        for handler in target.handlers:
            if type(handler.formatter) is not type(formatter):
                handler.setFormatter(formatter)

    return target


def setup_logger(name: str) -> logging.Logger:
    level = os.getenv("LOG_LEVEL", logging.INFO)
    logging.getLogger("azure").setLevel(logging.WARNING)

    # Configure the shared "pipeline" parent so all pipeline.* modules inherit
    # a single handler without duplicating records or silently dropping INFO logs.
    _configure_logger("pipeline", level)
    logger = logging.getLogger(name)
    logger.setLevel(level)
    return logger
