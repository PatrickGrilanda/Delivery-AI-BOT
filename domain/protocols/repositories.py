"""
Protocols para repositórios de dados.
Define interfaces para acesso a dados, permitindo trocar implementações (Django, mock, etc).
"""
from typing import Protocol, Any
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class ProductDTO:
    """Data Transfer Object para Produto."""
    id: int
    name: str
    price: Decimal
    description: str = ""


@dataclass
class CustomerDTO:
    """Data Transfer Object para Cliente."""
    id: int
    name: str
    email: str
    phone: str
    default_address: str


@dataclass
class OrderItemDTO:
    """Data Transfer Object para Item do Pedido."""
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal


@dataclass
class OrderDTO:
    """Data Transfer Object para Pedido."""
    id: int
    customer_id: int
    customer_name: str
    status: str
    total: Decimal
    items: list[OrderItemDTO]
    eta_minutes: int | None = None
    risk_level: str | None = None


class ProductRepositoryProtocol(Protocol):
    """Interface para repositório de produtos."""

    def list_all(self) -> list[ProductDTO]:
        """Lista todos os produtos."""
        ...

    def find_available(self) -> list[ProductDTO]:
        """Lista apenas produtos disponíveis."""
        ...

    def find_by_id(self, product_id: int) -> ProductDTO | None:
        """Busca produto por ID."""
        ...

    def find_by_name(self, name: str) -> ProductDTO | None:
        """Busca produto por nome (case insensitive, exato)."""
        ...

    def find_by_name_partial(self, term: str) -> ProductDTO | None:
        """Busca produto que contenha o termo no nome."""
        ...

    def search(self, query: str) -> list[ProductDTO]:
        """Busca produtos que contenham o termo."""
        ...


class CustomerRepositoryProtocol(Protocol):
    """Interface para repositório de clientes."""

    def find_by_id(self, customer_id: int) -> CustomerDTO | None:
        """Busca cliente por ID."""
        ...

    def find_by_email(self, email: str) -> CustomerDTO | None:
        """Busca cliente por email."""
        ...

    def find_by_name(self, name: str) -> CustomerDTO | None:
        """Busca cliente por nome."""
        ...

    def create(
        self,
        name: str,
        email: str,
        phone: str = "",
        address: str = "",
    ) -> CustomerDTO:
        """Cria novo cliente."""
        ...


class OrderRepositoryProtocol(Protocol):
    """Interface para repositório de pedidos."""

    def find_by_id(self, order_id: int) -> OrderDTO | None:
        """Busca pedido por ID."""
        ...

    def create(
        self,
        customer_id: int,
        items: list[dict],
        delivery_type: str = "delivery",
        address: str = "",
    ) -> OrderDTO:
        """Cria novo pedido."""
        ...

    def update_status(self, order_id: int, status: str) -> None:
        """Atualiza status do pedido."""
        ...

    def get_order_model(self, order_id: int) -> Any:
        """Retorna o modelo do pedido (para uso interno)."""
        ...
