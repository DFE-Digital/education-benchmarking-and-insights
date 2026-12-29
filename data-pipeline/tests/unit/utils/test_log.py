import json
import logging
from io import StringIO

from pythonjsonlogger.json import JsonFormatter

from pipeline.utils.log import setup_logger


def _emit_exception_and_capture(logger: logging.Logger) -> str:
    stream = StringIO()
    logger.handlers[0].setStream(stream)
    try:
        raise ValueError("boom")
    except ValueError:
        logger.exception("something failed")
    return stream.getvalue()


def test_setup_logger_uses_json_formatter_by_default(monkeypatch):
    monkeypatch.delenv("ENV", raising=False)
    monkeypatch.delenv("LOG_FORMAT", raising=False)

    logger = setup_logger("test.log.default")
    logger.handlers.clear()
    logger = setup_logger("test.log.default")

    assert isinstance(logger.handlers[0].formatter, JsonFormatter)
    output = _emit_exception_and_capture(logger)
    parsed = json.loads(output)
    assert parsed["levelname"] == "ERROR"
    assert parsed["message"] == "something failed"
    assert "ValueError: boom" in parsed["exc_info"]


def test_setup_logger_uses_pretty_formatter_in_dev(monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.delenv("LOG_FORMAT", raising=False)

    logger = setup_logger("test.log.dev")
    logger.handlers.clear()
    logger = setup_logger("test.log.dev")

    assert not isinstance(logger.handlers[0].formatter, JsonFormatter)
    output = _emit_exception_and_capture(logger)
    assert "ERROR [test.log.dev] something failed" in output
    assert "Traceback (most recent call last):" in output
    assert "ValueError: boom" in output


def test_setup_logger_respects_log_format_override(monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.setenv("LOG_FORMAT", "json")

    logger = setup_logger("test.log.override_json")
    logger.handlers.clear()
    logger = setup_logger("test.log.override_json")
    assert isinstance(logger.handlers[0].formatter, JsonFormatter)

    monkeypatch.delenv("ENV", raising=False)
    monkeypatch.setenv("LOG_FORMAT", "pretty")

    logger = setup_logger("test.log.override_pretty")
    logger.handlers.clear()
    logger = setup_logger("test.log.override_pretty")
    assert not isinstance(logger.handlers[0].formatter, JsonFormatter)
