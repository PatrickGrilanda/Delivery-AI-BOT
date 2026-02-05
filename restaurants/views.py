from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import RestaurantCategory, Restaurant
from .serializers import (
    RestaurantCategorySerializer,
    RestaurantListSerializer,
    RestaurantDetailSerializer,
)
from core.serializers import ProductSerializer


class RestaurantCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RestaurantCategory.objects.filter(is_active=True)
    serializer_class = RestaurantCategorySerializer


class RestaurantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Restaurant.objects.filter(is_active=True)
    serializer_class = RestaurantListSerializer
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return RestaurantDetailSerializer
        return RestaurantListSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__slug=category)
        return queryset

    @action(detail=True, methods=['get'])
    def menu(self, request, slug=None):
        """Retorna cardápio completo do restaurante."""
        restaurant = self.get_object()
        products = restaurant.products.filter(is_available=True)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)
