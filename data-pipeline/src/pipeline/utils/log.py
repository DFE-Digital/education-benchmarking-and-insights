import logging
import os

from pythonjsonlogger.json import JsonFormatter


def _use_pretty_formatter() -> bool:
    log_format = os.getenv("LOG_FORMAT", "").strip().lower()
    if log_format == "pretty":
        return True
    if log_format == "json":
        return False
    return os.getenv("ENV", "").strip().lower() in ("dev", "local")


def setup_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(os.getenv("LOG_LEVEL", logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler()
        if _use_pretty_formatter():
            formatter = logging.Formatter(
                "%(asctime)s %(levelname)s [%(name)s] %(message)s"
            )
        else:
            formatter = JsonFormatter(
                fmt="%(asctime)s %(levelname)s %(name)s %(message)s"
            )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
