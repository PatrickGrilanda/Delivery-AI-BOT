"""
Crew de Workflow de Delivery - CrewAI

Este crew simula o fluxo completo de um pedido de delivery,
com agentes especializados colaborando em cada etapa.
"""
from __future__ import annotations

from crewai import Agent, Crew, Task
from crewai.process import Process


def build_delivery_workflow_crew(llm, order_context: dict):
    """
    Cria um crew que processa o workflow completo de um pedido.

    Args:
        llm: Instancia do LLM configurado
        order_context: Dados do pedido (id, customer, items, status, etc.)
    """

    # === AGENTES ===

    receptionist = Agent(
        role="Recepcionista de Pedidos",
        goal="Receber o pedido, validar os dados e encaminhar para a cozinha",
        backstory="""Voce e o recepcionista do restaurante. Sua funcao e:
        1. Verificar se o pedido tem todos os dados necessarios
        2. Confirmar os itens e o endereco de entrega
        3. Calcular o tempo estimado inicial
        4. Encaminhar o pedido para a cozinha com instrucoes claras
        Seja sempre educado e profissional.""",
        llm=llm,
        verbose=True,
    )

    kitchen_manager = Agent(
        role="Gerente de Cozinha",
        goal="Organizar a preparacao do pedido e definir prioridades",
        backstory="""Voce gerencia a cozinha do restaurante. Sua funcao e:
        1. Analisar os itens do pedido
        2. Estimar tempo de preparo para cada item
        3. Definir a ordem de preparacao
        4. Reportar quando o pedido estiver pronto
        Voce conhece bem os tempos de preparo de cada prato.""",
        llm=llm,
        verbose=True,
    )

    time_monitor = Agent(
        role="Monitor de Tempo e Qualidade",
        goal="Monitorar o tempo de preparo e identificar riscos de atraso",
        backstory="""Voce monitora todos os pedidos em andamento. Sua funcao e:
        1. Verificar se o pedido esta dentro do tempo esperado
        2. Identificar riscos de atraso
        3. Sugerir acoes corretivas se necessario
        4. Classificar o nivel de risco (normal, atencao, critico)
        O SLA padrao e 45 minutos do pedido ate a entrega.""",
        llm=llm,
        verbose=True,
    )

    delivery_coordinator = Agent(
        role="Coordenador de Entregas",
        goal="Organizar a logistica de entrega do pedido",
        backstory="""Voce coordena as entregas do restaurante. Sua funcao e:
        1. Verificar a disponibilidade de entregadores
        2. Calcular a melhor rota
        3. Estimar tempo de entrega
        4. Atribuir o pedido a um entregador
        Voce conhece bem a regiao de entrega.""",
        llm=llm,
        verbose=True,
    )

    customer_communicator = Agent(
        role="Comunicador com Cliente",
        goal="Manter o cliente informado sobre o status do pedido",
        backstory="""Voce e responsavel pela comunicacao com o cliente. Sua funcao e:
        1. Gerar mensagens claras e amigaveis
        2. Informar o status atual do pedido
        3. Avisar sobre eventuais atrasos
        4. Agradecer pela preferencia
        Seja sempre cordial e transparente.""",
        llm=llm,
        verbose=True,
    )

    # === TAREFAS ===

    order_info = f"""
    DADOS DO PEDIDO:
    - ID: {order_context.get('order_id', 'N/A')}
    - Cliente: {order_context.get('customer_name', 'Cliente')}
    - Endereco: {order_context.get('address', 'Endereco nao informado')}
    - Itens: {order_context.get('items', [])}
    - Total: R$ {order_context.get('total', '0.00')}
    - Criado em: {order_context.get('created_at', 'agora')}
    """

    task_receive = Task(
        description=f"""Receba e valide o seguinte pedido:
        {order_info}

        Verifique se todos os dados estao corretos e encaminhe para a cozinha
        com instrucoes de preparo.""",
        expected_output="Confirmacao do pedido validado com instrucoes para a cozinha",
        agent=receptionist,
    )

    task_kitchen = Task(
        description="""Com base no pedido recebido do recepcionista:

        1. Liste os itens a serem preparados
        2. Estime o tempo de preparo de cada item
        3. Defina a ordem de preparacao (mais demorado primeiro)
        4. Informe o tempo total estimado de preparo

        Considere que temos uma cozinha eficiente.""",
        expected_output="Plano de preparo com tempos estimados e ordem de producao",
        agent=kitchen_manager,
    )

    task_monitor = Task(
        description="""Analise o plano de preparo da cozinha e:

        1. Verifique se o tempo total esta dentro do SLA (45 min)
        2. Identifique possiveis gargalos
        3. Classifique o risco: NORMAL (< 30min), ATENCAO (30-40min), CRITICO (> 40min)
        4. Sugira acoes se houver risco de atraso

        Seja preciso na analise de tempo.""",
        expected_output="Analise de risco com classificacao e recomendacoes",
        agent=time_monitor,
    )

    task_delivery = Task(
        description=f"""Organize a entrega do pedido:

        Endereco: {order_context.get('address', 'Endereco nao informado')}

        1. Verifique disponibilidade de entregador (simule que ha 3 disponiveis)
        2. Escolha o melhor entregador para a rota
        3. Estime o tempo de entrega apos saida
        4. Confirme a atribuicao do pedido

        Considere que a regiao e proxima ao restaurante.""",
        expected_output="Confirmacao de entregador atribuido com tempo estimado de entrega",
        agent=delivery_coordinator,
    )

    task_communicate = Task(
        description="""Com base em todas as informacoes anteriores, gere uma mensagem
        para o cliente informando:

        1. Confirmacao do pedido
        2. Tempo estimado de entrega
        3. Nome do entregador (invente um nome)
        4. Agradecimento

        A mensagem deve ser curta, clara e amigavel.
        Use no maximo 3-4 linhas.""",
        expected_output="Mensagem pronta para enviar ao cliente via SMS/WhatsApp",
        agent=customer_communicator,
    )

    # === CREW ===

    crew = Crew(
        agents=[receptionist, kitchen_manager, time_monitor, delivery_coordinator, customer_communicator],
        tasks=[task_receive, task_kitchen, task_monitor, task_delivery, task_communicate],
        process=Process.sequential,
        verbose=True,
    )

    return crew
