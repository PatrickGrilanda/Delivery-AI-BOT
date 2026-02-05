from django.db import models


class RestaurantCategory(models.Model):
    """Categoria de restaurante (Pizza, Japonês, Burger, etc.)"""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = "Restaurant Categories"

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    """Restaurante no marketplace."""
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        RestaurantCategory,
        on_delete=models.PROTECT,
        related_name="restaurants"
    )

    # Localização
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100, default="São Paulo")
    state = models.CharField(max_length=2, default="SP")

    # Configurações
    min_order_value = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    delivery_fee = models.DecimalField(
        max_digits=10, decimal_places=2, default=5.00
    )
    avg_delivery_time = models.IntegerField(default=45)

    # Métricas
    rating = models.DecimalField(
        max_digits=2, decimal_places=1, default=0
    )
    total_reviews = models.IntegerField(default=0)

    # Status
    is_active = models.BooleanField(default=True)
    is_open = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'name']

    def __str__(self):
        return self.name


class MenuCategory(models.Model):
    """Categoria do cardápio (Pizzas, Bebidas, Sobremesas)."""
    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="menu_categories"
    )
    name = models.CharField(max_length=100)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order', 'name']
        verbose_name_plural = "Menu Categories"

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"
