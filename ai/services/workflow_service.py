"""
Servico de Workflow de Delivery - Versao Refatorada com CrewAI Flows.

Este servico orquestra o workflow de delivery usando:
- DeliveryFlow com decoradores @start, @listen
- DeliveryCrew com configuracao YAML
- Memory e Planning habilitados

Mantém compatibilidade com a API existente.
"""
from __future__ import annotations

import time
import logging
from django.utils import timezone

from orders.models import ActionLog, Order, OrderEvent

logger = logging.getLogger(__name__)


def emit_notification(order_id: int, event_type: str, data: dict):
    """Emite notificacao via SSE."""
    try:
        from ai.views_sse import emit_event
        emit_event(order_id, event_type, data)
    except Exception as e:
        logger.warning(f"Erro ao emitir notificacao: {e}")


def run_delivery_workflow(order: Order) -> dict:
    """
    Executa o workflow completo de delivery.
    
    Usa o novo DeliveryFlow com decoradores CrewAI quando disponivel,
    ou fallback para implementacao legada.
    """
    from ai.llm_client import build_crewai_llm
    from backoffice.services import get_or_create_ai_config

    config = get_or_create_ai_config()
    customer_name = order.customer.name
    order_num = order.id

    items_list = [
        f"{item.quantity}x {item.product.name}"
        for item in order.items.select_related("product").all()
    ]
    items_str = ", ".join(items_list) if items_list else "itens do pedido"
    total = f"R$ {order.total}"
    is_pickup = getattr(order, 'delivery_type', 'delivery') == 'retirada'
    address = getattr(order, 'address', '') if not is_pickup else ""

    OrderEvent.objects.create(
        order=order,
        event_type="workflow_started",
        metadata={"model": config.flow_model},
    )
    emit_notification(order.id, "workflow_started", {"step": 0})

    try:
        llm = build_crewai_llm(model=config.flow_model)

        # Tentar usar o novo DeliveryFlow
        try:
            return _run_with_flow(order, customer_name, items_str, total, llm, config)
        except ImportError:
            logger.info("DeliveryFlow nao disponivel, usando legado")
            return _run_legacy_workflow(order, customer_name, items_str, total, llm, config)

    except Exception as e:
        return _handle_error(order, order_num, customer_name, llm, e, config)


def _run_with_flow(order, customer_name, items_str, total, llm, config) -> dict:
    """Executa usando o novo DeliveryFlow."""
    from ai.flows.delivery_flow import run_delivery_flow

    def on_notification(order_id, event_type, data):
        emit_notification(order_id, event_type, data)

    def on_step_complete(order_id, step, status):
        order.status = status
        order.save(update_fields=["status"])

    result = run_delivery_flow(
        order_id=order.id,
        customer_name=customer_name,
        items=items_str,
        total=total,
        address=address,
        delivery_type="retirada" if is_pickup else "entrega",
        llm=llm,
        on_notification=on_notification,
        on_step_complete=on_step_complete,
        delay=1.5,
    )

    final_msg = result.get("step_results", {}).get("step_6", {}).get("result", "")

    OrderEvent.objects.create(
        order=order,
        event_type="workflow_completed",
        metadata={"final_message": str(final_msg)[:500]},
    )

    ActionLog.objects.create(
        order=order,
        action_type="delivery_completed",
        message=str(final_msg),
    )

    return {
        "status": "success",
        "order_id": order.id,
        "workflow_output": str(final_msg),
        "model_used": config.flow_model,
    }


