from django.db import migrations


def create_default_data(apps, schema_editor):
    RestaurantCategory = apps.get_model('restaurants', 'RestaurantCategory')
    Restaurant = apps.get_model('restaurants', 'Restaurant')
    MenuCategory = apps.get_model('restaurants', 'MenuCategory')
    Product = apps.get_model('core', 'Product')
    Order = apps.get_model('orders', 'Order')

    # Criar categoria padrão
    category, _ = RestaurantCategory.objects.get_or_create(
        slug='variado',
        defaults={
            'name': 'Variado',
            'icon': '🍽️',
            'order': 0
        }
    )

    # Criar restaurante padrão (o original do sistema)
    restaurant, _ = Restaurant.objects.get_or_create(
        slug='delivery-ai',
        defaults={
            'name': 'Delivery AI',
            'description': 'Restaurante original do sistema com cardápio variado',
            'category': category,
            'address': 'Rua Principal, 100 - Centro',
            'city': 'São Paulo',
            'state': 'SP',
            'min_order_value': 20.00,
            'delivery_fee': 5.00,
            'avg_delivery_time': 45,
            'rating': 4.5,
        }
    )

    # Criar categoria de menu padrão
    menu_cat, _ = MenuCategory.objects.get_or_create(
        restaurant=restaurant,
        name='Cardápio',
        defaults={'order': 0}
    )

    # Migrar produtos existentes
    Product.objects.filter(restaurant__isnull=True).update(
        restaurant=restaurant,
        menu_category=menu_cat
    )

    # Migrar pedidos existentes
    Order.objects.filter(restaurant__isnull=True).update(
        restaurant=restaurant
    )


def reverse_migration(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('restaurants', '0001_initial'),
        ('core', '0002_product_menu_category_product_restaurant'),
        ('orders', '0003_order_restaurant'),
    ]

    operations = [
        migrations.RunPython(create_default_data, reverse_migration),
    ]
