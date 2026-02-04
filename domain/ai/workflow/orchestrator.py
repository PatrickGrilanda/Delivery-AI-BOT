"""
Orquestrador do Workflow de Delivery.
Coordena a execução das etapas do workflow.
"""
import time
import logging
from dataclasses import dataclass
from typing import Any

from domain.protocols import (
    ConfigProviderProtocol,
    AgentFactoryProtocol,
    NotificationServiceProtocol,
    OrderRepositoryProtocol,
)
from domain.exceptions import WorkflowError, WorkflowStepError, AgentExecutionError
from domain.ai.workflow.context import WorkflowContext
from domain.ai.workflow.steps.base import WorkflowStep
from domain.ai.workflow.steps.implementations import DEFAULT_WORKFLOW_STEPS

logger = logging.getLogger(__name__)


@dataclass
class WorkflowResult:
    """Resultado da execução do workflow."""
    status: str
    order_id: int
    final_message: str | None = None
    model_used: str | None = None
    error: str | None = None


class WorkflowOrchestrator:
    """
    Orquestrador do workflow de delivery.

    Responsável por:
    - Coordenar a execução das etapas
    - Gerenciar notificações
    - Atualizar status do pedido
    - Tratar erros

    Não é responsável por:
    - Criar agentes (delegado para AgentFactory)
    - Persistir dados (delegado para Repository)
    - Enviar notificações (delegado para NotificationService)
    """

    def __init__(
        self,
        config_provider: ConfigProviderProtocol,
        agent_factory: AgentFactoryProtocol,
        notification_service: NotificationServiceProtocol,
        order_repository: OrderRepositoryProtocol,
        steps: list[WorkflowStep] | None = None,
        step_delay: float = 1.5,
        notification_delay: float = 1.0,
    ):
        self._config = config_provider
        self._agent_factory = agent_factory
        self._notifier = notification_service
        self._order_repo = order_repository
        self._steps = steps or DEFAULT_WORKFLOW_STEPS
        self._step_delay = step_delay
        self._notification_delay = notification_delay

    def run(self, order: Any) -> WorkflowResult:
        """
        Executa o workflow completo para um pedido.

        Args:
            order: Modelo do pedido (Django Order)

        Returns:
            WorkflowResult com status e mensagem final
        """
        context = WorkflowContext.from_order(order)
        logger.info(f"Iniciando workflow para pedido #{context.order_id}")

        # Registrar início
        self._log_event(order, "workflow_started")
        self._notifier.notify_workflow_started(context.order_id)

        try:
            # Criar agentes
            agents = {
                "receptionist": self._agent_factory.create_receptionist(),
                "kitchen": self._agent_factory.create_kitchen(),
                "delivery": self._agent_factory.create_delivery(),
            }

            final_message = None

            # Executar cada etapa
            for step in self._steps:
                result = self._execute_step(context, step, agents[step.agent_type], order)
                final_message = result

                if context.has_error:
                    break

            if context.has_error:
                return self._handle_error(context, order)

            # Registrar conclusão
            self._log_event(order, "workflow_completed", {"final_message": final_message})
            self._notifier.notify_workflow_completed(context.order_id)

            logger.info(f"Workflow completado para pedido #{context.order_id}")

            return WorkflowResult(
                status="success",
                order_id=context.order_id,
                final_message=final_message,
                model_used=self._config.get_flow_model(),
            )

        except Exception as e:
            logger.exception(f"Erro no workflow #{context.order_id}: {e}")
            context.has_error = True
            context.error_message = str(e)
            return self._handle_error(context, order)

    def _execute_step(
        self,
        context: WorkflowContext,
        step: WorkflowStep,
        agent: Any,
        order: Any,
    ) -> str:
        """Executa uma etapa do workflow."""
        logger.debug(f"Executando etapa {step.step_number}: {step.status}")

        # Atualizar status do pedido
        order.status = step.status
        order.save(update_fields=["status"])

        # Executar etapa
        result = step.execute(context, agent)

        if not result.success:
            context.has_error = True
            context.error_message = result.error
            raise WorkflowStepError(step.status, result.error or "Erro desconhecido")

        # Notificar restaurante
        self._notifier.notify_restaurant(
            order_id=context.order_id,
            step=step.step_number,
            agent=step.agent_name,
            icon=step.icon,
            message=result.restaurant_message,
        )

        time.sleep(self._notification_delay)

        # Notificar cliente
        self._notifier.notify_customer(
            order_id=context.order_id,
            step=step.step_number,
            icon=step.icon,
            message=result.customer_message,
            status=step.status,
        )

        time.sleep(self._notification_delay)

        # Notificar conclusão da etapa
        self._notifier.notify_step_completed(
            order_id=context.order_id,
            step=step.step_number,
            status=step.status,
        )

        # Delay entre etapas
        time.sleep(self._step_delay)

        # Salvar resultado
        context.step_results[step.status] = result.customer_message

        return result.customer_message

    def _handle_error(self, context: WorkflowContext, order: Any) -> WorkflowResult:
        """Trata erro no workflow."""
        error_msg = context.error_message or "Erro desconhecido"

        self._log_event(order, "workflow_error", {"error": error_msg})
        self._notifier.notify_workflow_error(context.order_id, error_msg)

        return WorkflowResult(
            status="error",
            order_id=context.order_id,
            error=error_msg,
        )

    def _log_event(self, order: Any, event_type: str, metadata: dict | None = None):
        """Registra evento no banco de dados."""
        try:
            from orders.models import OrderEvent
            OrderEvent.objects.create(
                order=order,
                event_type=event_type,
                metadata=metadata or {},
            )
        except Exception as e:
            logger.error(f"Falha ao registrar evento: {e}")
