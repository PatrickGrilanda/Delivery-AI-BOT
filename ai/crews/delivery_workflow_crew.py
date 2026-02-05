"""
DEPRECATED: Este módulo foi substituído por delivery_crew.py

Use ai.crews.DeliveryCrew ou ai.crews.DeliveryCrewFactory ao invés.

Exemplo:
    from ai.crews import DeliveryCrewFactory
    
    factory = DeliveryCrewFactory(llm=llm)
    result = factory.run_step(order_context, step=1)

Este arquivo é mantido apenas para compatibilidade com código legado.
Será removido em versões futuras.
"""
from __future__ import annotations

import warnings
from crewai import Agent, Crew, Task
from crewai.process import Process

warnings.warn(
    "delivery_workflow_crew está deprecated. Use delivery_crew.DeliveryCrew.",
    DeprecationWarning,
    stacklevel=2,
)


def build_delivery_workflow_crew(llm, order_context: dict):
    """
    DEPRECATED: Use DeliveryCrew ou DeliveryCrewFactory.
    
    Esta função é mantida apenas para compatibilidade.
    """
    warnings.warn(
        "build_delivery_workflow_crew está deprecated. Use DeliveryCrewFactory.",
        DeprecationWarning,
        stacklevel=2,
    )
    
    # Importar novo crew
    from ai.crews.delivery_crew import DeliveryCrewFactory
    
    factory = DeliveryCrewFactory(llm=llm)
    
    # Criar um crew composto para todas as etapas (comportamento legado)
    receptionist = Agent(
        role="Recepcionista", goal="Receber pedidos", backstory="Recepcionista experiente.",
        llm=llm, verbose=False,
    )
    
    task = Task(
        description=f"Processe o pedido {order_context}. Gere uma mensagem final.",
        expected_output="Mensagem para o cliente",
        agent=receptionist,
    )
    
    return Crew(agents=[receptionist], tasks=[task], process=Process.sequential, verbose=False)
