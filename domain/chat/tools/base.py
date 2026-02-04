"""
Base para Tools do Chat.
Define a interface que todas as tools devem seguir.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class ToolResult:
    """Resultado da execução de uma tool."""
    success: bool
    output: str
    metadata: dict[str, Any] | None = None


class ChatTool(ABC):
    """
    Classe base abstrata para tools do chat.

    Cada tool deve implementar:
    - name: identificador único
    - description: descrição para o LLM
    - parameters: schema dos parâmetros
    - execute: lógica de execução
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Nome único da tool."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Descrição da tool para o LLM."""
        ...

    @property
    @abstractmethod
    def parameters(self) -> dict:
        """Schema JSON dos parâmetros."""
        ...

    @abstractmethod
    def execute(self, **kwargs) -> ToolResult:
        """Executa a tool com os parâmetros fornecidos."""
        ...

    def to_openai_schema(self) -> dict:
        """Converte para formato OpenAI function calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            }
        }
