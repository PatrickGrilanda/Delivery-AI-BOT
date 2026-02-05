"""
Implementações de repositórios usando Django ORM.
"""
from decimal import Decimal
from typing import Any

from domain.protocols import (
    ProductDTO,
    CustomerDTO,
    OrderDTO,
    OrderItemDTO,
    ProductRepositoryProtocol,
    CustomerRepositoryProtocol,
    OrderRepositoryProtocol,
)
from domain.exceptions import (
    ProductNotFoundError,
    CustomerNotFoundError,
    OrderNotFoundError,
)


class DjangoProductRepository:
    """Repositório de produtos usando Django."""

    def list_all(self) -> list[ProductDTO]:
        from core.models import Product

        products = Product.objects.all().order_by("name")
        return [self._to_dto(p) for p in products]

    def find_available(self) -> list[ProductDTO]:
        from core.models import Product

        products = Product.objects.filter(is_available=True).order_by("name")
        return [self._to_dto(p) for p in products]

    def find_by_id(self, product_id: int) -> ProductDTO | None:
        from core.models import Product

        try:
            product = Product.objects.get(pk=product_id)
            return self._to_dto(product)
        except Product.DoesNotExist:
            return None

    def find_by_name(self, name: str) -> ProductDTO | None:
        from core.models import Product

        product = Product.objects.filter(name__iexact=name).first()
        return self._to_dto(product) if product else None

    def find_by_name_partial(self, term: str) -> ProductDTO | None:
        from core.models import Product

        product = Product.objects.filter(
            name__icontains=term,
            is_available=True
        ).first()
        return self._to_dto(product) if product else None

    def search(self, query: str) -> list[ProductDTO]:
        from core.models import Product

        products = Product.objects.filter(name__icontains=query)
        return [self._to_dto(p) for p in products]

    def _to_dto(self, product) -> ProductDTO:
        return ProductDTO(
            id=product.id,
            name=product.name,
            price=product.price,
            description=product.short_description or "",
        )


class DjangoCustomerRepository:
    """Repositório de clientes usando Django."""

    def find_by_id(self, customer_id: int) -> CustomerDTO | None:
        from core.models import Customer

        try:
            customer = Customer.objects.get(pk=customer_id)
            return self._to_dto(customer)
        except Customer.DoesNotExist:
            return None

    def find_by_email(self, email: str) -> CustomerDTO | None:
        from core.models import Customer

        customer = Customer.objects.filter(email__iexact=email).first()
        return self._to_dto(customer) if customer else None

    def find_by_name(self, name: str) -> CustomerDTO | None:
        from core.models import Customer

        customer = Customer.objects.filter(name__icontains=name).first()
        return self._to_dto(customer) if customer else None

    def create(
        self,
        name: str,
        email: str,
        phone: str = "",
        address: str = "",
    ) -> CustomerDTO:
        from core.models import Customer

        customer = Customer.objects.create(
            name=name,
            email=email,
            phone=phone,
            default_address=address,
        )
        return self._to_dto(customer)

    def _to_dto(self, customer) -> CustomerDTO:
        return CustomerDTO(
            id=customer.id,
            name=customer.name,
            email=customer.email,
            phone=customer.phone,
            default_address=customer.default_address,
        )


class DjangoOrderRepository:
    """Repositório de pedidos usando Django."""

    def find_by_id(self, order_id: int) -> OrderDTO | None:
        from orders.models import Order

        try:
            order = Order.objects.select_related("customer").prefetch_related(
                "items__product"
            ).get(pk=order_id)
            return self._to_dto(order)
        except Order.DoesNotExist:
            return None

    def create(self, customer_id: int, items: list[dict], delivery_type: str = "delivery", address: str = "") -> OrderDTO:
        from django.db import transaction
        from core.models import Customer, Product
        from orders.models import Order, OrderItem

        with transaction.atomic():
            customer = Customer.objects.get(pk=customer_id)
            order = Order.objects.create(
                customer=customer,
                delivery_type=delivery_type,
                address=address,
            )

            total = Decimal("0")
            for item_data in items:
                product = Product.objects.get(pk=item_data["product_id"])
                quantity = item_data.get("quantity", 1)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    unit_price=product.price,
                )
                total += product.price * quantity

            order.total = total
            order.save(update_fields=["total"])

        return self.find_by_id(order.id)

    def update_status(self, order_id: int, status: str) -> None:
        from orders.models import Order

        Order.objects.filter(pk=order_id).update(status=status)

    def get_order_model(self, order_id: int) -> Any:
        """Retorna o modelo Django do pedido."""
        from orders.models import Order

        return Order.objects.select_related("customer").prefetch_related(
            "items__product"
        ).get(pk=order_id)

    def _to_dto(self, order) -> OrderDTO:
        items = [
            OrderItemDTO(
                product_id=item.product.id,
                product_name=item.product.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
            )
            for item in order.items.all()
        ]

        return OrderDTO(
            id=order.id,
            customer_id=order.customer.id,
            customer_name=order.customer.name,
            status=order.status,
            total=order.total,
            items=items,
            eta_minutes=order.eta_minutes,
            risk_level=order.risk_level,
        )
