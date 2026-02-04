"""
Servico que executa o workflow de delivery usando CrewAI.
Segue o fluxo definido em flow.md
Todas as mensagens são geradas pela IA, nenhuma é hardcoded.
"""
from __future__ import annotations

import time
from django.utils import timezone

from orders.models import ActionLog, Order, OrderEvent


def emit_notification(order_id: int, event_type: str, data: dict):
    """Emite notificação via SSE."""
    try:
        from ai.views_sse import emit_event
        emit_event(order_id, event_type, data)
    except Exception:
        pass


def run_delivery_workflow(order: Order) -> dict:
    """
    Executa o workflow completo de delivery usando CrewAI.
    Todas as mensagens são geradas pelos agentes de IA.
    """
    from crewai import Agent, Crew, Task

    from ai.llm_client import build_crewai_llm
    from backoffice.services import get_or_create_ai_config

    config = get_or_create_ai_config()
    customer_name = order.customer.name
    order_num = order.id

    # Itens do pedido
    items_list = [
        f"{item.quantity}x {item.product.name}"
        for item in order.items.select_related("product").all()
    ]
    items_str = ", ".join(items_list) if items_list else "itens do pedido"
    total = f"R$ {order.total}"

    # Registrar inicio
    OrderEvent.objects.create(
        order=order,
        event_type="workflow_started",
        metadata={"model": config.flow_model},
    )

    emit_notification(order.id, "workflow_started", {"step": 0})

    try:
        llm = build_crewai_llm(model=config.flow_model)

        # ============================================
        # ETAPA 1: Recepcionista RECEBE o pedido
        # ============================================
        order.status = "received"
        order.save(update_fields=["status"])

        receptionist = Agent(
            role="Recepcionista do Restaurante",
            goal="Receber pedidos e comunicar com clareza",
            backstory="Voce e o recepcionista do restaurante. Seja profissional e simpatico.",
            llm=llm,
            verbose=False,
        )

        # Tarefa: gerar mensagem para o restaurante
        task1_restaurant = Task(
            description=f"""Voce recebeu o pedido #{order_num}.
Cliente: {customer_name}
Itens: {items_str}
Total: {total}

Gere uma mensagem CURTA (1-2 frases) para a equipe do restaurante informando sobre o novo pedido.""",
            expected_output="Mensagem curta para a equipe do restaurante",
            agent=receptionist,
        )

        crew1a = Crew(agents=[receptionist], tasks=[task1_restaurant], verbose=False)
        msg_restaurant_1 = str(crew1a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 1,
            "agent": "Recepcionista",
            "icon": "📋",
            "message": msg_restaurant_1[:300],
        })

        # Tarefa: gerar mensagem para o cliente
        task1_user = Task(
            description=f"""O pedido #{order_num} do cliente {customer_name} foi recebido.
Itens: {items_str}

Gere uma mensagem CURTA e AMIGAVEL (1-2 frases) para o cliente confirmando que o pedido foi recebido.""",
            expected_output="Mensagem curta e amigavel para o cliente",
            agent=receptionist,
        )

        crew1b = Crew(agents=[receptionist], tasks=[task1_user], verbose=False)
        msg_user_1 = str(crew1b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 1,
            "icon": "📋",
            "detail": msg_user_1[:300],
            "status": "received",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 1, "status": "received"})
        time.sleep(2)  # Delay entre etapas

        # ============================================
        # ETAPA 2: Recepcionista CONFIRMA e envia pra cozinha
        # ============================================
        order.status = "confirmed"
        order.save(update_fields=["status"])

        task2_restaurant = Task(
            description=f"""O pedido #{order_num} foi validado e sera enviado para a cozinha.
Itens: {items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que o pedido foi confirmado e esta indo para a cozinha.""",
            expected_output="Mensagem curta para a equipe",
            agent=receptionist,
        )

        crew2a = Crew(agents=[receptionist], tasks=[task2_restaurant], verbose=False)
        msg_restaurant_2 = str(crew2a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 2,
            "agent": "Recepcionista",
            "icon": "✅",
            "message": msg_restaurant_2[:300],
        })

        task2_user = Task(
            description=f"""O pedido #{order_num} do cliente {customer_name} foi confirmado e enviado para preparo.

Gere uma mensagem CURTA e AMIGAVEL (1-2 frases) para o cliente informando que o pedido foi confirmado.""",
            expected_output="Mensagem curta para o cliente",
            agent=receptionist,
        )

        crew2b = Crew(agents=[receptionist], tasks=[task2_user], verbose=False)
        msg_user_2 = str(crew2b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 2,
            "icon": "✅",
            "detail": msg_user_2[:300],
            "status": "confirmed",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 2, "status": "confirmed"})
        time.sleep(2)  # Delay entre etapas

        # ============================================
        # ETAPA 3: Cozinha PREPARA o pedido
        # ============================================
        order.status = "preparing"
        order.save(update_fields=["status"])

        kitchen = Agent(
            role="Chef da Cozinha",
            goal="Preparar pedidos com qualidade e comunicar o status",
            backstory="Voce e o chef responsavel pela cozinha. Seja profissional.",
            llm=llm,
            verbose=False,
        )

        task3_restaurant = Task(
            description=f"""Voce vai iniciar o preparo do pedido #{order_num}.
Itens: {items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que iniciou o preparo.""",
            expected_output="Mensagem curta para a equipe",
            agent=kitchen,
        )

        crew3a = Crew(agents=[kitchen], tasks=[task3_restaurant], verbose=False)
        msg_restaurant_3 = str(crew3a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 3,
            "agent": "Cozinha",
            "icon": "👨‍🍳",
            "message": msg_restaurant_3[:300],
        })

        task3_user = Task(
            description=f"""O pedido #{order_num} do cliente {customer_name} esta sendo preparado.
Itens: {items_str}

Gere uma mensagem CURTA e AMIGAVEL (1-2 frases) para o cliente informando que o pedido esta em preparo.""",
            expected_output="Mensagem curta para o cliente",
            agent=kitchen,
        )

        crew3b = Crew(agents=[kitchen], tasks=[task3_user], verbose=False)
        msg_user_3 = str(crew3b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 3,
            "icon": "👨‍🍳",
            "detail": msg_user_3[:300],
            "status": "preparing",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 3, "status": "preparing"})
        time.sleep(2)  # Delay entre etapas

        # ============================================
        # ETAPA 4: Cozinha FINALIZA (pronto para entrega)
        # ============================================
        order.status = "ready"
        order.save(update_fields=["status"])

        task4_restaurant = Task(
            description=f"""O pedido #{order_num} foi finalizado e esta pronto para entrega.
Itens: {items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que o pedido esta pronto.""",
            expected_output="Mensagem curta para a equipe",
            agent=kitchen,
        )

        crew4a = Crew(agents=[kitchen], tasks=[task4_restaurant], verbose=False)
        msg_restaurant_4 = str(crew4a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 4,
            "agent": "Cozinha",
            "icon": "🍽️",
            "message": msg_restaurant_4[:300],
        })

        task4_user = Task(
            description=f"""O pedido #{order_num} do cliente {customer_name} esta pronto!

Gere uma mensagem CURTA e AMIGAVEL (1-2 frases) para o cliente informando que o pedido esta pronto para entrega.""",
            expected_output="Mensagem curta para o cliente",
            agent=kitchen,
        )

        crew4b = Crew(agents=[kitchen], tasks=[task4_user], verbose=False)
        msg_user_4 = str(crew4b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 4,
            "icon": "🍽️",
            "detail": msg_user_4[:300],
            "status": "ready",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 4, "status": "ready"})
        time.sleep(2)  # Delay entre etapas

        # ============================================
        # ETAPA 5: Entregador SAI para entrega
        # ============================================
        order.status = "delivering"
        order.save(update_fields=["status"])

        delivery = Agent(
            role="Entregador",
            goal="Realizar entregas com eficiencia e simpatia",
            backstory="Voce e o entregador do restaurante. Seja cordial e eficiente.",
            llm=llm,
            verbose=False,
        )

        task5_restaurant = Task(
            description=f"""Voce esta saindo para entregar o pedido #{order_num}.
Cliente: {customer_name}
Total: {total}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que saiu para entrega.""",
            expected_output="Mensagem curta para a equipe",
            agent=delivery,
        )

        crew5a = Crew(agents=[delivery], tasks=[task5_restaurant], verbose=False)
        msg_restaurant_5 = str(crew5a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 5,
            "agent": "Entregador",
            "icon": "🚴",
            "message": msg_restaurant_5[:300],
        })

        task5_user = Task(
            description=f"""O pedido #{order_num} do cliente {customer_name} saiu para entrega!

Gere uma mensagem CURTA e AMIGAVEL (1-2 frases) para o cliente informando que o pedido esta a caminho.""",
            expected_output="Mensagem curta para o cliente",
            agent=delivery,
        )

        crew5b = Crew(agents=[delivery], tasks=[task5_user], verbose=False)
        msg_user_5 = str(crew5b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 5,
            "icon": "🚴",
            "detail": msg_user_5[:300],
            "status": "delivering",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 5, "status": "delivering"})
        time.sleep(2)  # Delay entre etapas

        # ============================================
        # ETAPA 6: Pedido ENTREGUE
        # ============================================
        order.status = "delivered"
        order.save(update_fields=["status"])

        task6_restaurant = Task(
            description=f"""O pedido #{order_num} foi entregue com sucesso!
Cliente: {customer_name}
Total: {total}

Gere uma mensagem CURTA (1-2 frases) para a equipe confirmando a entrega.""",
            expected_output="Mensagem curta para a equipe",
            agent=delivery,
        )

        crew6a = Crew(agents=[delivery], tasks=[task6_restaurant], verbose=False)
        msg_restaurant_6 = str(crew6a.kickoff())

        emit_notification(order.id, "notification_restaurant", {
            "step": 6,
            "agent": "Entregador",
            "icon": "📦",
            "message": msg_restaurant_6[:300],
        })

        task6_user = Task(
            description=f"""O pedido #{order_num} foi entregue para {customer_name}!

Gere uma mensagem CURTA, AMIGAVEL e CALOROSA (1-2 frases) agradecendo o cliente e desejando bom apetite.""",
            expected_output="Mensagem de agradecimento para o cliente",
            agent=delivery,
        )

        crew6b = Crew(agents=[delivery], tasks=[task6_user], verbose=False)
        msg_user_6 = str(crew6b.kickoff())

        time.sleep(1)  # Delay antes da notificação do usuário

        emit_notification(order.id, "notification_user", {
            "step": 6,
            "icon": "🎉",
            "detail": msg_user_6[:300],
            "status": "delivered",
        })

        time.sleep(1.5)  # Delay antes de completar o step
        emit_notification(order.id, "step_completed", {"step": 6, "status": "delivered"})

        # Registrar conclusão
        OrderEvent.objects.create(
            order=order,
            event_type="workflow_completed",
            metadata={"final_message": msg_user_6[:500]},
        )

        ActionLog.objects.create(
            order=order,
            action_type="delivery_completed",
            message=msg_user_6,
        )

        emit_notification(order.id, "workflow_completed", {
            "status": "delivered",
            "can_rate": True,
        })

        return {
            "status": "success",
            "order_id": order.id,
            "workflow_output": msg_user_6,
            "model_used": config.flow_model,
        }

    except Exception as e:
        OrderEvent.objects.create(
            order=order,
            event_type="workflow_error",
            metadata={"error": str(e)},
        )

        # Tentar gerar mensagem de erro via IA
        error_msg = f"Erro no processamento: {str(e)}"
        try:
            error_agent = Agent(
                role="Atendente",
                goal="Comunicar problemas com empatia",
                backstory="Voce ajuda clientes quando ha problemas.",
                llm=llm,
                verbose=False,
            )
            error_task = Task(
                description=f"""Houve um problema tecnico com o pedido #{order_num} do cliente {customer_name}.
Erro: {str(e)[:100]}

Gere uma mensagem CURTA e EMPATICA (1-2 frases) pedindo desculpas ao cliente.""",
                expected_output="Mensagem de desculpas para o cliente",
                agent=error_agent,
            )
            error_crew = Crew(agents=[error_agent], tasks=[error_task], verbose=False)
            error_msg = str(error_crew.kickoff())
        except Exception:
            pass

        emit_notification(order.id, "workflow_error", {
            "message": error_msg[:300],
        })

        return {
            "status": "error",
            "order_id": order.id,
            "error": str(e),
        }


def run_quick_status_check(order: Order) -> dict:
    """Verificação rápida de status."""
    from crewai import Agent, Crew, Task
    from ai.llm_client import build_crewai_llm
    from backoffice.services import get_or_create_ai_config

    config = get_or_create_ai_config()
    llm = build_crewai_llm(model=config.flow_model)

    elapsed = (timezone.now() - order.created_at).total_seconds() / 60

    monitor = Agent(
        role="Monitor",
        goal="Verificar status do pedido",
        backstory="Voce monitora pedidos.",
        llm=llm,
        verbose=False,
    )

    task = Task(
        description=f"Pedido #{order.id}: Status {order.status}, {elapsed:.0f} min. Resuma a situacao.",
        expected_output="Resumo do status atual",
        agent=monitor,
    )

    crew = Crew(agents=[monitor], tasks=[task], verbose=False)
    result = str(crew.kickoff())

    return {
        "order_id": order.id,
        "status": order.status,
        "elapsed_minutes": int(elapsed),
        "analysis": result,
    }
