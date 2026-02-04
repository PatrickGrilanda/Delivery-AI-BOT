"""
Servicos de IA para o Delivery AI.
"""
from __future__ import annotations

from django.utils import timezone

from orders.models import ActionLog, Order

SLA_MINUTES = 45
RISK_MINUTES = 35


def classify_risk(elapsed_minutes: int) -> str:
    if elapsed_minutes > SLA_MINUTES:
        return "delayed"
    if elapsed_minutes >= RISK_MINUTES:
        return "risk"
    return "normal"


def run_order_event_flow(order: Order, event_type: str) -> dict:
    now = timezone.now()
    elapsed = int((now - order.created_at).total_seconds() / 60)
    risk_level = classify_risk(elapsed)

    order.risk_level = risk_level
    order.eta_minutes = max(SLA_MINUTES - elapsed, 0)
    order.save(update_fields=["risk_level", "eta_minutes"])

    action_type = "log"
    message = f"Evento {event_type} processado. Risco: {risk_level}."
    if risk_level == "risk":
        action_type = "alert_ops"
        message = "Risco de atraso. Operacoes alertadas (simulado)."
    elif risk_level == "delayed":
        action_type = "notify_and_alert"
        message = "Pedido atrasado. Cliente notificado e ops alertadas (simulado)."

    ActionLog.objects.create(order=order, action_type=action_type, message=message)

    return {
        "order_id": order.id,
        "risk_level": risk_level,
        "action_type": action_type,
        "message": message,
        "elapsed_minutes": elapsed,
    }
