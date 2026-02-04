from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from django.conf import settings

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - optional dependency at runtime
    OpenAI = None

try:
    from crewai import LLM as CrewAILLM
except Exception:  # pragma: no cover - optional dependency at runtime
    CrewAILLM = None


@dataclass
class LLMResponse:
    content: str
    model: str
    tool_calls: list = field(default_factory=list)


def build_crewai_llm(model: str | None = None) -> Any:
    """Build a CrewAI LLM instance configured for the AI Gateway."""
    if CrewAILLM is None:
        raise RuntimeError("CrewAI nao esta instalado.")

    if settings.LLM_PROVIDER == "vercel_ai_gateway":
        api_key = settings.AI_GATEWAY_API_KEY
        base_url = settings.LLM_BASE_URL
    else:
        api_key = settings.OPENAI_API_KEY
        base_url = None

    if not api_key:
        raise ValueError("API key nao configurada. Defina AI_GATEWAY_API_KEY ou OPENAI_API_KEY no .env")

    model = model or settings.DEFAULT_FLOW_MODEL

    return CrewAILLM(
        model=model,
        api_key=api_key,
        base_url=base_url,
    )


def _build_client() -> Any:
    if OpenAI is None:
        return None

    if settings.LLM_PROVIDER == "vercel_ai_gateway":
        api_key = settings.AI_GATEWAY_API_KEY
        base_url = settings.LLM_BASE_URL
    else:
        api_key = settings.OPENAI_API_KEY
        base_url = None

    if not api_key:
        return None

    if base_url:
        return OpenAI(api_key=api_key, base_url=base_url)
    return OpenAI(api_key=api_key)


class LLMClient:
    def __init__(self) -> None:
        self._client = _build_client()

    def chat(self, model: str, messages: list[dict]) -> LLMResponse:
        """Chat simples sem tools."""
        if self._client is None:
            print("[LLM] Client not configured!")
            return LLMResponse(content="LLM not configured.", model=model)

        # Filtrar mensagens para remover campos extras (tool_calls, etc)
        clean_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Pular mensagens de tool result no chat simples
            if role == "tool":
                continue

            clean_messages.append({"role": role, "content": content})

        try:
            print(f"[LLM] Calling chat with {len(clean_messages)} messages, model: {model}")
            response = self._client.chat.completions.create(
                model=model,
                messages=clean_messages,
            )
            content = response.choices[0].message.content or ""
            print(f"[LLM] Got response: {len(content)} chars")
            return LLMResponse(content=content, model=model)
        except Exception as e:
            print(f"[LLM ERROR] chat() failed: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            raise

    def chat_with_tools(self, model: str, messages: list[dict], tools: list[dict]) -> LLMResponse:
        """Chat com suporte a function calling/tools."""
        if self._client is None:
            print("[LLM] Client not configured!")
            return LLMResponse(content="LLM not configured.", model=model)

        try:
            print(f"[LLM] Calling chat_with_tools with {len(messages)} messages, {len(tools)} tools, model: {model}")
            response = self._client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
            )

            message = response.choices[0].message
            content = message.content or ""

            # Extrair tool calls se houver
            tool_calls = []
            if hasattr(message, 'tool_calls') and message.tool_calls:
                for tc in message.tool_calls:
                    tool_calls.append({
                        "id": tc.id,
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    })
                print(f"[LLM] Got {len(tool_calls)} tool calls")
            else:
                print(f"[LLM] Got direct response: {len(content)} chars")

            return LLMResponse(content=content, model=model, tool_calls=tool_calls)

        except Exception as e:
            print(f"[LLM ERROR] chat_with_tools() failed: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            # Se o modelo não suportar tools, fazer chat normal
            print("[LLM] Trying fallback to chat() without tools...")
            return self.chat(model=model, messages=messages)
