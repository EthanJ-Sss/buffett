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
