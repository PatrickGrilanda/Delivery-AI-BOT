from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("", include("frontend.urls")),
    path("api/", include("core.urls")),
    path("api/", include("orders.urls")),
    path("api/restaurants/", include("restaurants.urls")),
    path("api/", include("ai.urls")),
    path("api/", include("chat.urls")),
    path("api/", include("backoffice.urls")),
    path("admin/", admin.site.urls),
]
