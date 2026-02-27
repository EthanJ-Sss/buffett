import pytest
from unittest.mock import MagicMock

from app.core.llm.prompt_engine import PromptEngine


@pytest.fixture
def mock_loader():
    loader = MagicMock()
    loader.get_system_base.return_value = "你是投资助手。"
    loader.get_persona.return_value = "你是巴菲特模拟器。"
    loader.render_task_prompt.return_value = "请分析苹果公司。"
    return loader


@pytest.fixture
def engine(mock_loader):
    return PromptEngine(prompt_loader=mock_loader)


def test_assemble_chat_prompt(engine):
    prompt = engine.assemble(
        persona="buffett",
        rag_context="护城河是竞争优势...",
        user_message="什么是护城河？",
    )
    assert "投资助手" in prompt
    assert "巴菲特" in prompt
    assert "护城河" in prompt


def test_assemble_analysis_prompt(engine):
    prompt = engine.assemble(
        persona="analyst",
        task="company-analysis",
        task_params={"company_name": "苹果", "ticker": "AAPL"},
        rag_context="苹果有强大的品牌...",
        financial_data="PE: 28, ROE: 150%",
    )
    assert "分析" in prompt


def test_assemble_without_optional_layers(engine):
    prompt = engine.assemble(
        persona="buffett",
        user_message="你好",
    )
    assert "投资助手" in prompt
    assert "巴菲特" in prompt
