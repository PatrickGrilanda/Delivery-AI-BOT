"""
Protocols para provedores de configuração.
Permite injetar diferentes fontes de configuração.
"""
from typing import Protocol


class ConfigProviderProtocol(Protocol):
    """Interface para provedor de configurações."""

    def get_chat_model(self) -> str:
        """Retorna o modelo a ser usado no chat."""
        ...

    def get_flow_model(self) -> str:
        """Retorna o modelo a ser usado nos workflows."""
        ...

    def get_system_prompt(self) -> str:
        """Retorna o prompt do sistema para o chat."""
        ...
