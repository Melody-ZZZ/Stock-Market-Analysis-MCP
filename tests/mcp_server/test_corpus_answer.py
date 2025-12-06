"""Tests for corpus answer tool."""

import pytest

from mcp_server.schemas import AnswerWithCitations
from mcp_server.tools.corpus_answer import corpus_answer


def test_corpus_answer_returns_answer_with_citations():
    """Test that corpus_answer returns an AnswerWithCitations object."""
    query = "What are carbon pricing mechanisms?"
    result = corpus_answer(query)

    assert isinstance(result, AnswerWithCitations)
    assert isinstance(result.answer, str)
    assert len(result.answer) > 0
    assert isinstance(result.sources, list)
    assert len(result.sources) > 0


def test_corpus_answer_has_valid_sources():
    """Test that sources have required fields and valid scores."""
    query = "urban planning"
    result = corpus_answer(query)

    for source in result.sources:
        assert hasattr(source, "doc_id")
        assert hasattr(source, "snippet")
        assert hasattr(source, "score")
        assert 0.0 <= source.score <= 1.0
        assert len(source.snippet) > 0


def test_corpus_answer_with_different_queries():
    """Test corpus answer with different types of queries."""
    queries = [
        "climate policy",
        "AI ethics",
        "public health interventions",
        "sustainable cities",
    ]

    for query in queries:
        result = corpus_answer(query)
        assert isinstance(result, AnswerWithCitations)
        assert len(result.sources) > 0


@pytest.mark.parametrize(
    "query",
    [
        "What is carbon pricing?",
        "How does AI bias occur?",
        "What are social determinants of health?",
    ],
)
def test_corpus_answer_parametrized(query: str):
    """Parametrized test for different queries."""
    result = corpus_answer(query)
    assert isinstance(result, AnswerWithCitations)
    assert result.answer is not None
    assert len(result.sources) >= 1
