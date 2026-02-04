"""
Exceções do domínio.
Define exceções específicas para tratamento adequado de erros.
"""


class DomainError(Exception):
    """Erro base do domínio."""
    pass


# Erros de Workflow
class WorkflowError(DomainError):
    """Erro base em workflows."""
    pass


class WorkflowStepError(WorkflowError):
    """Erro na execução de uma etapa do workflow."""

    def __init__(self, step: str, message: str):
        self.step = step
        super().__init__(f"Erro na etapa '{step}': {message}")


class AgentExecutionError(WorkflowError):
    """Erro na execução de um agente IA."""

    def __init__(self, agent: str, message: str):
        self.agent = agent
        super().__init__(f"Erro no agente '{agent}': {message}")


# Erros de Notificação
class NotificationError(DomainError):
    """Erro ao enviar notificação."""
    pass


# Erros de Repositório
class EntityNotFoundError(DomainError):
    """Entidade não encontrada."""

    def __init__(self, entity: str, identifier: str | int):
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} não encontrado(a): {identifier}")


class OrderNotFoundError(EntityNotFoundError):
    """Pedido não encontrado."""

    def __init__(self, order_id: int):
        super().__init__("Pedido", order_id)


class CustomerNotFoundError(EntityNotFoundError):
    """Cliente não encontrado."""

    def __init__(self, identifier: str | int):
        super().__init__("Cliente", identifier)


class ProductNotFoundError(EntityNotFoundError):
    """Produto não encontrado."""

    def __init__(self, identifier: str | int):
        super().__init__("Produto", identifier)


# Erros de Chat
class ChatError(DomainError):
    """Erro base no processamento do chat."""
    pass


class ToolNotFoundError(ChatError):
    """Tool não encontrada."""

    def __init__(self, tool_name: str):
        self.tool_name = tool_name
        super().__init__(f"Tool não encontrada: {tool_name}")


class ToolExecutionError(ChatError):
    """Erro na execução de uma tool."""

    def __init__(self, tool_name: str, message: str):
        self.tool_name = tool_name
        super().__init__(f"Erro ao executar tool '{tool_name}': {message}")


# Erros de LLM
class LLMError(DomainError):
    """Erro na comunicação com LLM."""
    pass


class LLMConnectionError(LLMError):
    """Erro de conexão com o LLM."""
    pass


class LLMResponseError(LLMError):
    """Erro na resposta do LLM."""
    pass
