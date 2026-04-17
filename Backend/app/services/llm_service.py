import json
import logging
from typing import Any

import httpx

_UNSUPPORTED_SCHEMA_KEYWORDS = frozenset(
    {
        "minLength",
        "maxLength",
        "exclusiveMinimum",
        "exclusiveMaximum",
        "pattern",
    }
)


def _strip_schema(node: Any) -> Any:
    """Recursively remove per-field metadata keywords that llama.cpp's grammar
    engine does not support and that cause it to emit an empty response when
    ``strict`` mode is enabled."""
    if isinstance(node, dict):
        return {
            k: _strip_schema(v)
            for k, v in node.items()
            if k not in _UNSUPPORTED_SCHEMA_KEYWORDS
        }
    if isinstance(node, list):
        return [_strip_schema(item) for item in node]
    return node


def _extract_json(text: str, schema_name: str) -> dict[str, Any]:
    """Parse JSON from model output that may contain prose around the JSON object.

    Thinking/reasoning models frequently emit thought text before or after the
    actual JSON payload.  We try a direct parse first, then fall back to
    extracting the outermost ``{...}`` block.
    """
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Find the outermost JSON object boundaries
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = text[start : end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    raise ServiceUnavailableError(
        f"LLM response for '{schema_name}' did not contain parseable JSON."
    )


from app.config import settings
from app.core.exceptions import ServiceUnavailableError
from app.schemas.agent_loop import (
    AGENT_DECISION_SCHEMA,
    GENERATED_EVENT_SCHEMA,
    AgentDecision,
    GeneratedEvent,
    validate_agent_decision,
    validate_generated_event,
)
from app.services.prompt_service import PromptService

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self._base_url = settings.LLM_BASE_URL.rstrip("/")
        self._api_key = settings.LLM_API_KEY
        self._event_model = settings.LLM_EVENT_MODEL.strip()
        self._agent_model = settings.LLM_AGENT_MODEL.strip()
        self._timeout = settings.LLM_TIMEOUT_SECONDS
        self._prompts = PromptService(settings.LLM_PROMPTS_DIR)

    async def generate_event(self) -> GeneratedEvent:
        payload = await self._structured_chat(
            model_name=await self._resolve_model(self._event_model),
            schema_name="generated_event",
            schema=GENERATED_EVENT_SCHEMA,
            messages=[
                {
                    "role": "system",
                    "content": self._prompts.render_json_field(
                        "agent_loop/event_generation.json",
                        "system",
                    ),
                },
                {
                    "role": "user",
                    "content": self._prompts.render_json_field(
                        "agent_loop/event_generation.json",
                        "user",
                    ),
                },
            ],
        )
        return validate_generated_event(payload)

    async def ask_agent_decision(
        self,
        *,
        agent_system_prompt: str,
        context: dict[str, Any],
    ) -> AgentDecision:
        payload = await self._structured_chat(
            model_name=await self._resolve_model(self._agent_model),
            schema_name="agent_decision",
            schema=AGENT_DECISION_SCHEMA,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"{agent_system_prompt.strip()}\n\n"
                        f"{self._prompts.render_json_field('agent_loop/agent_decision.json', 'system_suffix')}"
                    ),
                },
                {
                    "role": "user",
                    "content": self._prompts.render_json_field(
                        "agent_loop/agent_decision.json",
                        "user",
                        context_json=json.dumps(context, default=str, indent=2),
                    ),
                },
            ],
        )
        return validate_agent_decision(payload)

    async def _resolve_model(self, configured_model: str) -> str:
        if configured_model:
            return configured_model

        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.get(f"{self._base_url}/models", headers=headers)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError(
                "LLM provider is unavailable or the model list could not be fetched."
            ) from exc

        data = response.json()
        models = data.get("data") or []
        if not models:
            raise ServiceUnavailableError("LLM provider returned no loaded models.")

        first_model = models[0]
        model_id = first_model.get("id")
        if not isinstance(model_id, str) or not model_id.strip():
            raise ServiceUnavailableError("LLM provider returned an invalid model definition.")
        return model_id

    async def _structured_chat(
        self,
        *,
        model_name: str,
        schema_name: str,
        schema: dict[str, Any],
        messages: list[dict[str, str]],
    ) -> dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": 0.7,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": False,
                    "schema": _strip_schema(schema),
                },
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{self._base_url}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError("LLM chat completion failed.") from exc

        data = response.json()
        logger.debug("LLM raw response for %r: %s", schema_name, json.dumps(data, default=str)[:2000])
        try:
            message = data["choices"][0]["message"]
            content = message.get("content") or message.get("reasoning_content") or ""
        except (KeyError, IndexError, TypeError) as exc:
            raise ServiceUnavailableError("LLM provider returned an unexpected response shape.") from exc

        if isinstance(content, dict):
            return content
        if not isinstance(content, str) or not content.strip():
            raise ServiceUnavailableError("LLM provider returned an empty response.")

        return _extract_json(content, schema_name)
