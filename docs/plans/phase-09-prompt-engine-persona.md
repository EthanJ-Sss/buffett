# Phase 9: Prompt 引擎与人格系统

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建 Prompt 引擎，实现设计文档中的六层 Prompt 注入策略和人格切换系统。

**预估时间:** 1天

**依赖:** Phase 5（Prompt 模板）, Phase 7（RAG 引擎）, Phase 8（LLM 客户端）

---

## 交付物

- [x] Prompt 引擎完成（六层注入）
- [x] 人格管理器完成（巴菲特/芒格/教师/分析师切换）
- [x] 任务 Prompt 加载器完成
- [x] 单元测试全部通过

---

## Task 1: Prompt 加载器

**Files:**
- Create: `backend/app/core/llm/prompt_loader.py`
- Test: `backend/tests/core/llm/test_prompt_loader.py`

**Step 1: 编写测试**

```python
# backend/tests/core/llm/test_prompt_loader.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 Prompt 加载器**

```python
# backend/app/core/llm/prompt_loader.py
from pathlib import Path


class PromptLoader:
    def __init__(self, prompts_path: str):
        self.base_path = Path(prompts_path)

    def get_system_base(self) -> str:
        return self._read("system-base.md")

    def get_persona(self, persona_name: str) -> str:
        path = self.base_path / "personas" / f"{persona_name}.md"
        if not path.exists():
            raise FileNotFoundError(f"Persona not found: {persona_name}")
        return path.read_text(encoding="utf-8")

    def get_task_prompt(self, task_name: str) -> str:
        return self._read(f"tasks/{task_name}.md")

    def render_task_prompt(self, task_name: str, **kwargs) -> str:
        template = self.get_task_prompt(task_name)
        return template.format(**kwargs)

    def _read(self, relative_path: str) -> str:
        path = self.base_path / relative_path
        if not path.exists():
            raise FileNotFoundError(f"Prompt file not found: {path}")
        return path.read_text(encoding="utf-8")
```

**Step 4: 运行测试**

```bash
pytest tests/core/llm/test_prompt_loader.py -v
# Expected: 5 passed
```

---

## Task 2: Prompt 引擎（六层组装）

**Files:**
- Create: `backend/app/core/llm/prompt_engine.py`
- Test: `backend/tests/core/llm/test_prompt_engine.py`

**Step 1: 编写测试**

```python
# backend/tests/core/llm/test_prompt_engine.py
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
```

**Step 2: 运行测试，确认失败**

**Step 3: 实现 Prompt 引擎**

```python
# backend/app/core/llm/prompt_engine.py
from app.core.llm.prompt_loader import PromptLoader


class PromptEngine:
    """Six-layer prompt assembly engine.

    Layer 1: System Base    (always present)
    Layer 2: Persona        (selected by mode)
    Layer 3: Task           (selected by function)
    Layer 4: RAG Context    (dynamically retrieved)
    Layer 5: Financial Data (for analysis mode)
    Layer 6: Output Format  (always present)
    """

    OUTPUT_FORMAT_INSTRUCTION = (
        "\n\n输出格式要求：\n"
        "- 使用 Markdown 格式\n"
        "- 引用语录使用 > 格式，标注来源\n"
        "- 提到投资原则时使用 **粗体**\n"
        "- 在涉及具体投资建议时附上免责声明\n"
    )

    def __init__(self, prompt_loader: PromptLoader):
        self.loader = prompt_loader

    def assemble(
        self,
        persona: str,
        user_message: str = "",
        task: str | None = None,
        task_params: dict | None = None,
        rag_context: str = "",
        financial_data: str = "",
        conversation_history: list[dict] | None = None,
    ) -> str:
        """Assemble the full system prompt from all layers."""
        parts = []

        # Layer 1: System Base
        parts.append(self.loader.get_system_base())

        # Layer 2: Persona
        parts.append(self.loader.get_persona(persona))

        # Layer 3: Task (optional)
        if task and task_params:
            parts.append(self.loader.render_task_prompt(task, **task_params))
        elif task:
            parts.append(self.loader.get_task_prompt(task))

        # Layer 4: RAG Context (optional)
        if rag_context:
            parts.append(
                f"以下是相关的投资知识（请在回答时参考）：\n---\n{rag_context}\n---"
            )

        # Layer 5: Financial Data (optional)
        if financial_data:
            parts.append(
                f"以下是相关的财务数据：\n---\n{financial_data}\n---"
            )

        # Layer 6: Output Format
        parts.append(self.OUTPUT_FORMAT_INSTRUCTION)

        return "\n\n".join(parts)
```

**Step 4: 运行测试**

```bash
pytest tests/core/llm/test_prompt_engine.py -v
# Expected: 3 passed
```

---

## Task 3: 提交

```bash
git add .
git commit -m "feat: phase 9 - prompt engine with six-layer assembly and persona system"
```

---

## Review 检查清单

- [ ] Prompt 加载器能正确读取所有模板文件
- [ ] 模板变量替换正确（`{company_name}` 等）
- [ ] 六层 Prompt 组装顺序正确
- [ ] 可选层（RAG/Financial/Task）缺失时不报错
- [ ] 输出格式要求始终附加在末尾
- [ ] 所有测试通过
