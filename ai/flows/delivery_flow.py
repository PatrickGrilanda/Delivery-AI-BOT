"""
DeliveryFlow - Flow de delivery usando decoradores CrewAI.
Referencia: https://docs.crewai.com/concepts/flows
"""
from __future__ import annotations

import time
import logging
from typing import Any, Callable, Optional, Dict

from pydantic import BaseModel, Field
from crewai.flow.flow import Flow, start, listen, router
from ai.crews.delivery_crew import DeliveryCrewFactory

logger = logging.getLogger(__name__)


class DeliveryState(BaseModel):
    """Estado do flow de delivery."""
    order_id: int = 0
    customer_name: str = ""
    items: str = ""
    total: str = ""
    address: str = ""
    delivery_type: str = "entrega"
    current_step: int = 0
    status: str = "pending"
    step_results: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True


# Mapeamento de etapa para icone e nome do agente
STEP_META = {
    1: ("📋", "Recepcionista"),
    2: ("✅", "Recepcionista"),
    3: ("👨‍🍳", "Cozinha"),
    4: ("🍽️", "Cozinha"),
    5: ("🚴", "Entregador"),
    6: ("📦", "Entregador"),
}


class DeliveryFlow(Flow[DeliveryState]):
    """Flow de 6 etapas para delivery."""

    def __init__(
        self,
        llm: Any = None,
        delay: float = 2.0,
        on_notification: Optional[Callable] = None,
        on_step_complete: Optional[Callable] = None,
    ):
        super().__init__()
        self._crew_factory = DeliveryCrewFactory(llm=llm)
        self._delay = delay
        self._on_notification = on_notification
        self._on_step_complete = on_step_complete

    def _ctx(self) -> dict:
        return {
            "order_id": self.state.order_id,
            "customer_name": self.state.customer_name,
            "items": self.state.items,
            "total": self.state.total,
            "address": self.state.address,
            "delivery_type": self.state.delivery_type,
        }

    def _notify(self, event: str, data: dict) -> None:
        if self._on_notification:
            try:
                self._on_notification(self.state.order_id, event, data)
            except Exception as e:
                logger.warning(f"Notify error: {e}")

    def _run_step(self, step: int, status: str) -> dict:
        result = self._crew_factory.run_step(self._ctx(), step)
        self.state.current_step = step
        self.state.status = status
        self.state.step_results[f"step_{step}"] = result

        icon, agent_name = STEP_META.get(step, ("📱", "Sistema"))

        # Notificacao interna para o restaurante
        restaurant_msg = result.get("restaurant_message", "")
        if restaurant_msg:
            self._notify("notification_restaurant", {
                "step": step,
                "agent": agent_name,
                "icon": icon,
                "message": restaurant_msg[:300],
            })
            time.sleep(0.5)

        # Notificacao para o cliente (aparece como toast global)
        customer_msg = result.get("customer_message", result.get("result", ""))
        if customer_msg:
            self._notify("notification_user", {
                "step": step,
                "icon": icon,
                "detail": customer_msg[:300],
                "status": status,
            })

        if self._on_step_complete:
            self._on_step_complete(self.state.order_id, step, status)
        if self._delay > 0:
            time.sleep(self._delay)
        return result

    @start()
    def initialize(self) -> DeliveryState:
        self._notify("workflow_started", {"order_id": self.state.order_id})
        return self.state

    @listen(initialize)
    def step_1_reception(self) -> DeliveryState:
        self._run_step(1, "received")
        self._notify("step_completed", {"step": 1, "status": "received"})
        return self.state

    @listen(step_1_reception)
    def step_2_confirmation(self) -> DeliveryState:
        self._run_step(2, "confirmed")
        self._notify("step_completed", {"step": 2, "status": "confirmed"})
        return self.state

    @listen(step_2_confirmation)
    def step_3_preparation(self) -> DeliveryState:
        self._run_step(3, "preparing")
        self._notify("step_completed", {"step": 3, "status": "preparing"})
        return self.state

    @listen(step_3_preparation)
    def step_4_ready(self) -> DeliveryState:
        self._run_step(4, "ready")
        self._notify("step_completed", {"step": 4, "status": "ready"})
        return self.state

    @listen(step_4_ready)
    def step_5_delivering(self) -> DeliveryState:
        self._run_step(5, "delivering")
        self._notify("step_completed", {"step": 5, "status": "delivering"})
        return self.state

    @listen(step_5_delivering)
    def step_6_delivered(self) -> DeliveryState:
        self._run_step(6, "delivered")
        self._notify("step_completed", {"step": 6, "status": "delivered"})
        return self.state

    @listen(step_6_delivered)
    def finalize(self) -> DeliveryState:
        self._notify("workflow_completed", {"order_id": self.state.order_id, "can_rate": True})
        return self.state

    @router(finalize)
    def check_feedback(self) -> str:
        return "end"


def run_delivery_flow(
    order_id: int, customer_name: str, items: str, total: str,
    address: str = "", delivery_type: str = "entrega", llm: Any = None,
    on_notification: Optional[Callable] = None,
    on_step_complete: Optional[Callable] = None,
    delay: float = 2.0,
) -> dict:
    """Executa o flow de delivery."""
    flow = DeliveryFlow(
        llm=llm,
        delay=delay,
        on_notification=on_notification,
        on_step_complete=on_step_complete,
    )

    # Inicializa os atributos do estado
    flow.state.order_id = order_id
    flow.state.customer_name = customer_name
    flow.state.items = items
    flow.state.total = total
    flow.state.address = address
    flow.state.delivery_type = delivery_type
    flow.state.current_step = 0
    flow.state.status = "pending"
    flow.state.step_results = {}
    flow.state.error = None

    # Executa o flow
    flow.kickoff()
    final = flow.state

    return {
        "status": "success" if not final.error else "error",
        "order_id": final.order_id,
        "final_status": final.status,
        "step_results": dict(final.step_results) if final.step_results else {},
        "error": final.error,
    }
