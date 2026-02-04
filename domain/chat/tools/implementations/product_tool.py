"""
Tool para listar produtos do cardápio.
"""
from domain.chat.tools.base import ChatTool, ToolResult
from domain.protocols import ProductRepositoryProtocol


class ListProductsTool(ChatTool):
    """Tool para listar produtos disponíveis no cardápio."""

    name = "listar_produtos"
    description = "Lista todos os produtos disponíveis no cardápio com preços"
    parameters = {
        "type": "object",
        "properties": {},
        "required": []
    }

    def __init__(self, product_repository: ProductRepositoryProtocol):
        self._product_repo = product_repository

    def execute(self, **kwargs) -> ToolResult:
        """Lista todos os produtos disponíveis."""
        products = self._product_repo.find_available()

        if not products:
            return ToolResult(
                success=True,
                output="Nenhum produto disponível no momento."
            )

        result = "PRODUTOS DISPONÍVEIS:\n\n"
        for p in products:
            result += f"• {p.name} - R$ {p.price:.2f}\n"
            if p.description:
                result += f"  {p.description}\n"

        return ToolResult(
            success=True,
            output=result,
            metadata={"product_count": len(products)}
        )
