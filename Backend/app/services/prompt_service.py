import json
from pathlib import Path
from typing import Any


class PromptService:
    def __init__(self, prompts_dir: Path) -> None:
        self._prompts_dir = prompts_dir

    def load_text(self, relative_path: str) -> str:
        prompt_path = self._prompts_dir / relative_path
        return prompt_path.read_text(encoding="utf-8").strip()

    def load_json(self, relative_path: str) -> dict[str, Any]:
        prompt_path = self._prompts_dir / relative_path
        return json.loads(prompt_path.read_text(encoding="utf-8"))

    def render_text(self, relative_path: str, **values: str) -> str:
        content = self.load_text(relative_path)
        for key, value in values.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        return content

    def render_json_field(self, relative_path: str, field_name: str, **values: str) -> str:
        prompt_definition = self.load_json(relative_path)
        content = str(prompt_definition[field_name]).strip()
        for key, value in values.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        return content
