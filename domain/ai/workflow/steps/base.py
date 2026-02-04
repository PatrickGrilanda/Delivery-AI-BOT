"""
Classe base para etapas do workflow.
Cada etapa herda desta classe e implementa sua lógica específica.
"""
from abc import ABC, abstractmethod
from domain.protocols import AgentProtocol
from domain.ai.workflow.context import WorkflowContext, StepResult


class WorkflowStep(ABC):
    """Classe base abstrata para etapas do workflow."""

    @property
    @abstractmethod
    def step_number(self) -> int:
        """Número da etapa (1-6)."""
        ...

    @property
    @abstractmethod
    def status(self) -> str:
        """Status do pedido após esta etapa."""
        ...

    @property
    @abstractmethod
    def agent_type(self) -> str:
        """Tipo de agente: 'receptionist', 'kitchen' ou 'delivery'."""
        ...

    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Nome do agente para exibição."""
        ...

    @property
    @abstractmethod
    def icon(self) -> str:
        """Ícone da etapa."""
        ...

    @abstractmethod
    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        """Retorna (description, expected_output) para tarefa do restaurante."""
        ...

    @abstractmethod
    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        """Retorna (description, expected_output) para tarefa do cliente."""
        ...

    def execute(self, context: WorkflowContext, agent: AgentProtocol) -> StepResult:
        """
        Executa a etapa do workflow.

        Args:
            context: Contexto com dados do pedido
            agent: Agente de IA a ser usado

        Returns:
            StepResult com mensagens geradas
        """
        try:
            # Gerar mensagem para restaurante
            restaurant_desc, restaurant_expected = self.get_restaurant_task(context)
            restaurant_result = agent.execute_task(restaurant_desc, restaurant_expected)

            if not restaurant_result.success:
                return StepResult(
                    restaurant_message="",
                    customer_message="",
                    success=False,
                    error=restaurant_result.error,
                )

            # Gerar mensagem para cliente
            customer_desc, customer_expected = self.get_customer_task(context)
            customer_result = agent.execute_task(customer_desc, customer_expected)

            if not customer_result.success:
                return StepResult(
                    restaurant_message=restaurant_result.output,
                    customer_message="",
                    success=False,
                    error=customer_result.error,
                )

            return StepResult(
                restaurant_message=restaurant_result.output,
                customer_message=customer_result.output,
                success=True,
            )

        except Exception as e:
            return StepResult(
                restaurant_message="",
                customer_message="",
                success=False,
                error=str(e),
            )
