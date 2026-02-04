from django.shortcuts import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.flows.order_event_flow import OrderEventFlow
from ai.serializers import CrewRunSerializer, WorkflowRunSerializer
from orders.models import Order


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
    - Monitor de Tempo
    - Coordenador de Entregas
    - Comunicador

    POST /api/delivery/workflow
    {
        "order_id": 1
    }
    """

    def post(self, request):
        from ai.services.workflow_service import run_delivery_workflow

        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"error": "order_id e obrigatorio"}, status=400)

        order = get_object_or_404(Order, pk=order_id)
        result = run_delivery_workflow(order)

        return Response(result)


class StatusCheckView(APIView):
    """
    Executa verificacao rapida de status usando CrewAI.

    POST /api/delivery/status-check
    {
        "order_id": 1
    }
    """

    def post(self, request):
        from ai.services.workflow_service import run_quick_status_check

        order_id = request.data.get("order_id")
        if not order_id:
            return Response({"error": "order_id e obrigatorio"}, status=400)

        order = get_object_or_404(Order, pk=order_id)
        result = run_quick_status_check(order)

        return Response(result)


class CrewRunView(APIView):
    """Execute a CrewAI crew with the configured AI Gateway."""

    def post(self, request):
        from ai.crews.monitoring_crew import build_monitoring_crew
        from ai.llm_client import build_crewai_llm
        from backoffice.services import get_or_create_ai_config

        serializer = CrewRunSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        config = get_or_create_ai_config()

        try:
            llm = build_crewai_llm(model=config.flow_model)
            crew = build_monitoring_crew(llm)

            order_id = serializer.validated_data.get("order_id")
            inputs = {"order_id": order_id} if order_id else {}

            result = crew.kickoff(inputs=inputs)
            return Response({
                "status": "success",
                "result": str(result),
                "model": config.flow_model,
            })
        except Exception as e:
            return Response({
                "status": "error",
                "message": str(e),
            }, status=500)
