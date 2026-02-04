"""
Server-Sent Events (SSE) para notificações em tempo real do workflow.
"""
import json
import queue
import threading
import time
from django.http import StreamingHttpResponse
from django.shortcuts import get_object_or_404

from orders.models import Order

# Filas de eventos por pedido (em memória - para demo)
order_queues: dict[int, queue.Queue] = {}
order_locks = threading.Lock()


def get_order_queue(order_id: int) -> queue.Queue:
    """Obtém ou cria uma fila de eventos para um pedido."""
    with order_locks:
        if order_id not in order_queues:
            order_queues[order_id] = queue.Queue()
        return order_queues[order_id]


def emit_event(order_id: int, event_type: str, data: dict):
    """Emite um evento para os listeners de um pedido."""
    q = get_order_queue(order_id)
    event = {
        "type": event_type,
        "data": data,
        "timestamp": time.time(),
    }
    q.put(event)


def event_stream(request, order_id: int):
    """Stream SSE de eventos para um pedido."""
    order = get_object_or_404(Order, pk=order_id)
    q = get_order_queue(order_id)

    def generate():
        # Enviar evento inicial
        yield f"data: {json.dumps({'type': 'connected', 'data': {'order_id': order_id}})}\n\n"

        while True:
            try:
                # Esperar por evento com timeout
                event = q.get(timeout=30)
                yield f"data: {json.dumps(event)}\n\n"

                # Se for evento de conclusão, encerrar
                if event.get("type") in ["workflow_completed", "workflow_error"]:
                    break
            except queue.Empty:
                # Enviar heartbeat para manter conexão viva
                yield f"data: {json.dumps({'type': 'heartbeat'})}\n\n"

    response = StreamingHttpResponse(
        generate(),
        content_type="text/event-stream",
    )
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response
