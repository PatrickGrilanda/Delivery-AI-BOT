"""
Views da API de IA.
"""
import logging
from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.flows.order_event_flow import OrderEventFlow
from ai.serializers import CrewRunSerializer, WorkflowRunSerializer
from orders.models import Order
from container import get_container

logger = logging.getLogger(__name__)


class WorkflowRunView(APIView):
    """Executa o flow simples de evento (sem LLM)."""

    def post(self, request):
        serializer = WorkflowRunSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = get_object_or_404(Order, pk=serializer.validated_data["order_id"])
        flow = OrderEventFlow(order_id=order.id, event_type=serializer.validated_data["event_type"])
        result = flow.run()
        return Response(result.__dict__)


class DeliveryWorkflowView(APIView):
    """
    Executa o workflow COMPLETO de delivery usando CrewAI.

    Este endpoint aciona todos os agentes:
    - Recepcionista
    - Gerente de Cozinha
    - Entregador

    POST /api/delivery/workflow
    {
        "order_id": 1
    }
    """

    def post(self, request):
        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"error": "order_id é obrigatório"}, status=400)

        order = get_object_or_404(Order, pk=order_id)

        try:
            container = get_container()
            workflow_service = container.workflow_service()

            result = workflow_service.run(order)

            return Response({
                "status": result.status,
                "order_id": result.order_id,
                "final_message": result.final_message,
                "model_used": result.model_used,
                "error": result.error,
            })

        except Exception as e:
            logger.exception(f"Erro no workflow: {e}")
            return Response({
                "status": "error",
                "order_id": order_id,
                "error": str(e),
            }, status=500)


class StatusCheckView(APIView):
    """
    Executa verificação rápida de status usando CrewAI.

    POST /api/delivery/status-check
    {
        "order_id": 1
    }
    """

    def post(self, request):
        from ai.services.workflow_service import run_quick_status_check

        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"error": "order_id é obrigatório"}, status=400)

        order = get_object_or_404(Order, pk=order_id)
        result = run_quick_status_check(order)

        return Response(result)


class CrewRunView(APIView):
    """Execute a CrewAI crew with the configured AI Gateway."""

    def post(self, request):
        from ai.crews.monitoring_crew import build_monitoring_crew

        serializer = CrewRunSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            container = get_container()
            config = container.config_provider()
            llm_factory = container.llm_factory()

            llm = llm_factory.create(config.get_flow_model())
            crew = build_monitoring_crew(llm)

            order_id = serializer.validated_data.get("order_id")
            inputs = {"order_id": order_id} if order_id else {}

            result = crew.kickoff(inputs=inputs)
            return Response({
                "status": "success",
                "result": str(result),
                "model": config.get_flow_model(),
            })

        except Exception as e:
            logger.exception(f"Erro no crew: {e}")
            return Response({
                "status": "error",
                "message": str(e),
            }, status=500)
