import pytest
from app.core.llm.streaming import SSEFormatter


def test_format_sse_data():
    formatted = SSEFormatter.format_data({"content": "hello"})
    assert formatted.startswith("data: ")
    assert formatted.endswith("\n\n")


def test_format_sse_done():
    formatted = SSEFormatter.format_done()
    assert "done" in formatted.lower() or "[DONE]" in formatted


def test_format_sse_error():
    formatted = SSEFormatter.format_error("Something went wrong")
    assert "error" in formatted
