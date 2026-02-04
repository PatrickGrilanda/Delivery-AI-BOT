"""
Provedor de configuração usando Django/Backoffice.
"""
from domain.protocols import ConfigProviderProtocol


class DjangoConfigProvider:
    """Provedor de configuração usando modelos Django."""

    def __init__(self):
        self._config = None

    def _get_config(self):
        if self._config is None:
            from backoffice.services import get_or_create_ai_config
            self._config = get_or_create_ai_config()
        return self._config

    def get_chat_model(self) -> str:
        return self._get_config().chat_model

    def get_flow_model(self) -> str:
        return self._get_config().flow_model

    def get_system_prompt(self) -> str:
        return self._get_config().system_prompt

    def refresh(self) -> None:
        """Força recarregamento da configuração."""
        self._config = None
