"""
Protocols para serviços de notificação.
Define interfaces para envio de notificações (SSE, WebSocket, etc).
"""
from typing import Protocol
from dataclasses import dataclass
from enum import Enum


class NotificationType(Enum):
    """Tipos de notificação."""
    WORKFLOW_STARTED = "workflow_started"
    NOTIFICATION_RESTAURANT = "notification_restaurant"
    NOTIFICATION_USER = "notification_user"
    STEP_COMPLETED = "step_completed"
    WORKFLOW_COMPLETED = "workflow_completed"
    WORKFLOW_ERROR = "workflow_error"


@dataclass
class RestaurantNotification:
    """Notificação para o restaurante."""
    order_id: int
    step: int
    agent: str
    icon: str
    message: str


@dataclass
class CustomerNotification:
    """Notificação para o cliente."""
    order_id: int
    step: int
    icon: str
    message: str
    status: str


class NotificationServiceProtocol(Protocol):
    """Interface para serviço de notificações."""

    def notify_workflow_started(self, order_id: int) -> None:
        """Notifica início do workflow."""
        ...

    def notify_restaurant(
        self,
        order_id: int,
        step: int,
        agent: str,
        icon: str,
        message: str,
    ) -> None:
        """Envia notificação para o restaurante."""
        ...

    def notify_customer(
        self,
        order_id: int,
        step: int,
        icon: str,
        message: str,
        status: str,
    ) -> None:
        """Envia notificação para o cliente."""
        ...

    def notify_step_completed(
        self,
        order_id: int,
        step: int,
        status: str,
    ) -> None:
        """Notifica conclusão de uma etapa."""
        ...

    def notify_workflow_completed(self, order_id: int) -> None:
        """Notifica conclusão do workflow."""
        ...

    def notify_workflow_error(self, order_id: int, message: str) -> None:
        """Notifica erro no workflow."""
        ...
