"""
Container de Injeção de Dependências.
Centraliza a criação e configuração de todas as dependências do sistema.
"""
from functools import lru_cache

from domain.protocols import (
    ConfigProviderProtocol,
    ProductRepositoryProtocol,
    CustomerRepositoryProtocol,
    OrderRepositoryProtocol,
    NotificationServiceProtocol,
    AgentFactoryProtocol,
    CrewAILLMFactoryProtocol,
    LLMClientProtocol,
)


class Container:
    """
    Container de Injeção de Dependências.

    Uso:
        container = Container()
        product_repo = container.product_repository()
        workflow_service = container.workflow_service()
    """

    def __init__(self):
        self._instances = {}

    def _singleton(self, key: str, factory):
        """Garante uma única instância por chave."""
        if key not in self._instances:
            self._instances[key] = factory()
        return self._instances[key]

    # ==================== Config ====================

    def config_provider(self) -> ConfigProviderProtocol:
        """Provedor de configuração."""
        def factory():
            from infrastructure.django.config import DjangoConfigProvider
            return DjangoConfigProvider()
        return self._singleton("config_provider", factory)

    # ==================== Repositories ====================

    def product_repository(self) -> ProductRepositoryProtocol:
        """Repositório de produtos."""
        def factory():
            from infrastructure.django.repositories import DjangoProductRepository
            return DjangoProductRepository()
        return self._singleton("product_repository", factory)

    def customer_repository(self) -> CustomerRepositoryProtocol:
        """Repositório de clientes."""
        def factory():
            from infrastructure.django.repositories import DjangoCustomerRepository
            return DjangoCustomerRepository()
        return self._singleton("customer_repository", factory)

    def order_repository(self) -> OrderRepositoryProtocol:
        """Repositório de pedidos."""
        def factory():
            from infrastructure.django.repositories import DjangoOrderRepository
            return DjangoOrderRepository()
        return self._singleton("order_repository", factory)

    # ==================== Services ====================

    def notification_service(self) -> NotificationServiceProtocol:
        """Serviço de notificações SSE."""
        def factory():
            from infrastructure.sse.notification_service import SSENotificationService
            return SSENotificationService()
        return self._singleton("notification_service", factory)

    def llm_factory(self) -> CrewAILLMFactoryProtocol:
        """Factory de LLM para CrewAI."""
        def factory():
            from infrastructure.crewai.llm_factory import CrewAILLMFactory
            return CrewAILLMFactory()
        return self._singleton("llm_factory", factory)

    def llm_client(self) -> LLMClientProtocol:
        """Cliente LLM para chat."""
        def factory():
            from infrastructure.openai.llm_client import OpenAILLMClient
            return OpenAILLMClient.from_django_settings()
        return self._singleton("llm_client", factory)

    def agent_factory(self) -> AgentFactoryProtocol:
        """Factory de agentes CrewAI."""
        def factory():
            from infrastructure.crewai.agent_factory import CrewAIAgentFactory
            config = self.config_provider()
            llm_factory = self.llm_factory()
            llm = llm_factory.create(config.get_flow_model())
            return CrewAIAgentFactory(llm)
        # Não é singleton pois depende do model atual
        from infrastructure.crewai.agent_factory import CrewAIAgentFactory
        config = self.config_provider()
        llm_factory = self.llm_factory()
        llm = llm_factory.create(config.get_flow_model())
        return CrewAIAgentFactory(llm)

    # ==================== Domain Services ====================

    def workflow_service(self):
        """Serviço de workflow de delivery."""
        from domain.ai.workflow.orchestrator import WorkflowOrchestrator
        return WorkflowOrchestrator(
            config_provider=self.config_provider(),
            agent_factory=self.agent_factory(),
            notification_service=self.notification_service(),
            order_repository=self.order_repository(),
        )

    def chat_service(self):
        """Serviço de chat."""
        from domain.chat.service import ChatService
        return ChatService(
            config_provider=self.config_provider(),
            llm_client=self.llm_client(),
            product_repository=self.product_repository(),
            customer_repository=self.customer_repository(),
            order_repository=self.order_repository(),
            notification_service=self.notification_service(),
        )


# Instância global do container
_container: Container | None = None


def get_container() -> Container:
    """Retorna a instância global do container."""
    global _container
    if _container is None:
        _container = Container()
    return _container


def reset_container() -> None:
    """Reseta o container (útil para testes)."""
    global _container
    _container = None
