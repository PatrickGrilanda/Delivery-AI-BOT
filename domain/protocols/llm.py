"""
Protocols para clientes LLM.
Define interfaces que permitem trocar implementações sem modificar código.
"""
from typing import Protocol, Any
from dataclasses import dataclass


@dataclass
class LLMResponse:
    """Resposta padronizada de um LLM."""
    content: str
    tool_calls: list[dict] | None = None
    model: str | None = None
    usage: dict | None = None


class LLMClientProtocol(Protocol):
    """Interface para cliente LLM com suporte a chat e tools."""

    def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float = 0.7,
    ) -> LLMResponse:
        """Envia mensagens para o LLM e retorna resposta."""
        ...

    def chat_with_tools(
        self,
        model: str,
        messages: list[dict[str, str]],
        tools: list[dict],
        temperature: float = 0.7,
    ) -> LLMResponse:
        """Envia mensagens com tools disponíveis."""
        ...


class ToolEnabledLLMProtocol(Protocol):
    """Interface para cliente LLM com suporte a tools."""

    def chat_with_tools(
        self,
        model: str,
        messages: list[dict[str, str]],
        tools: list[dict],
        temperature: float = 0.7,
    ) -> LLMResponse:
        """Envia mensagens com tools disponíveis."""
        ...


class CrewAILLMFactoryProtocol(Protocol):
    """Interface para factory de LLM do CrewAI."""

    def create(self, model: str) -> Any:
        """Cria instância de LLM para uso com CrewAI."""
        ...
