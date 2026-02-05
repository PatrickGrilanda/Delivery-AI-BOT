from django.db import models

from core.models import Customer, Product


class OrderStatus(models.TextChoices):
    CREATED = "created", "Criado"
    RECEIVED = "received", "Recebido"
    CONFIRMED = "confirmed", "Confirmado"
    PREPARING = "preparing", "Em Preparo"
    READY = "ready", "Pronto"
    DELIVERING = "delivering", "A Caminho"
    DELIVERED = "delivered", "Entregue"


class DeliveryType(models.TextChoices):
    DELIVERY = "delivery", "Entrega"
    PICKUP = "retirada", "Retirada"


class Order(models.Model):
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.PROTECT,
        related_name="orders",
        null=True,
        blank=True
    )
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.CREATED)
    delivery_type = models.CharField(max_length=20, choices=DeliveryType.choices, default=DeliveryType.DELIVERY)
    address = models.TextField(blank=True, default="")
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    eta_minutes = models.PositiveIntegerField(null=True, blank=True)
    risk_level = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Order {self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self) -> str:
        return f"{self.quantity}x {self.product.name}"


class OrderEvent(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=50)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ActionLog(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="actions")
    action_type = models.CharField(max_length=50)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
