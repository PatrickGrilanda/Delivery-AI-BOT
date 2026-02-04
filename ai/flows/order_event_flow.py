from __future__ import annotations

from dataclasses import dataclass

from ai.tools.eta_calculator import EtaCalculatorTool
from ai.tools.notification import NotificationTool
from ai.tools.order_repository import OrderRepositoryTool
from orders.models import OrderEvent


@dataclass
class OrderEventFlowResult:
    order_id: int
    risk_level: str
    action_type: str
    message: str


class OrderEventFlow:
    def __init__(self, order_id: int, event_type: str):
        self.order_id = order_id
        self.event_type = event_type
        self.order_repo = OrderRepositoryTool()
        self.eta_calculator = EtaCalculatorTool()
        self.notifier = NotificationTool()
        self._order = None
        self._event = None
        self._elapsed_minutes = 0
        self._risk_level = "normal"
        self._action_type = "log"
        self._message = ""

    def run(self) -> OrderEventFlowResult:
        self.fetch_order()
        self.compute_eta()
        self.classify_risk()
        self.decide_action()
        self.notify_and_log()
        self.finalize()
        return OrderEventFlowResult(
            order_id=self._order.id,
            risk_level=self._risk_level,
            action_type=self._action_type,
            message=self._message,
        )

    def fetch_order(self) -> None:
        self._order = self.order_repo.fetch_order(self.order_id)
        self._event = OrderEvent.objects.create(order=self._order, event_type=self.event_type, metadata={})

    def compute_eta(self) -> None:
        self._elapsed_minutes = int((self._event.created_at - self._order.created_at).total_seconds() / 60)
        eta_result = self.eta_calculator.calculate(self._elapsed_minutes)
        self._risk_level = eta_result.risk_level
        self._order.eta_minutes = eta_result.eta_minutes

    def classify_risk(self) -> None:
        self._order.risk_level = self._risk_level
        self._order.save(update_fields=["risk_level", "eta_minutes"])

    def decide_action(self) -> None:
        self._action_type = "log"
        self._message = f"Evento {self.event_type} processado. Risco: {self._risk_level}."
        if self._risk_level == "risk":
            self._action_type = "alert_ops"
            self._message = "Risco de atraso. Operacoes alertadas (simulado)."
        elif self._risk_level == "delayed":
            self._action_type = "notify_and_alert"
            self._message = "Pedido atrasado. Cliente notificado e ops alertadas (simulado)."

    def notify_and_log(self) -> None:
        self.notifier.notify(self._order, self._action_type, self._message)

    def finalize(self) -> None:
        return None
