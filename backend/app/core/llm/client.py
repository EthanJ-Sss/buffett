import logging
from dataclasses import dataclass
from typing import AsyncIterator

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""


class LLMClient:
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        base_url: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        timeout: float = 120,
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        logger.info("[LLMClient] model=%s, base_url=%s, timeout=%ss", model, base_url or "default", timeout)
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    def build_messages(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
    ) -> list[dict]:
        messages = [{"role": "system", "content": system_prompt}]
        if conversation_history:
            messages.extend(conversation_history)
        messages.append({"role": "user", "content": user_message})
        return messages

    async def chat(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> LLMResponse:
        """Non-streaming chat completion."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        effective_tokens = max_tokens or self.max_tokens
        logger.info("[LLM] chat start — model=%s, max_tokens=%d, messages=%d", self.model, effective_tokens, len(messages))
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_completion_tokens=effective_tokens,
            stream=False,
        )
        choice = response.choices[0]
        content = choice.message.content or ""
        logger.info("[LLM] chat done — content_len=%d, prompt_tokens=%d, completion_tokens=%d",
                     len(content), response.usage.prompt_tokens, response.usage.completion_tokens)
        return LLMResponse(
            content=content,
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            model=response.model,
        )

    async def chat_stream(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Streaming chat completion, yields content chunks."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature or self.temperature,
            max_completion_tokens=max_tokens or self.max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
