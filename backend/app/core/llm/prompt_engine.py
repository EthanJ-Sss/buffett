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
