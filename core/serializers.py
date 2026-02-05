from rest_framework import serializers

from core.models import Customer, Product


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ["id", "name", "email", "phone", "default_address", "created_at"]
        read_only_fields = ["id", "created_at"]


class ProductSerializer(serializers.ModelSerializer):
    restaurant_id = serializers.IntegerField(source='restaurant.id', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)

    class Meta:
        model = Product
        fields = [
            "id", "name", "short_description", "price",
            "is_available", "restaurant_id", "restaurant_name", "created_at"
        ]
        read_only_fields = ["id", "created_at", "restaurant_id", "restaurant_name"]
