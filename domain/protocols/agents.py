"""
Protocols para agentes de IA.
Define interfaces para criação e execução de agentes.
"""
from typing import Protocol, Any
from dataclasses import dataclass


@dataclass
class AgentConfig:
    """Configuração de um agente."""
    role: str
    goal: str
    backstory: str


@dataclass
class TaskResult:
    """Resultado da execução de uma tarefa."""
    output: str
    success: bool = True
    error: str | None = None


class AgentProtocol(Protocol):
    """Interface para um agente de IA."""

    def execute_task(self, description: str, expected_output: str) -> TaskResult:
        """Executa uma tarefa e retorna o resultado."""
        ...


class AgentFactoryProtocol(Protocol):
    """Interface para factory de agentes."""

    def create_receptionist(self) -> AgentProtocol:
        """Cria agente recepcionista."""
        ...

    def create_kitchen(self) -> AgentProtocol:
        """Cria agente da cozinha."""
        ...

    def create_delivery(self) -> AgentProtocol:
        """Cria agente entregador."""
        ...
