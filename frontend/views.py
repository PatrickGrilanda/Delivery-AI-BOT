from django.conf import settings
from django.shortcuts import render


def _base_context():
    return {"public_base_url": settings.PUBLIC_BASE_URL}


def home(request):
    return render(request, "home.html", _base_context())


def signup(request):
    return render(request, "signup.html", _base_context())


def products(request):
    return render(request, "products.html", _base_context())


def cart(request):
    return render(request, "cart.html", _base_context())


def checkout(request):
    return render(request, "checkout.html", _base_context())


def tracking(request):
    return render(request, "tracking.html", _base_context())


def chat_page(request):
    return render(request, "chat.html", _base_context())


def backoffice_ai_page(request):
    return render(request, "backoffice_ai.html", _base_context())


def orders_page(request):
    return render(request, "orders.html", _base_context())


def pipeline_page(request):
    return render(request, "workflow_demo.html", _base_context())


def restaurants_page(request):
    return render(request, "restaurants.html", _base_context())


def restaurant_detail_page(request, slug):
    context = _base_context()
    context["restaurant_slug"] = slug
    return render(request, "restaurant_detail.html", context)
