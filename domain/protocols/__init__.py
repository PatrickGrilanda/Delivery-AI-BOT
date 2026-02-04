"""
Protocols (Interfaces) do domínio.
Define contratos que permitem inversão de dependências.
"""
from .llm import (
    LLMResponse,
    LLMClientProtocol,
    ToolEnabledLLMProtocol,
    CrewAILLMFactoryProtocol,
)
from .config import ConfigProviderProtocol
from .repositories import (
    ProductDTO,
    CustomerDTO,
    OrderItemDTO,
    OrderDTO,
    ProductRepositoryProtocol,
    CustomerRepositoryProtocol,
    OrderRepositoryProtocol,
)
from .notifications import (
    NotificationType,
    RestaurantNotification,
    CustomerNotification,
    NotificationServiceProtocol,
)
from .agents import (
    AgentConfig,
    TaskResult,
    AgentProtocol,
    AgentFactoryProtocol,
)

__all__ = [
    # LLM
    "LLMResponse",
    "LLMClientProtocol",
    "ToolEnabledLLMProtocol",
    "CrewAILLMFactoryProtocol",
    # Config
    "ConfigProviderProtocol",
    # Repositories
    "ProductDTO",
    "CustomerDTO",
    "OrderItemDTO",
    "OrderDTO",
    "ProductRepositoryProtocol",
    "CustomerRepositoryProtocol",
    "OrderRepositoryProtocol",
    # Notifications
    "NotificationType",
    "RestaurantNotification",
    "CustomerNotification",
    "NotificationServiceProtocol",
    # Agents
    "AgentConfig",
    "TaskResult",
    "AgentProtocol",
    "AgentFactoryProtocol",
]
