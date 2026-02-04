"""
Django signals para iniciar o workflow automaticamente quando um pedido é criado.
"""
import threading
import time
import traceback
from django.db.models.signals import post_save
from django.dispatch import receiver

from orders.models import Order


def start_workflow_async(order_id: int):
    """Inicia o workflow em uma thread separada."""
    try:
        from ai.services.workflow_service import run_delivery_workflow
        from orders.models import Order

        order = Order.objects.get(pk=order_id)
        print(f"[Signal] Iniciando workflow para pedido #{order_id}")
        run_delivery_workflow(order)
        print(f"[Signal] Workflow concluído para pedido #{order_id}")
    except Order.DoesNotExist:
        print(f"[Signal] Pedido #{order_id} não encontrado")
    except Exception as e:
        # Log do erro mas não quebra o sistema
        print(f"[Signal] Erro ao processar pedido #{order_id}: {type(e).__name__}: {e}")
        traceback.print_exc()


def delayed_workflow_start(order_id: int):
    """Aguarda um pouco e inicia o workflow."""
    try:
        time.sleep(2)  # Aguarda commit do banco
        start_workflow_async(order_id)
    except Exception as e:
        print(f"[Signal] Erro em delayed_workflow_start: {e}")


@receiver(post_save, sender=Order)
def auto_start_workflow(sender, instance, created, **kwargs):
    """
    Inicia o workflow automaticamente quando um novo pedido é criado.
    Roda em background para não bloquear a resposta da API.
    """
    if created and instance.status == "created":
        print(f"[Signal] Novo pedido #{instance.id} detectado, agendando workflow...")
        try:
            thread = threading.Thread(
                target=delayed_workflow_start,
                args=(instance.id,),
                name=f"workflow-{instance.id}"
            )
            thread.daemon = True
            thread.start()
        except Exception as e:
            print(f"[Signal] Erro ao iniciar thread: {e}")
