"""
Serviço de chat - Modulo de compatibilidade.

DEPRECATED: Este modulo existe apenas para compatibilidade.
Use domain.chat.service.ChatService via container.

Exemplo:
    from container import get_container
    container = get_container()
    chat_service = container.chat_service()
    result = chat_service.process_message(message, history)
"""
from domain.chat.service import ChatService, ChatResponse

# Re-exportar para compatibilidade
__all__ = ["ChatService", "ChatResponse", "process_chat_message"]


def process_chat_message(message: str, history: list = None) -> dict:
    """
    DEPRECATED: Use container.chat_service().process_message() ao inves.
    
    Esta funcao existe apenas para compatibilidade com codigo legado.
    """
    from container import get_container
    
    container = get_container()
    chat_service = container.chat_service()
    
    result = chat_service.process_message(message, history or [])
    
    return {
        "response": result.message,
        "order_id": result.order_id,
    }
