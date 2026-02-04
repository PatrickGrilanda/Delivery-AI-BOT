from rest_framework.routers import DefaultRouter

from core.views import CustomerViewSet, ProductViewSet

router = DefaultRouter(trailing_slash=False)
router.register(r"customers", CustomerViewSet, basename="customer")
router.register(r"products", ProductViewSet, basename="product")

urlpatterns = router.urls
