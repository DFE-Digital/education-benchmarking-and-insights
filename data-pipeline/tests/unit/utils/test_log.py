import json
import logging
from io import StringIO

from pythonjsonlogger.json import JsonFormatter

from pipeline.utils.log import PrettyFormatter, log_context, setup_logger


def _emit_exception_and_capture(logger: logging.Logger) -> str:
    stream = StringIO()
    handler = _find_handler(logger)
    handler.setStream(stream)
    try:
        raise ValueError("boom")
    except ValueError:
        logger.exception("something failed")
    return stream.getvalue()


def _find_handler(logger: logging.Logger) -> logging.StreamHandler:
    current = logger
    while current:
        if current.handlers:
            return current.handlers[0]
        current = current.parent
    raise AssertionError(f"No handler found for logger {logger.name}")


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

    assert isinstance(logger.handlers[0].formatter, PrettyFormatter)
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
    assert isinstance(logger.handlers[0].formatter, PrettyFormatter)


def test_log_context_attaches_fields_to_json_and_resets(monkeypatch):
    monkeypatch.delenv("ENV", raising=False)
    monkeypatch.delenv("LOG_FORMAT", raising=False)

    logger = setup_logger("test.log.context_json")
    logger.handlers.clear()
    logger = setup_logger("test.log.context_json")

    stream = StringIO()
    logger.handlers[0].setStream(stream)

    with log_context(run_id=2025, run_type="default", empty=None):
        logger.info("inside context")
    logger.info("outside context")

    lines = [json.loads(line) for line in stream.getvalue().strip().splitlines()]
    assert lines[0]["run_id"] == "2025"
    assert lines[0]["run_type"] == "default"
    assert "empty" not in lines[0]
    assert "run_id" not in lines[1]


def test_log_context_formats_pretty_prefix(monkeypatch):
    monkeypatch.setenv("ENV", "dev")
    monkeypatch.delenv("LOG_FORMAT", raising=False)

    logger = setup_logger("test.log.context_pretty")
    logger.handlers.clear()
    logger = setup_logger("test.log.context_pretty")

    with log_context(run_id="2025", message_id="msg-1"):
        output = _emit_exception_and_capture(logger)

    first_line = output.splitlines()[0]
    assert "ERROR [test.log.context_pretty] something failed" in first_line
    assert "(run_id=2025 message_id=msg-1)" in first_line
    assert "Traceback (most recent call last):" in output


def test_pipeline_child_logger_shares_parent_handler(monkeypatch):
    monkeypatch.delenv("ENV", raising=False)
    monkeypatch.delenv("LOG_FORMAT", raising=False)

    logging.getLogger("pipeline").handlers.clear()
    child = setup_logger("pipeline.test.child")

    assert child.handlers == []
    assert len(logging.getLogger("pipeline").handlers) == 1
    output = _emit_exception_and_capture(child)
    parsed = json.loads(output)
    assert parsed["name"] == "pipeline.test.child"
