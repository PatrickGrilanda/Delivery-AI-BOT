from django.urls import path
from rest_framework.routers import DefaultRouter

from orders.views import OrderEventView, OrderTrackingView, OrderViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r"orders", OrderViewSet, basename="order")

urlpatterns = [
    path("orders/<int:order_id>/tracking", OrderTrackingView.as_view(), name="order-tracking"),
    path("events/order", OrderEventView.as_view(), name="order-event"),
]

urlpatterns += router.urls
