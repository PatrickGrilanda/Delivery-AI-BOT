"""
Implementações das etapas do workflow de delivery.
Cada classe representa uma etapa específica do processo.
"""
from domain.ai.workflow.steps.base import WorkflowStep
from domain.ai.workflow.context import WorkflowContext


class ReceptionStep(WorkflowStep):
    """Etapa 1: Recepcionista recebe o pedido."""

    step_number = 1
    status = "received"
    agent_type = "receptionist"
    agent_name = "Recepcionista"
    icon = "📋"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""Você recebeu o pedido #{context.order_id}.
Cliente: {context.customer_name}
Itens: {context.items_str}
Total: {context.total}

Gere uma mensagem CURTA (1-2 frases) para a equipe do restaurante informando sobre o novo pedido."""

        return description, "Mensagem curta para a equipe do restaurante"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} do cliente {context.customer_name} foi recebido.
Itens: {context.items_str}

Gere uma mensagem CURTA e AMIGÁVEL (1-2 frases) para o cliente confirmando que o pedido foi recebido."""

        return description, "Mensagem curta e amigável para o cliente"


class ConfirmationStep(WorkflowStep):
    """Etapa 2: Recepcionista confirma e envia para cozinha."""

    step_number = 2
    status = "confirmed"
    agent_type = "receptionist"
    agent_name = "Recepcionista"
    icon = "✅"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} foi validado e será enviado para a cozinha.
Itens: {context.items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que o pedido foi confirmado e está indo para a cozinha."""

        return description, "Mensagem curta para a equipe"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} do cliente {context.customer_name} foi confirmado e enviado para preparo.

Gere uma mensagem CURTA e AMIGÁVEL (1-2 frases) para o cliente informando que o pedido foi confirmado."""

        return description, "Mensagem curta para o cliente"


class PreparationStep(WorkflowStep):
    """Etapa 3: Cozinha inicia o preparo."""

    step_number = 3
    status = "preparing"
    agent_type = "kitchen"
    agent_name = "Cozinha"
    icon = "👨‍🍳"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""Você vai iniciar o preparo do pedido #{context.order_id}.
Itens: {context.items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que iniciou o preparo."""

        return description, "Mensagem curta para a equipe"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} do cliente {context.customer_name} está sendo preparado.
Itens: {context.items_str}

Gere uma mensagem CURTA e AMIGÁVEL (1-2 frases) para o cliente informando que o pedido está em preparo."""

        return description, "Mensagem curta para o cliente"


class ReadyStep(WorkflowStep):
    """Etapa 4: Pedido pronto para entrega."""

    step_number = 4
    status = "ready"
    agent_type = "kitchen"
    agent_name = "Cozinha"
    icon = "🍽️"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} foi finalizado e está pronto para entrega.
Itens: {context.items_str}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que o pedido está pronto."""

        return description, "Mensagem curta para a equipe"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} do cliente {context.customer_name} está pronto!

Gere uma mensagem CURTA e AMIGÁVEL (1-2 frases) para o cliente informando que o pedido está pronto para entrega."""

        return description, "Mensagem curta para o cliente"


class DeliveryStep(WorkflowStep):
    """Etapa 5: Entregador sai para entrega."""

    step_number = 5
    status = "delivering"
    agent_type = "delivery"
    agent_name = "Entregador"
    icon = "🚴"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""Você está saindo para entregar o pedido #{context.order_id}.
Cliente: {context.customer_name}
Total: {context.total}

Gere uma mensagem CURTA (1-2 frases) para a equipe informando que saiu para entrega."""

        return description, "Mensagem curta para a equipe"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} do cliente {context.customer_name} saiu para entrega!

Gere uma mensagem CURTA e AMIGÁVEL (1-2 frases) para o cliente informando que o pedido está a caminho."""

        return description, "Mensagem curta para o cliente"


class CompletionStep(WorkflowStep):
    """Etapa 6: Pedido entregue."""

    step_number = 6
    status = "delivered"
    agent_type = "delivery"
    agent_name = "Entregador"
    icon = "🎉"

    def get_restaurant_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} foi entregue com sucesso!
Cliente: {context.customer_name}
Total: {context.total}

Gere uma mensagem CURTA (1-2 frases) para a equipe confirmando a entrega."""

        return description, "Mensagem curta para a equipe"

    def get_customer_task(self, context: WorkflowContext) -> tuple[str, str]:
        description = f"""O pedido #{context.order_id} foi entregue para {context.customer_name}!

Gere uma mensagem CURTA, AMIGÁVEL e CALOROSA (1-2 frases) agradecendo o cliente e desejando bom apetite."""

        return description, "Mensagem de agradecimento para o cliente"


# Lista ordenada de todas as etapas
DEFAULT_WORKFLOW_STEPS: list[WorkflowStep] = [
    ReceptionStep(),
    ConfirmationStep(),
    PreparationStep(),
    ReadyStep(),
    DeliveryStep(),
    CompletionStep(),
]
