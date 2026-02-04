"""
Serviço de notificações via Server-Sent Events (SSE).
"""
import logging
from domain.protocols import NotificationServiceProtocol
from domain.exceptions import NotificationError

logger = logging.getLogger(__name__)


class SSENotificationService:
    """Implementação de notificações usando SSE."""

    def _emit(self, order_id: int, event_type: str, data: dict) -> None:
        """Emite evento SSE."""
        try:
            from ai.views_sse import emit_event
            emit_event(order_id, event_type, data)
        except Exception as e:
            logger.error(
                f"Falha ao emitir notificação SSE: {e}",
                exc_info=True,
                extra={"order_id": order_id, "event_type": event_type},
            )
            # Não propaga erro - notificação não é crítica
            # raise NotificationError(f"Falha ao emitir notificação: {e}") from e

    def notify_workflow_started(self, order_id: int) -> None:
        self._emit(order_id, "workflow_started", {"step": 0})
        logger.info(f"Workflow iniciado para pedido #{order_id}")

    def notify_restaurant(
        self,
        order_id: int,
        step: int,
        agent: str,
        icon: str,
        message: str,
    ) -> None:
        self._emit(order_id, "notification_restaurant", {
            "step": step,
            "agent": agent,
            "icon": icon,
            "message": message[:300],
        })
        logger.debug(f"Notificação restaurante #{order_id} step {step}: {agent}")

    def notify_customer(
        self,
        order_id: int,
        step: int,
        icon: str,
        message: str,
        status: str,
    ) -> None:
        self._emit(order_id, "notification_user", {
            "step": step,
            "icon": icon,
            "detail": message[:300],
            "status": status,
        })
        logger.debug(f"Notificação cliente #{order_id} step {step}: {status}")

    def notify_step_completed(
        self,
        order_id: int,
        step: int,
        status: str,
    ) -> None:
        self._emit(order_id, "step_completed", {
            "step": step,
            "status": status,
        })
        logger.debug(f"Step completado #{order_id}: {step} -> {status}")

    def notify_workflow_completed(self, order_id: int) -> None:
        self._emit(order_id, "workflow_completed", {
            "status": "delivered",
            "can_rate": True,
        })
        logger.info(f"Workflow completado para pedido #{order_id}")

    def notify_workflow_error(self, order_id: int, message: str) -> None:
        self._emit(order_id, "workflow_error", {
            "message": message[:300],
        })
        logger.error(f"Erro no workflow #{order_id}: {message}")
