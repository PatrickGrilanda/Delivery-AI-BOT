from django.urls import path

from frontend import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup", views.signup, name="signup"),
    path("products", views.products, name="products"),
    path("cart", views.cart, name="cart"),
    path("checkout", views.checkout, name="checkout"),
    path("tracking", views.tracking, name="tracking"),
    path("chat-ui", views.chat_page, name="chat-ui"),
    path("backoffice/ai", views.backoffice_ai_page, name="backoffice-ai"),
    path("pedidos", views.orders_page, name="pedidos"),
    path("pipeline", views.pipeline_page, name="pipeline"),
    path("restaurants", views.restaurants_page, name="restaurants"),
    path("restaurants/<slug:slug>", views.restaurant_detail_page, name="restaurant-detail"),
    # Redirect antigo para compatibilidade
    path("acompanhamento", views.pipeline_page, name="acompanhamento"),
]
