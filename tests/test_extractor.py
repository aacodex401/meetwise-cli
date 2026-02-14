"""Tests for extractor module."""

import pytest
from meetwise.core.extractor import parse_llm_response


def test_parse_clean_json():
    """Test parsing clean JSON response."""
    response = '{"decisions": [], "action_items": []}'
    result = parse_llm_response(response)
    assert result == {"decisions": [], "action_items": []}


def test_parse_json_with_markdown():
    """Test parsing JSON wrapped in markdown code blocks."""
    response = '''```json
{"decisions": [{"id": "d1", "decision": "test"}]}
```'''
    result = parse_llm_response(response)
    assert len(result["decisions"]) == 1


def test_parse_json_with_extra_text():
    """Test parsing JSON with surrounding text."""
    response = '''Here is the extracted data:
{"decisions": [], "action_items": []}
That's all I found.'''
    result = parse_llm_response(response)
    assert "decisions" in result


def test_parse_invalid_json():
    """Test that invalid JSON raises ValueError."""
    with pytest.raises(ValueError):
        parse_llm_response("not json at all")
