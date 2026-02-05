from rest_framework import serializers
from .models import RestaurantCategory, Restaurant, MenuCategory


class RestaurantCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantCategory
        fields = ['id', 'name', 'slug', 'icon']


class MenuCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuCategory
        fields = ['id', 'name', 'order']


class RestaurantListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_icon = serializers.CharField(source='category.icon', read_only=True)

    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'slug', 'description',
            'category_name', 'category_icon',
            'delivery_fee', 'avg_delivery_time',
            'min_order_value', 'rating', 'total_reviews',
            'is_open'
        ]


class RestaurantDetailSerializer(serializers.ModelSerializer):
    category = RestaurantCategorySerializer(read_only=True)
    menu_categories = MenuCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Restaurant
        fields = [
            'id', 'name', 'slug', 'description', 'category',
            'address', 'city', 'state',
            'min_order_value', 'delivery_fee', 'avg_delivery_time',
            'rating', 'total_reviews', 'is_open',
            'menu_categories', 'created_at'
        ]
