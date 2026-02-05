"""
Tools para operações com pedidos.
"""
import logging
from domain.chat.tools.base import ChatTool, ToolResult
from domain.protocols import (
    OrderRepositoryProtocol,
    CustomerRepositoryProtocol,
    ProductRepositoryProtocol,
)

logger = logging.getLogger(__name__)


class CreateOrderTool(ChatTool):
    """Tool para criar novos pedidos."""

    name = "criar_pedido"
    description = "Cria um novo pedido para o cliente. Use quando o cliente confirmar que quer fazer o pedido."
    parameters = {
        "type": "object",
        "properties": {
            "customer_name": {
                "type": "string",
                "description": "Nome do cliente"
            },
            "items": {
                "type": "array",
                "description": "Lista de itens do pedido",
                "items": {
                    "type": "object",
                    "properties": {
                        "product_name": {
                            "type": "string",
                            "description": "Nome do produto (ex: Burger Artesanal, Pizza Margherita)"
                        },
                        "quantity": {
                            "type": "integer",
                            "description": "Quantidade do produto"
                        }
                    },
                    "required": ["product_name", "quantity"]
                }
            },
            "delivery_type": {
                "type": "string",
                "enum": ["delivery", "retirada"],
                "description": "Tipo de entrega"
            },
            "address": {
                "type": "string",
                "description": "Endereço de entrega (apenas se delivery_type for 'delivery')"
            }
        },
        "required": ["customer_name", "items", "delivery_type"]
    }

    def __init__(
        self,
        order_repository: OrderRepositoryProtocol,
        customer_repository: CustomerRepositoryProtocol,
        product_repository: ProductRepositoryProtocol,
    ):
        self._order_repo = order_repository
        self._customer_repo = customer_repository
        self._product_repo = product_repository

    def execute(
        self,
        customer_name: str | None = None,
        items: list | None = None,
        delivery_type: str | None = None,
        address: str | None = None,
        **kwargs
    ) -> ToolResult:
        """Cria um novo pedido."""
        # Validar parâmetros
        if not customer_name:
            return ToolResult(
                success=False,
                output="Erro: Nome do cliente não informado. Por favor, informe seu nome."
            )

        if not items:
            return ToolResult(
                success=False,
                output="Erro: Nenhum item no pedido. Por favor, informe o que deseja pedir."
            )

        delivery_type = delivery_type or "retirada"

        # Buscar ou criar cliente
        customer = self._customer_repo.find_by_name(customer_name)
        if not customer:
            customer = self._customer_repo.create(
                name=customer_name,
                email=f"{customer_name.lower().replace(' ', '.')}@cliente.com"
            )

        # Processar itens
        order_items = []
        for item in items:
            product_name, quantity = self._parse_item(item)
            if not product_name:
                continue

            product = self._find_product(product_name)
            if product:
                order_items.append({
                    "product_id": product.id,
                    "quantity": quantity,
                    "unit_price": product.price,
                    "product_name": product.name,
                })

        if not order_items:
            return ToolResult(
                success=False,
                output="Erro: Não foi possível encontrar os produtos solicitados no cardápio."
            )

        # Criar pedido
        order = self._order_repo.create(
            customer_id=customer.id,
            items=[{"product_id": i["product_id"], "quantity": i["quantity"]} for i in order_items],
            delivery_type=delivery_type,
            address=address or "",
        )

        # Formatar resposta
        items_str = "\n".join([
            f"{i['quantity']}x {i['product_name']} - R$ {i['unit_price'] * i['quantity']:.2f}"
            for i in order_items
        ])

        delivery_info = f"Endereço: {address}" if delivery_type == "delivery" and address else "Retirada no local"

        return ToolResult(
            success=True,
            output=f"""PEDIDO CRIADO COM SUCESSO!

Número do Pedido: #{order.id}
Cliente: {customer.name}
Tipo: {delivery_type.upper()}
{delivery_info}

Itens:
{items_str}

TOTAL: R$ {order.total:.2f}

O pedido será processado em breve! Você pode acompanhar em /acompanhamento?order_id={order.id}&auto=1""",
            metadata={"order_id": order.id}
        )

    def _parse_item(self, item) -> tuple[str, int]:
        """Extrai nome e quantidade de um item."""
        if isinstance(item, str):
            return item, 1

        product_name = (
            item.get("product_name", "") or
            item.get("name", "") or
            item.get("produto", "")
        )
        quantity = (
            item.get("quantity", 1) or
            item.get("quantidade", 1) or
            1
        )
        return product_name, quantity

    def _find_product(self, product_name: str):
        """Busca produto por nome (flexível)."""
        search_terms = product_name.lower().split()

        for term in search_terms:
            if len(term) >= 3:
                product = self._product_repo.find_by_name_partial(term)
                if product:
                    return product

        # Fallback: primeiro produto disponível
        products = self._product_repo.find_available()
        return products[0] if products else None


class QueryOrderTool(ChatTool):
    """Tool para consultar status de pedidos."""

    name = "consultar_pedido"
    description = "Consulta o status e detalhes de um pedido específico"
    parameters = {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "integer",
                "description": "Número do pedido"
            }
        },
        "required": ["order_id"]
    }

    STATUS_MAP = {
        'created': '📝 Criado',
        'received': '📋 Recebido',
        'confirmed': '✅ Confirmado',
        'preparing': '👨‍🍳 Em Preparo',
        'ready': '🍽️ Pronto para Entrega',
        'delivering': '🚴 A Caminho',
        'delivered': '📦 Entregue',
    }

    def __init__(self, order_repository: OrderRepositoryProtocol):
        self._order_repo = order_repository

    def execute(self, order_id: int = 0, **kwargs) -> ToolResult:
        """Consulta detalhes de um pedido."""
        if not order_id:
            return ToolResult(
                success=False,
                output="Erro: Número do pedido não informado."
            )

        order = self._order_repo.find_by_id(order_id)
        if not order:
            return ToolResult(
                success=False,
                output=f"Pedido #{order_id} não encontrado."
            )

        items_str = "\n".join([
            f"  • {item.quantity}x {item.product_name} - R$ {item.unit_price:.2f}"
            for item in order.items
        ])

        status_display = self.STATUS_MAP.get(order.status, order.status)

        return ToolResult(
            success=True,
            output=f"""PEDIDO #{order.id}

Cliente: {order.customer_name}
Status: {status_display}

Itens:
{items_str}

Total: R$ {order.total:.2f}""",
            metadata={"order_id": order.id, "status": order.status}
        )
