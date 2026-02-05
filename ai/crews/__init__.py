"""
Crews do CrewAI Delivery Assistant.

Crews disponíveis:
- DeliveryCrew: Processamento de pedidos de delivery
- ChatCrew: Atendimento ao cliente via chat
- DeliveryCrewFactory: Factory para criar DeliveryCrews
- ChatCrewFactory: Factory para criar ChatCrews
"""
from ai.crews.delivery_crew import DeliveryCrew, DeliveryCrewFactory
from ai.crews.chat_crew import ChatCrew, ChatCrewFactory

__all__ = [
    "DeliveryCrew",
    "DeliveryCrewFactory",
    "ChatCrew",
    "ChatCrewFactory",
]
