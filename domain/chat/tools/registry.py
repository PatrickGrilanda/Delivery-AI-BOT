"""
Registry de Tools do Chat.
Permite registrar e gerenciar tools de forma extensível.
"""
import logging
from typing import Any
from domain.chat.tools.base import ChatTool, ToolResult

logger = logging.getLogger(__name__)


class ToolRegistry:
    """
    Registry central de tools do chat.

    Responsável por:
    - Registrar tools disponíveis
    - Executar tools por nome
    - Gerar schemas para o LLM

    Segue o Open/Closed Principle:
    - Aberto para extensão (adicionar novas tools)
    - Fechado para modificação (não precisa alterar código existente)
    """

    def __init__(self):
        self._tools: dict[str, ChatTool] = {}

    def register(self, tool: ChatTool) -> None:
        """Registra uma tool no registry."""
        if tool.name in self._tools:
            logger.warning(f"Tool '{tool.name}' já registrada. Substituindo.")
        self._tools[tool.name] = tool
        logger.debug(f"Tool '{tool.name}' registrada com sucesso")

    def register_many(self, tools: list[ChatTool]) -> None:
        """Registra múltiplas tools de uma vez."""
        for tool in tools:
            self.register(tool)

    def get(self, name: str) -> ChatTool | None:
        """Obtém uma tool pelo nome."""
        return self._tools.get(name)

    def execute(self, name: str, arguments: dict[str, Any] | None = None) -> ToolResult:
        """
        Executa uma tool pelo nome.

        Args:
            name: Nome da tool
            arguments: Argumentos para a tool

        Returns:
            ToolResult com o resultado da execução
        """
        tool = self._tools.get(name)
        if not tool:
            logger.error(f"Tool '{name}' não encontrada")
            return ToolResult(
                success=False,
                output=f"Tool '{name}' não encontrada",
            )

        try:
            logger.debug(f"Executando tool '{name}' com args: {arguments}")
            result = tool.execute(**(arguments or {}))
            logger.debug(f"Tool '{name}' executada com sucesso")
            return result
        except Exception as e:
            logger.exception(f"Erro ao executar tool '{name}': {e}")
            return ToolResult(
                success=False,
                output=f"Erro ao executar {name}: {str(e)}",
            )

    def get_all_schemas(self) -> list[dict]:
        """Retorna schemas de todas as tools no formato OpenAI."""
        return [tool.to_openai_schema() for tool in self._tools.values()]

    def list_tools(self) -> list[str]:
        """Lista nomes de todas as tools registradas."""
        return list(self._tools.keys())

    def __len__(self) -> int:
        return len(self._tools)

    def __contains__(self, name: str) -> bool:
        return name in self._tools
