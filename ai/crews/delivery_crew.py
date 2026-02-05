"""
DeliveryCrew - Crew para processamento de pedidos de delivery.

Usa o padrao @CrewBase do CrewAI com configuracao YAML.
Este crew processa cada etapa do workflow de delivery gerando
mensagens tanto para a equipe interna quanto para o cliente.

Referencia: https://docs.crewai.com/concepts/crews
"""
from __future__ import annotations

import yaml
from pathlib import Path
from typing import Any

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, task, crew


# Diretorio de configuracao
CONFIG_DIR = Path(__file__).parent.parent / "config"


def load_yaml(filename: str) -> dict:
    """Carrega arquivo YAML de configuracao."""
    filepath = CONFIG_DIR / filename
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@CrewBase
class DeliveryCrew:
    """
    Crew para processamento de pedidos de delivery.

    Utiliza configuracao YAML para definir agentes e tarefas,
    seguindo o padrao recomendado pelo CrewAI.

    Attributes:
        order_context: Dicionario com dados do pedido
        step: Etapa atual do workflow (1-6)
        llm: LLM a ser usado pelos agentes
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(self, order_context: dict, step: int = 1, llm: Any = None):
        """
        Inicializa o DeliveryCrew.

        Args:
            order_context: Dados do pedido (order_id, customer_name, items, total, address)
            step: Etapa do workflow (1=recepção, 2=confirmação, etc.)
            llm: LLM configurado para os agentes
        """
        self.order_context = order_context
        self.step = step
        self._llm = llm
        self._agents_config = load_yaml("agents.yaml")
        self._tasks_config = load_yaml("tasks.yaml")

    def _get_inputs(self) -> dict:
        """Retorna inputs formatados para as tasks."""
        delivery_type = self.order_context.get("delivery_type", "entrega")
        address = self.order_context.get("address", "")
        if delivery_type == "retirada":
            delivery_info = "RETIRADA NO LOCAL (cliente vai buscar, NAO mencione entrega ou endereco)"
        elif address:
            delivery_info = f"ENTREGA no endereco: {address}"
        else:
            delivery_info = "ENTREGA (endereco sera confirmado)"
        return {
            "order_id": self.order_context.get("order_id", "N/A"),
            "customer_name": self.order_context.get("customer_name", "Cliente"),
            "items": self.order_context.get("items", "itens do pedido"),
            "total": self.order_context.get("total", "R$ 0,00"),
            "delivery_info": delivery_info,
            "delivery_type": delivery_type,
        }

    # ========== AGENTES ==========

    @agent
    def receptionist(self) -> Agent:
        """Agente recepcionista para recepcao e confirmacao de pedidos."""
        config = self._agents_config["receptionist"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=self._llm,
            verbose=config.get("verbose", False),
        )

    @agent
    def kitchen_manager(self) -> Agent:
        """Agente gerente de cozinha para preparo e finalizacao."""
        config = self._agents_config["kitchen_manager"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=self._llm,
            verbose=config.get("verbose", False),
        )

    @agent
    def delivery_agent(self) -> Agent:
        """Agente entregador para entrega e finalizacao."""
        config = self._agents_config["delivery_agent"]
        return Agent(
            role=config["role"],
            goal=config["goal"],
            backstory=config["backstory"],
            llm=self._llm,
            verbose=config.get("verbose", False),
        )

    # ========== TAREFAS POR ETAPA ==========

    def _create_task(self, task_name: str, agent: Agent) -> Task:
        """Cria uma task a partir da configuracao YAML."""
        config = self._tasks_config[task_name]
        inputs = self._get_inputs()

        # Substitui variaveis na descricao
        description = config["description"].format(**inputs)
        expected_output = config["expected_output"]

        return Task(
            description=description,
            expected_output=expected_output,
            agent=agent,
        )

    # Etapa 1: Recepcao
    @task
    def reception_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante na recepcao."""
        return self._create_task("reception_restaurant_task", self.receptionist())

    @task
    def reception_customer_task(self) -> Task:
        """Task de notificacao do cliente na recepcao."""
        return self._create_task("reception_customer_task", self.receptionist())

    # Etapa 2: Confirmacao
    @task
    def confirmation_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante na confirmacao."""
        return self._create_task("confirmation_restaurant_task", self.receptionist())

    @task
    def confirmation_customer_task(self) -> Task:
        """Task de notificacao do cliente na confirmacao."""
        return self._create_task("confirmation_customer_task", self.receptionist())

    # Etapa 3: Preparo
    @task
    def preparation_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante no preparo."""
        return self._create_task("preparation_restaurant_task", self.kitchen_manager())

    @task
    def preparation_customer_task(self) -> Task:
        """Task de notificacao do cliente no preparo."""
        return self._create_task("preparation_customer_task", self.kitchen_manager())

    # Etapa 4: Pronto
    @task
    def ready_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante quando pronto."""
        return self._create_task("ready_restaurant_task", self.kitchen_manager())

    @task
    def ready_customer_task(self) -> Task:
        """Task de notificacao do cliente quando pronto."""
        return self._create_task("ready_customer_task", self.kitchen_manager())

    # Etapa 5: Em Entrega
    @task
    def delivering_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante na entrega."""
        return self._create_task("delivering_restaurant_task", self.delivery_agent())

    @task
    def delivering_customer_task(self) -> Task:
        """Task de notificacao do cliente na entrega."""
        return self._create_task("delivering_customer_task", self.delivery_agent())

    # Etapa 6: Entregue
    @task
    def delivered_restaurant_task(self) -> Task:
        """Task de notificacao do restaurante na entrega concluida."""
        return self._create_task("delivered_restaurant_task", self.delivery_agent())

    @task
    def delivered_customer_task(self) -> Task:
        """Task de notificacao do cliente na entrega concluida."""
        return self._create_task("delivered_customer_task", self.delivery_agent())

    # ========== CREWS POR ETAPA ==========

    def _get_step_tasks(self) -> tuple[list[Agent], list[Task]]:
        """Retorna agentes e tarefas para a etapa atual."""
        step_mapping = {
            1: (
                [self.receptionist()],
                [self.reception_restaurant_task(), self.reception_customer_task()]
            ),
            2: (
                [self.receptionist()],
                [self.confirmation_restaurant_task(), self.confirmation_customer_task()]
            ),
            3: (
                [self.kitchen_manager()],
                [self.preparation_restaurant_task(), self.preparation_customer_task()]
            ),
            4: (
                [self.kitchen_manager()],
                [self.ready_restaurant_task(), self.ready_customer_task()]
            ),
            5: (
                [self.delivery_agent()],
                [self.delivering_restaurant_task(), self.delivering_customer_task()]
            ),
            6: (
                [self.delivery_agent()],
                [self.delivered_restaurant_task(), self.delivered_customer_task()]
            ),
        }
        return step_mapping.get(self.step, ([], []))

    @crew
    def crew(self) -> Crew:
        """Cria o crew para a etapa atual."""
        agents, tasks = self._get_step_tasks()
        return Crew(
            agents=agents,
            tasks=tasks,
            process=Process.sequential,
            memory=False,  # Desabilitado - requer OPENAI_API_KEY para embeddings
            verbose=False,
        )

    def kickoff(self) -> dict:
        """Executa o crew e retorna os resultados."""
        result = self.crew().kickoff()

        # Extrair mensagens individuais (restaurant + customer)
        tasks_output = getattr(result, "tasks_output", [])
        restaurant_msg = str(tasks_output[0]) if len(tasks_output) > 0 else ""
        customer_msg = str(tasks_output[1]) if len(tasks_output) > 1 else str(result)

        return {
            "step": self.step,
            "result": str(result),
            "restaurant_message": restaurant_msg,
            "customer_message": customer_msg,
            "order_id": self.order_context.get("order_id"),
        }


class DeliveryCrewFactory:
    """
    Factory para criar crews de delivery.

    Encapsula a criacao de crews para cada etapa do workflow,
    facilitando o uso pelo service layer.
    """

    def __init__(self, llm: Any = None):
        """
        Inicializa a factory.

        Args:
            llm: LLM a ser usado pelos agentes
        """
        self._llm = llm

    def create_for_step(self, order_context: dict, step: int) -> DeliveryCrew:
        """
        Cria um crew para uma etapa especifica.

        Args:
            order_context: Dados do pedido
            step: Numero da etapa (1-6)

        Returns:
            DeliveryCrew configurado para a etapa
        """
        return DeliveryCrew(
            order_context=order_context,
            step=step,
            llm=self._llm,
        )

    def run_step(self, order_context: dict, step: int) -> dict:
        """
        Executa uma etapa do workflow.

        Args:
            order_context: Dados do pedido
            step: Numero da etapa (1-6)

        Returns:
            Resultado da execucao
        """
        crew = self.create_for_step(order_context, step)
        return crew.kickoff()
