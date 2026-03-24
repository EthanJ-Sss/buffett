import logging
from dataclasses import dataclass, field
from typing import AsyncIterator

from openai import AsyncOpenAI, APIConnectionError, APITimeoutError

logger = logging.getLogger(__name__)

_RETRIABLE_EXCEPTIONS = (APIConnectionError, APITimeoutError, ConnectionError, TimeoutError, OSError)


@dataclass
class LLMResponse:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    model: str = ""
    used_fallback: bool = False


@dataclass
class LLMProviderConfig:
    api_key: str
    model: str
    base_url: str | None = None
    label: str = ""


class LLMClient:
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4",
        base_url: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        timeout: float = 120,
        fallback: LLMProviderConfig | None = None,
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._timeout = timeout

        logger.info("[LLMClient] primary: model=%s, base_url=%s, timeout=%ss", model, base_url or "default", timeout)
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

        self._fallback_client: AsyncOpenAI | None = None
        self._fallback_model: str | None = None
        if fallback and fallback.api_key:
            self._fallback_model = fallback.model
            self._fallback_client = AsyncOpenAI(
                api_key=fallback.api_key, base_url=fallback.base_url, timeout=timeout,
            )
            logger.info(
                "[LLMClient] fallback: model=%s, base_url=%s (%s)",
                fallback.model, fallback.base_url or "default", fallback.label or "backup",
            )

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
        """Non-streaming chat completion with automatic fallback."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        effective_tokens = max_tokens or self.max_tokens
        temp = temperature or self.temperature

        try:
            return await self._do_chat(self.client, self.model, messages, temp, effective_tokens, fallback_used=False)
        except _RETRIABLE_EXCEPTIONS as primary_err:
            if not self._fallback_client:
                raise
            logger.warning("[LLM] primary failed (%s: %s), switching to fallback model=%s",
                           type(primary_err).__name__, primary_err, self._fallback_model)
            return await self._do_chat(
                self._fallback_client, self._fallback_model, messages, temp, effective_tokens, fallback_used=True,
            )

    async def _do_chat(
        self,
        client: AsyncOpenAI,
        model: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
        *,
        fallback_used: bool,
    ) -> LLMResponse:
        tag = "fallback" if fallback_used else "primary"
        logger.info("[LLM] chat start (%s) — model=%s, max_tokens=%d, messages=%d", tag, model, max_tokens, len(messages))
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_tokens,
            stream=False,
        )
        content = response.choices[0].message.content or ""
        logger.info("[LLM] chat done (%s) — model=%s, content_len=%d, prompt_tokens=%d, completion_tokens=%d",
                     tag, response.model, len(content), response.usage.prompt_tokens, response.usage.completion_tokens)
        return LLMResponse(
            content=content,
            prompt_tokens=response.usage.prompt_tokens,
            completion_tokens=response.usage.completion_tokens,
            model=response.model,
            used_fallback=fallback_used,
        )

    async def chat_stream(
        self,
        system_prompt: str,
        user_message: str,
        conversation_history: list[dict] | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Streaming chat completion with automatic fallback."""
        messages = self.build_messages(
            system_prompt, user_message, conversation_history
        )
        effective_tokens = max_tokens or self.max_tokens
        temp = temperature or self.temperature

        try:
            async for chunk in self._do_chat_stream(self.client, self.model, messages, temp, effective_tokens, fallback_used=False):
                yield chunk
        except _RETRIABLE_EXCEPTIONS as primary_err:
            if not self._fallback_client:
                raise
            logger.warning("[LLM] primary stream failed (%s: %s), switching to fallback model=%s",
                           type(primary_err).__name__, primary_err, self._fallback_model)
            async for chunk in self._do_chat_stream(
                self._fallback_client, self._fallback_model, messages, temp, effective_tokens, fallback_used=True,
            ):
                yield chunk

    async def _do_chat_stream(
        self,
        client: AsyncOpenAI,
        model: str,
        messages: list[dict],
        temperature: float,
        max_tokens: int,
        *,
        fallback_used: bool,
    ) -> AsyncIterator[str]:
        tag = "fallback" if fallback_used else "primary"
        logger.info("[LLM] stream start (%s) — model=%s", tag, model)
        stream = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_completion_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            delta = chunk.choices[0].delta
            if delta.content:
                yield delta.content