def _run_legacy_workflow(order, customer_name, items_str, total, llm, config) -> dict:
    """Executa workflow legado quando Flow nao disponivel."""
    from crewai import Agent, Crew, Task

    order_num = order.id
    steps = [
        (1, "received", "Recepcionista", "📋"),
        (2, "confirmed", "Recepcionista", "✅"),
        (3, "preparing", "Cozinha", "👨‍🍳"),
        (4, "ready", "Cozinha", "🍽️"),
        (5, "delivering", "Entregador", "🚴"),
        (6, "delivered", "Entregador", "📦"),
    ]

    agent_configs = {
        "Recepcionista": (
            "Recepcionista",
            "Enviar notificacoes naturais e amigaveis para o cliente",
            "Voce e o recepcionista de um app de delivery. Escreve notificacoes curtas e naturais como iFood ou Rappi.",
        ),
        "Cozinha": (
            "Chef",
            "Enviar notificacoes naturais e amigaveis para o cliente",
            "Voce e o chef de um app de delivery. Escreve notificacoes curtas e naturais sobre o preparo dos pedidos.",
        ),
        "Entregador": (
            "Entregador",
            "Enviar notificacoes naturais e amigaveis para o cliente",
            "Voce e o entregador de um app de delivery. Escreve notificacoes curtas e naturais sobre a entrega.",
        ),
    }

    if is_pickup:
        delivery_info = "RETIRADA NO LOCAL (NAO mencione entrega ou endereco)"
    elif address:
        delivery_info = f"ENTREGA no endereco: {address}"
    else:
        delivery_info = "ENTREGA"

    anti_hallucination = "NUNCA invente enderecos, horarios ou dados nao fornecidos. NUNCA comece com rotulos ou prefixos."

    status_prompts = {
        "received": f"Fale diretamente com {customer_name}. Recebemos o pedido #{order_num} ({items_str}, {total}). Modalidade: {delivery_info}. Maximo 2 frases, 1 emoji. {anti_hallucination}",
        "confirmed": f"Fale diretamente com {customer_name}. Pedido #{order_num} confirmado, indo pra cozinha. Modalidade: {delivery_info}. Maximo 2 frases, 1 emoji. {anti_hallucination}",
        "preparing": f"Fale diretamente com {customer_name}. Pedido #{order_num} em preparo. Maximo 2 frases, 1 emoji de comida. {anti_hallucination}",
        "ready": f"Fale diretamente com {customer_name}. Pedido #{order_num} ficou pronto! Modalidade: {delivery_info}. Se retirada, avise que esta pronto para buscar. Maximo 2 frases, 1 emoji. {anti_hallucination}",
        "delivering": f"Fale diretamente com {customer_name}. Pedido #{order_num}. Modalidade: {delivery_info}. Se entrega, avise que saiu. Se retirada, avise que esta esperando no balcao. Maximo 2 frases, 1 emoji. {anti_hallucination}",
        "delivered": f"Fale diretamente com {customer_name}. Pedido #{order_num} concluido! Modalidade: {delivery_info}. Agradeca e deseje bom apetite. Maximo 2 frases, 1-2 emojis. {anti_hallucination}",
    }

    final_msg = ""
    for step, status, agent_name, icon in steps:
        order.status = status
        order.save(update_fields=["status"])

        role, goal, backstory = agent_configs[agent_name]
        agent = Agent(role=role, goal=goal, backstory=backstory, llm=llm, verbose=False)

        task = Task(
            description=status_prompts[status],
            expected_output="Apenas o texto da notificacao, sem prefixos ou rotulos. Exemplo: 'Oi Maria! Seu pedido ta a caminho 🛵'",
            agent=agent,
        )

        crew = Crew(agents=[agent], tasks=[task], verbose=False, memory=True)
        result = str(crew.kickoff())
        final_msg = result

        emit_notification(order.id, "notification_restaurant", {
            "step": step, "agent": agent_name, "icon": icon, "message": result[:300],
        })
        time.sleep(0.5)
        emit_notification(order.id, "notification_user", {
            "step": step, "icon": icon, "detail": result[:300], "status": status,
        })
        time.sleep(1)
        emit_notification(order.id, "step_completed", {"step": step, "status": status})
        time.sleep(1.5)

    OrderEvent.objects.create(order=order, event_type="workflow_completed", metadata={})
    ActionLog.objects.create(order=order, action_type="delivery_completed", message=final_msg)
    emit_notification(order.id, "workflow_completed", {"status": "delivered", "can_rate": True})

    return {"status": "success", "order_id": order.id, "workflow_output": final_msg, "model_used": config.flow_model}


def _handle_error(order, order_num, customer_name, llm, error, config) -> dict:
    """Trata erros do workflow."""
    from crewai import Agent, Crew, Task

    OrderEvent.objects.create(order=order, event_type="workflow_error", metadata={"error": str(error)})

    error_msg = f"Erro no processamento: {str(error)}"
    try:
        agent = Agent(
            role="Atendente de Suporte",
            goal="Enviar notificacoes naturais e empaticas para o cliente",
            backstory="Voce escreve notificacoes de app de delivery. Quando algo da errado, tranquiliza o cliente com gentileza.",
            llm=llm,
            verbose=False,
        )
        task = Task(
            description=f"Fale diretamente com {customer_name}. Houve um problema com o pedido #{order_num}. Peca desculpas em 1-2 frases, seja gentil. NAO mencione detalhes tecnicos. NUNCA comece com 'Mensagem para...' ou rotulos.",
            expected_output="Apenas o texto da notificacao, sem prefixos. Exemplo: 'Ops, tivemos um probleminha com seu pedido. Ja estamos resolvendo! 🙏'",
            agent=agent,
        )
        crew = Crew(agents=[agent], tasks=[task], verbose=False)
        error_msg = str(crew.kickoff())
    except Exception:
        pass

    emit_notification(order.id, "workflow_error", {"message": error_msg[:300]})
    return {"status": "error", "order_id": order.id, "error": str(error)}


def run_quick_status_check(order: Order) -> dict:
    """Verificacao rapida de status."""
    from crewai import Agent, Crew, Task
    from ai.llm_client import build_crewai_llm
    from backoffice.services import get_or_create_ai_config

    config = get_or_create_ai_config()
    llm = build_crewai_llm(model=config.flow_model)
    elapsed = (timezone.now() - order.created_at).total_seconds() / 60

    monitor = Agent(role="Monitor", goal="Verificar status", backstory="Voce monitora pedidos.", llm=llm, verbose=False)
    task = Task(
        description=f"Pedido #{order.id}: Status {order.status}, {elapsed:.0f} min. Resuma a situacao.",
        expected_output="Resumo do status",
        agent=monitor,
    )
    crew = Crew(agents=[monitor], tasks=[task], verbose=False, memory=True)
    result = str(crew.kickoff())

    return {"order_id": order.id, "status": order.status, "elapsed_minutes": int(elapsed), "analysis": result}
