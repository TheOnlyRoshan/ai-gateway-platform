import pytest

from app.providers.canned import CannedProvider
from app.providers.mock import MockProvider
from app.providers.registry import create_provider


def test_mock_echoes_prompt_and_counts_tokens():
    result = MockProvider().complete("hello there", model="m")
    assert result.text == "echo: hello there"
    assert result.input_tokens == 2
    assert result.output_tokens == 3


def test_mock_respects_max_tokens():
    result = MockProvider().complete("one two three four", model="m", max_tokens=2)
    assert result.text == "echo: one"


def test_canned_always_returns_its_answer():
    provider = CannedProvider("fixed")
    assert provider.complete("anything", model="m").text == "fixed"
    assert provider.complete("something else", model="m").text == "fixed"


def test_factory_builds_the_right_class():
    assert isinstance(create_provider({"type": "mock"}), MockProvider)
    canned = create_provider({"type": "canned", "answer": "hi"})
    assert isinstance(canned, CannedProvider) and canned.answer == "hi"


def test_factory_rejects_unknown_type():
    with pytest.raises(ValueError, match="unknown provider type 'openai'"):
        create_provider({"type": "openai"})