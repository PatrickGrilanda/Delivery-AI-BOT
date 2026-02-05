from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from core.models import Product
from orders.models import ActionLog, Order, OrderEvent, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_id = serializers.PrimaryKeyRelatedField(queryset=Product.objects.all(), source="product")
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_id", "product_name", "quantity", "unit_price"]
        read_only_fields = ["id", "unit_price", "product_name"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    restaurant_id = serializers.IntegerField(source='restaurant.id', read_only=True)
    restaurant_name = serializers.CharField(source='restaurant.name', read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "customer",
            "restaurant_id",
            "restaurant_name",
            "status",
            "total",
            "eta_minutes",
            "risk_level",
            "created_at",
            "updated_at",
            "items",
        ]
        read_only_fields = ["id", "total", "created_at", "updated_at", "eta_minutes", "risk_level", "restaurant_id", "restaurant_name"]

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        order = Order.objects.create(**validated_data)

        total = Decimal("0")
        for item_data in items_data:
            product = item_data["product"]
            quantity = item_data.get("quantity", 1)
            unit_price = product.price
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=unit_price,
            )
            total += unit_price * quantity

        order.total = total
        order.save(update_fields=["total"])
        return order


class OrderEventSerializer(serializers.ModelSerializer):
    order_id = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all(), source="order")

    class Meta:
        model = OrderEvent
        fields = ["id", "order_id", "event_type", "metadata", "created_at"]
        read_only_fields = ["id", "created_at"]


class ActionLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActionLog
        fields = ["id", "order", "action_type", "message", "created_at"]
        read_only_fields = ["id", "created_at"]
