from __future__ import annotations

from ai.prompts.loader import load_prompt


def build_reporting_crew(llm):
    try:
        from crewai import Agent, Crew, Task
        from crewai.process import Process
    except Exception as exc:  # pragma: no cover - optional at runtime
        raise RuntimeError("CrewAI nao esta instalado.") from exc

    reporter = Agent(
        role="Reporter",
        goal="Gerar resumo diario dos indicadores.",
        backstory=load_prompt("reporter.md"),
        llm=llm,
    )
    qa_checker = Agent(
        role="QA Checker",
        goal="Verificar consistencia do relatorio.",
        backstory="Confere se os numeros estao coerentes e o texto esta claro.",
        llm=llm,
    )

    tasks = [
        Task(
            description="Agregue os dados do dia e gere um resumo com metricas.",
            expected_output="Relatorio com total de pedidos, eventos e breakdown por status.",
            agent=reporter,
        ),
        Task(
            description="Revise o resumo verificando consistencia dos dados.",
            expected_output="Relatorio revisado com confirmacao de que os dados estao corretos.",
            agent=qa_checker,
        ),
    ]

    return Crew(agents=[reporter, qa_checker], tasks=tasks, process=Process.sequential)
