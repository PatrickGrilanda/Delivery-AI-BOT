from django.urls import path

from backoffice.views import AIConfigView

urlpatterns = [
    path("admin/ai-config", AIConfigView.as_view(), name="ai-config"),
]
