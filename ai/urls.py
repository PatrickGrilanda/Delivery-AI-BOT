from django.urls import path

from ai.views import CrewRunView, DeliveryWorkflowView, StatusCheckView, WorkflowRunView
from ai.views_sse import event_stream

urlpatterns = [
    path("workflow/run", WorkflowRunView.as_view(), name="workflow-run"),
    path("crew/run", CrewRunView.as_view(), name="crew-run"),
    # Novos endpoints do workflow de delivery
    path("delivery/workflow", DeliveryWorkflowView.as_view(), name="delivery-workflow"),
    path("delivery/status-check", StatusCheckView.as_view(), name="delivery-status-check"),
    # SSE para notificações em tempo real
    path("delivery/events/<int:order_id>", event_stream, name="delivery-events"),
]
