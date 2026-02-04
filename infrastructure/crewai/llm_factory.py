"""
Factory de LLM para CrewAI.
"""
from typing import Any
from domain.protocols import CrewAILLMFactoryProtocol


class CrewAILLMFactory:
    """Factory para criar LLMs compatíveis com CrewAI."""

    def create(self, model: str) -> Any:
        """Cria instância de LLM para uso com CrewAI."""
        from ai.llm_client import build_crewai_llm
        return build_crewai_llm(model=model)
