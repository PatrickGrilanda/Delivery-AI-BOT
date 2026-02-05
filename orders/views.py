from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from ai.services import run_order_event_flow
from orders.models import ActionLog, Order, OrderEvent
from orders.serializers import OrderEventSerializer, OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by("-created_at")
    serializer_class = OrderSerializer


class OrderTrackingView(APIView):
    def get(self, request, order_id: int):
        order = get_object_or_404(Order, pk=order_id)
        events = OrderEvent.objects.filter(order=order).order_by("created_at")
        last_action = ActionLog.objects.filter(order=order).order_by("-created_at").first()
        data = {
            "order_id": order.id,
            "status": order.status,
            "eta_minutes": order.eta_minutes,
            "risk_level": order.risk_level,
            "last_ai_message": last_action.message if last_action else "",
            "events": [
                {
                    "event_type": event.event_type,
                    "metadata": event.metadata,
                    "created_at": event.created_at,
                }
                for event in events
            ],
        }
        return Response(data)


class OrderEventView(APIView):
    def post(self, request):
        serializer = OrderEventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = serializer.save()
        result = run_order_event_flow(event.order, event.event_type)
        return Response({"event_id": event.id, "flow_result": result})
