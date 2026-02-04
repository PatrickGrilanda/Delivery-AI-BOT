from __future__ import annotations

from ai.prompts.loader import load_prompt


def build_monitoring_crew(llm):
    try:
        from crewai import Agent, Crew, Task
        from crewai.process import Process
    except Exception as exc:  # pragma: no cover - optional at runtime
        raise RuntimeError("CrewAI nao esta instalado.") from exc

    order_analyst = Agent(
        role="Order Analyst",
        goal="Analisar o pedido e resumir a situacao atual.",
        backstory=load_prompt("order_analyst.md"),
        llm=llm,
    )
    eta_verifier = Agent(
        role="ETA Verifier",
        goal="Calcular risco de atraso com base no SLA.",
        backstory=load_prompt("eta_verifier.md"),
        llm=llm,
    )
    ops_supervisor = Agent(
        role="Ops Supervisor",
        goal="Decidir se operacoes devem ser alertadas.",
        backstory=load_prompt("ops_supervisor.md"),
        llm=llm,
    )
    communicator = Agent(
        role="Customer Communicator",
        goal="Gerar mensagem simples para o cliente.",
        backstory=load_prompt("customer_communicator.md"),
        llm=llm,
    )

    tasks = [
        Task(
            description="Analisar dados do pedido e resumir a situacao atual.",
            expected_output="Resumo do pedido com status, itens e informacoes do cliente.",
            agent=order_analyst,
        ),
        Task(
            description="Calcular ETA e classificar nivel de risco de atraso.",
            expected_output="ETA em minutos e nivel de risco (normal, risk ou delayed).",
            agent=eta_verifier,
        ),
        Task(
            description="Decidir se operacoes devem ser alertadas com base no risco.",
            expected_output="Decisao sobre alerta: sim ou nao, com justificativa.",
            agent=ops_supervisor,
        ),
        Task(
            description="Gerar mensagem clara e educada para o cliente sobre o pedido.",
            expected_output="Mensagem curta para o cliente informando status do pedido.",
            agent=communicator,
        ),
    ]

    return Crew(
        agents=[order_analyst, eta_verifier, ops_supervisor, communicator],
        tasks=tasks,
        process=Process.sequential,
    )
