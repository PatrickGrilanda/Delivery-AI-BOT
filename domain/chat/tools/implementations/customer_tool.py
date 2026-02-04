"""
Tool para buscar/criar clientes.
"""
from domain.chat.tools.base import ChatTool, ToolResult
from domain.protocols import CustomerRepositoryProtocol


class FindCustomerTool(ChatTool):
    """Tool para buscar ou criar cliente."""

    name = "buscar_cliente"
    description = "Busca um cliente pelo nome ou cria um novo se não existir"
    parameters = {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "Nome do cliente"
            },
            "phone": {
                "type": "string",
                "description": "Telefone do cliente (opcional)"
            }
        },
        "required": ["name"]
    }

    def __init__(self, customer_repository: CustomerRepositoryProtocol):
        self._customer_repo = customer_repository

    def execute(self, name: str = "", phone: str | None = None, **kwargs) -> ToolResult:
        """Busca ou cria cliente pelo nome."""
        if not name:
            return ToolResult(
                success=False,
                output="Erro: Nome do cliente não informado."
            )

        customer = self._customer_repo.find_by_name(name)

        if customer:
            return ToolResult(
                success=True,
                output=f"Cliente encontrado: {customer.name} (ID: {customer.id})",
                metadata={"customer_id": customer.id, "created": False}
            )

        # Criar novo cliente
        new_customer = self._customer_repo.create(
            name=name,
            email=f"{name.lower().replace(' ', '.')}@cliente.com",
            phone=phone
        )

        return ToolResult(
            success=True,
            output=f"Novo cliente cadastrado: {new_customer.name} (ID: {new_customer.id})",
            metadata={"customer_id": new_customer.id, "created": True}
        )
