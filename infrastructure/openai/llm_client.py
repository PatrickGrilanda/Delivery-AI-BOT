"""
Cliente OpenAI para o sistema.
Implementa LLMClientProtocol.
"""
import logging
from typing import Any
from dataclasses import dataclass, field

from domain.protocols import LLMClientProtocol, LLMResponse

logger = logging.getLogger(__name__)


def _build_openai_client(api_key: str, base_url: str | None = None) -> Any:
    """Constrói cliente OpenAI."""
    try:
        from openai import OpenAI
    except ImportError:
        raise RuntimeError("OpenAI não está instalado. Execute: pip install openai")

    if not api_key:
        raise ValueError("API key não configurada")

    if base_url:
        return OpenAI(api_key=api_key, base_url=base_url)
    return OpenAI(api_key=api_key)


class OpenAILLMClient(LLMClientProtocol):
    """
    Cliente LLM usando OpenAI.

    Suporta:
    - Chat simples
    - Chat com function calling (tools)
    - Configuração via AI Gateway ou OpenAI direto
    """

    def __init__(self, api_key: str, base_url: str | None = None):
        self._client = _build_openai_client(api_key, base_url)

    @classmethod
    def from_django_settings(cls) -> "OpenAILLMClient":
        """Cria instância a partir das configurações do Django."""
        from django.conf import settings

        if settings.LLM_PROVIDER == "vercel_ai_gateway":
            api_key = settings.AI_GATEWAY_API_KEY
            base_url = settings.LLM_BASE_URL
        else:
            api_key = settings.OPENAI_API_KEY
            base_url = None

        if not api_key:
            raise ValueError(
                "API key não configurada. Defina AI_GATEWAY_API_KEY ou OPENAI_API_KEY no .env"
            )

        return cls(api_key=api_key, base_url=base_url)

    def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7
    ) -> LLMResponse:
        """Chat simples sem tools."""
        # Filtrar mensagens para remover campos extras
        clean_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Pular mensagens de tool result no chat simples
            if role == "tool":
                continue

            clean_messages.append({"role": role, "content": content})

        try:
            logger.debug(f"Chamando chat com {len(clean_messages)} mensagens, model: {model}")

            response = self._client.chat.completions.create(
                model=model,
                messages=clean_messages,
                temperature=temperature,
            )

            content = response.choices[0].message.content or ""
            logger.debug(f"Resposta recebida: {len(content)} chars")

            return LLMResponse(content=content, model=model)

        except Exception as e:
            logger.exception(f"Erro no chat: {e}")
            raise

    def chat_with_tools(
        self,
        model: str,
        messages: list[dict[str, str]],
        tools: list[dict],
        temperature: float = 0.7
    ) -> LLMResponse:
        """Chat com suporte a function calling/tools."""
        try:
            logger.debug(
                f"Chamando chat_with_tools com {len(messages)} mensagens, "
                f"{len(tools)} tools, model: {model}"
            )

            response = self._client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=temperature,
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
                logger.debug(f"Recebidas {len(tool_calls)} tool calls")
            else:
                logger.debug(f"Resposta direta: {len(content)} chars")

            return LLMResponse(content=content, model=model, tool_calls=tool_calls)

        except Exception as e:
            logger.warning(f"Erro em chat_with_tools: {e}. Tentando fallback...")
            # Se o modelo não suportar tools, fazer chat normal
            return self.chat(model=model, messages=messages, temperature=temperature)
