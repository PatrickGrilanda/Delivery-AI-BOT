"""
Infraestrutura Django.
"""
from infrastructure.django.config import DjangoConfigProvider
from infrastructure.django.repositories import (
    DjangoProductRepository,
    DjangoCustomerRepository,
    DjangoOrderRepository,
)

__all__ = [
    "DjangoConfigProvider",
    "DjangoProductRepository",
    "DjangoCustomerRepository",
    "DjangoOrderRepository",
]
