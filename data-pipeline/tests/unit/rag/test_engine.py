import logging
from io import StringIO

from pipeline.rag.engine import _iter_with_progress


class _TtyStringIO(StringIO):
    def isatty(self) -> bool:
        return True


def test_iter_with_progress_writes_tty_bar(monkeypatch):
    buf = _TtyStringIO()
    monkeypatch.setattr("pipeline.rag.engine.sys.stderr", buf)

    items = [[1], [2], [3], [4]]
    result = _iter_with_progress(iter(items), total=len(items), bar_width=10)

    assert result == items
    output = buf.getvalue()
    assert "RAG [##########] 100% (4/4)" in output
    assert output.endswith("\n")


def test_iter_with_progress_logs_milestones_without_tty(monkeypatch, caplog):
    buf = StringIO()
    monkeypatch.setattr("pipeline.rag.engine.sys.stderr", buf)

    items = [[i] for i in range(8)]
    with caplog.at_level(logging.INFO, logger="pipeline.rag.engine"):
        result = _iter_with_progress(iter(items), total=len(items))

    assert result == items
    assert buf.getvalue() == ""
    messages = [r.getMessage() for r in caplog.records]
    assert messages == [
        "RAG progress: 2/8 schools (25%)",
        "RAG progress: 4/8 schools (50%)",
        "RAG progress: 6/8 schools (75%)",
        "RAG progress: 8/8 schools (100%)",
    ]
