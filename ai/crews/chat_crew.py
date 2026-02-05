"""
ChatCrew - Crew para atendimento ao cliente via chat.

Usa o padrao @CrewBase do CrewAI com Memory e Knowledge Sources.
Este crew processa mensagens de clientes e gera respostas
contextualizadas usando base de conhecimento.

Referencia: https://docs.crewai.com/concepts/knowledge
"""
from __future__ import annotations

import yaml
from pathlib import Path
from typing import Any

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, task, crew

try:
    from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource
    HAS_KNOWLEDGE = True
except ImportError:
    HAS_KNOWLEDGE = False
    TextFileKnowledgeSource = None


# Diretorios
CONFIG_DIR = Path(__file__).parent.parent / "config"
KNOWLEDGE_DIR = CONFIG_DIR / "knowledge"


def load_yaml(filename: str) -> dict:
    """Carrega arquivo YAML de configuracao."""
    filepath = CONFIG_DIR / filename
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_knowledge_sources() -> list:
    """Carrega fontes de conhecimento se disponiveis."""
    if not HAS_KNOWLEDGE:
        return []

    sources = []
    knowledge_files = [
        "cardapio.md",
        "politicas.md",
        "faq.md",
    ]

    for filename in knowledge_files:
        filepath = KNOWLEDGE_DIR / filename
        if filepath.exists():
            try:
                source = TextFileKnowledgeSource(
                    file_paths=[str(filepath)]
                )
                sources.append(source)
            except Exception:
                pass

    return sources


@CrewBase
class ChatCrew:
    """
    Crew para processamento de mensagens do chat.

    Utiliza Memory para lembrar conversas anteriores e
    Knowledge Sources para responder com base no cardapio e politicas.

    Attributes:
        message: Mensagem do cliente
        customer_name: Nome do cliente (se conhecido)
        context: Contexto adicional (historico, etc.)
        llm: LLM a ser usado pelo agente
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def __init__(
        self,
        message: str,
        customer_name: str = "Cliente",
        context: dict | None = None,
        llm: Any = None,
    ):
        """
        Inicializa o ChatCrew.

        Args:
            message: Mensagem do cliente para processar
            customer_name: Nome do cliente
            context: Contexto adicional (menu_items, order_info, etc.)
            llm: LLM configurado para o agente
        """
        self.message = message
        self.customer_name = customer_name
        self.context = context or {}
        self._llm = llm
        self._agents_config = load_yaml("agents.yaml")
        self._tasks_config = load_yaml("tasks.yaml")
        self._knowledge_sources = load_knowledge_sources()

    def _get_inputs(self) -> dict:
        """Retorna inputs formatados para as tasks."""
        return {
            "customer_name": self.customer_name,
            "message": self.message,
            "menu_items": self.context.get("menu_items", ""),
            "order_id": self.context.get("order_id", ""),
            "status": self.context.get("status", ""),
            "items": self.context.get("items", ""),
            "total": self.context.get("total", ""),
        }

    # ========== AGENTE ==========

    @agent
    def chat_assistant(self) -> Agent:
        """Agente assistente de chat com knowledge sources."""
        config = self._agents_config["chat_assistant"]

        agent_kwargs = {
            "role": config["role"],
            "goal": config["goal"],
            "backstory": config["backstory"],
            "llm": self._llm,
            "verbose": config.get("verbose", False),
        }

        # Adicionar knowledge sources se disponiveis
        if self._knowledge_sources:
            agent_kwargs["knowledge_sources"] = self._knowledge_sources

        return Agent(**agent_kwargs)

    # ========== TAREFAS ==========

    @task
    def process_message_task(self) -> Task:
        """Task principal de processamento de mensagem."""
        inputs = self._get_inputs()

        description = f"""
        Voce recebeu uma mensagem do cliente {self.customer_name}:

        "{self.message}"

        Responda de forma amigavel e util.
        Use o conhecimento do cardapio e politicas para responder.
        Seja conciso mas completo.
        """

        return Task(
            description=description,
            expected_output="Resposta amigavel e util para o cliente",
            agent=self.chat_assistant(),
        )

    # ========== CREW ==========

    @crew
    def crew(self) -> Crew:
        """Cria o crew de chat com memory ativada."""
        return Crew(
            agents=[self.chat_assistant()],
            tasks=[self.process_message_task()],
            process=Process.sequential,
            memory=True,
            verbose=False,
        )

    def kickoff(self) -> str:
        """Executa o crew e retorna a resposta."""
        result = self.crew().kickoff()
        return str(result)


class ChatCrewFactory:
    """
    Factory para criar crews de chat.

    Encapsula a criacao de crews de chat,
    facilitando o uso pelo service layer.
    """

    def __init__(self, llm: Any = None):
        """
        Inicializa a factory.

        Args:
            llm: LLM a ser usado pelo agente
        """
        self._llm = llm

    def create(
        self,
        message: str,
        customer_name: str = "Cliente",
        context: dict | None = None,
    ) -> ChatCrew:
        """
        Cria um crew de chat.

        Args:
            message: Mensagem do cliente
            customer_name: Nome do cliente
            context: Contexto adicional

        Returns:
            ChatCrew configurado
        """
        return ChatCrew(
            message=message,
            customer_name=customer_name,
            context=context,
            llm=self._llm,
        )

    def process_message(
        self,
        message: str,
        customer_name: str = "Cliente",
        context: dict | None = None,
    ) -> str:
        """
        Processa uma mensagem e retorna a resposta.

        Args:
            message: Mensagem do cliente
            customer_name: Nome do cliente
            context: Contexto adicional

        Returns:
            Resposta gerada pelo agente
        """
        crew = self.create(message, customer_name, context)
        return crew.kickoff()
