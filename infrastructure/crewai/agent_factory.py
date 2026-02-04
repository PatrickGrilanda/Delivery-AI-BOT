"""
Factory de agentes usando CrewAI.
"""
from typing import Any
from domain.protocols import AgentFactoryProtocol, AgentProtocol, TaskResult


class CrewAIAgent:
    """Wrapper para agente CrewAI que implementa AgentProtocol."""

    def __init__(self, agent: Any, llm: Any):
        self._agent = agent
        self._llm = llm

    def execute_task(self, description: str, expected_output: str) -> TaskResult:
        """Executa uma tarefa usando CrewAI."""
        from crewai import Crew, Task

        task = Task(
            description=description,
            expected_output=expected_output,
            agent=self._agent,
        )

        crew = Crew(agents=[self._agent], tasks=[task], verbose=False)

        try:
            result = str(crew.kickoff())
            return TaskResult(output=result, success=True)
        except Exception as e:
            return TaskResult(output="", success=False, error=str(e))


class CrewAIAgentFactory:
    """Factory para criar agentes CrewAI."""

    def __init__(self, llm: Any):
        self._llm = llm

    def create_receptionist(self) -> AgentProtocol:
        from crewai import Agent

        agent = Agent(
            role="Recepcionista do Restaurante",
            goal="Receber pedidos e comunicar com clareza",
            backstory="Você é o recepcionista do restaurante. Seja profissional e simpático.",
            llm=self._llm,
            verbose=False,
        )
        return CrewAIAgent(agent, self._llm)

    def create_kitchen(self) -> AgentProtocol:
        from crewai import Agent

        agent = Agent(
            role="Chef da Cozinha",
            goal="Preparar pedidos com qualidade e comunicar o status",
            backstory="Você é o chef responsável pela cozinha. Seja profissional.",
            llm=self._llm,
            verbose=False,
        )
        return CrewAIAgent(agent, self._llm)

    def create_delivery(self) -> AgentProtocol:
        from crewai import Agent

        agent = Agent(
            role="Entregador",
            goal="Realizar entregas com eficiência e simpatia",
            backstory="Você é o entregador do restaurante. Seja cordial e eficiente.",
            llm=self._llm,
            verbose=False,
        )
        return CrewAIAgent(agent, self._llm)
