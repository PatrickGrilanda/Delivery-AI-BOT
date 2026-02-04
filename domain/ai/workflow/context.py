"""
Contexto do Workflow.
Mantém o estado durante a execução do workflow.
"""
from dataclasses import dataclass, field
from typing import Any
from decimal import Decimal


@dataclass
class WorkflowContext:
    """Contexto compartilhado durante execução do workflow."""

    # Dados do pedido
    order_id: int
    customer_name: str
    items_str: str
    total: str

    # Modelo do pedido (para atualizações)
    order_model: Any = None

    # Resultados das etapas
    step_results: dict[str, str] = field(default_factory=dict)

    # Controle de estado
    current_step: int = 0
    has_error: bool = False
    error_message: str | None = None

    @classmethod
    def from_order(cls, order) -> "WorkflowContext":
        """Cria contexto a partir de um modelo Order."""
        items_list = [
            f"{item.quantity}x {item.product.name}"
            for item in order.items.select_related("product").all()
        ]
        items_str = ", ".join(items_list) if items_list else "itens do pedido"

        return cls(
            order_id=order.id,
            customer_name=order.customer.name,
            items_str=items_str,
            total=f"R$ {order.total}",
            order_model=order,
        )


@dataclass
class StepResult:
    """Resultado de uma etapa do workflow."""
    restaurant_message: str
    customer_message: str
    success: bool = True
    error: str | None = None
