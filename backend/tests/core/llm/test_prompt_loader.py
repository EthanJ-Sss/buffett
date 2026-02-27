import pytest
from pathlib import Path

from app.core.llm.prompt_loader import PromptLoader


@pytest.fixture
def prompt_dir(tmp_path):
    prompts = tmp_path / "prompts"
    prompts.mkdir()
    (prompts / "system-base.md").write_text("你是投资助手。", encoding="utf-8")

    personas = prompts / "personas"
    personas.mkdir()
    (personas / "buffett.md").write_text(
        "你是沃伦·巴菲特的思想模拟器。\n友善、幽默。", encoding="utf-8"
    )
    (personas / "munger.md").write_text(
        "你是查理·芒格的思想模拟器。\n直率、犀利。", encoding="utf-8"
    )

    tasks = prompts / "tasks"
    tasks.mkdir()
    (tasks / "company-analysis.md").write_text(
        "请分析 {company_name} ({ticker})。", encoding="utf-8"
    )
    return tmp_path


@pytest.fixture
def loader(prompt_dir):
    return PromptLoader(str(prompt_dir / "prompts"))


def test_load_system_base(loader):
    base = loader.get_system_base()
    assert "投资助手" in base


def test_load_persona(loader):
    persona = loader.get_persona("buffett")
    assert "巴菲特" in persona


def test_load_persona_invalid(loader):
    with pytest.raises(FileNotFoundError):
        loader.get_persona("unknown_persona")


def test_load_task_prompt(loader):
    task = loader.get_task_prompt("company-analysis")
    assert "{company_name}" in task


def test_render_task_prompt(loader):
    rendered = loader.render_task_prompt(
        "company-analysis",
        company_name="苹果",
        ticker="AAPL",
    )
    assert "苹果" in rendered
    assert "AAPL" in rendered
