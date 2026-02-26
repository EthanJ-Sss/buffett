import pytest
from app.core.rag.context_builder import ContextBuilder
from app.core.rag.retriever import RetrievalResult


@pytest.fixture
def builder():
    return ContextBuilder(max_context_tokens=2000)


@pytest.fixture
def sample_results():
    return [
        RetrievalResult(
            chunk_id="moat_0",
            text="护城河是企业的持续竞争优势" * 10,
            entry_id="moat",
            title="护城河理论",
            author="buffett",
            score=0.9,
            metadata={},
        ),
        RetrievalResult(
            chunk_id="value_0",
            text="内在价值是企业未来现金流的折现值" * 10,
            entry_id="intrinsic-value",
            title="内在价值",
            author="buffett",
            score=0.7,
            metadata={},
        ),
    ]


def test_build_context_string(builder, sample_results):
    context = builder.build_context(sample_results)
    assert "护城河" in context
    assert "[来源:" in context


def test_context_respects_token_limit(builder, sample_results):
    context = builder.build_context(sample_results)
    estimated_tokens = len(context) // 2  # rough estimate for Chinese
    assert estimated_tokens <= 2500  # some buffer


def test_deduplicate_results(builder):
    results = [
        RetrievalResult(
            chunk_id="moat_0", text="Same text", entry_id="moat",
            title="护城河", author="buffett", score=0.9, metadata={},
        ),
        RetrievalResult(
            chunk_id="moat_1", text="Same text", entry_id="moat",
            title="护城河", author="buffett", score=0.8, metadata={},
        ),
    ]
    context = builder.build_context(results)
    assert context.count("Same text") == 1
