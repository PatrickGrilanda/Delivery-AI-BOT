from django.core.management.base import BaseCommand

from core.models import Customer, Product


class Command(BaseCommand):
    help = "Seed products and a demo customer"

    def handle(self, *args, **options):
        products = [
            # Pizzas
            ("Pizza Margherita", "Molho de tomate, mussarela e manjericão fresco", 39.90),
            ("Pizza Calabresa", "Calabresa fatiada, cebola e mussarela", 42.90),
            ("Pizza Quatro Queijos", "Mussarela, gorgonzola, parmesão e catupiry", 49.90),
            ("Pizza Portuguesa", "Presunto, ovos, cebola, azeitona e mussarela", 45.90),
            ("Pizza Frango Catupiry", "Frango desfiado com catupiry cremoso", 44.90),

            # Burgers
            ("Burger Artesanal", "Carne 180g, queijo cheddar, bacon e molho especial", 29.90),
            ("Burger Smash", "Dois smash burgers com queijo derretido", 34.90),
            ("Burger Vegano", "Hambúrguer de grão-de-bico com guacamole", 32.90),
            ("Burger Bacon BBQ", "Carne, bacon crocante, cebola crispy e molho BBQ", 36.90),
            ("Burger Duplo", "Duas carnes 150g, queijo, picles e cebola", 39.90),

            # Japonês
            ("Sushi Combo", "10 peças selecionadas pelo chef", 54.90),
            ("Sashimi Premium", "15 fatias de salmão fresco", 64.90),
            ("Hot Roll", "8 peças empanadas de salmão com cream cheese", 38.90),
            ("Temaki Salmão", "Cone de alga com salmão e arroz temperado", 28.90),
            ("Combinado Casal", "30 peças variadas para duas pessoas", 89.90),

            # Saudáveis
            ("Salada Fresh", "Mix de folhas, tomate, cenoura e molho especial", 24.90),
            ("Salada Caesar", "Alface romana, croutons, parmesão e frango grelhado", 32.90),
            ("Bowl Proteico", "Frango, quinoa, legumes grelhados e molho tahine", 38.90),
            ("Açaí 500ml", "Açaí cremoso com granola, banana e mel", 26.90),
            ("Wrap Integral", "Wrap de frango com cream cheese e rúcula", 28.90),

            # Sobremesas
            ("Sobremesa Choco", "Petit gateau de chocolate com sorvete", 22.90),
            ("Cheesecake NY", "Cheesecake clássico com calda de frutas vermelhas", 19.90),
            ("Brownie Especial", "Brownie quentinho com nozes e sorvete", 18.90),
            ("Pudim de Leite", "Pudim cremoso com calda de caramelo", 14.90),
            ("Tiramisu", "Camadas de mascarpone e café com cacau", 24.90),

            # Bebidas
            ("Refrigerante Lata", "Coca-Cola, Guaraná ou Sprite 350ml", 6.90),
            ("Suco Natural 500ml", "Laranja, limão, maracujá ou abacaxi", 12.90),
            ("Água Mineral", "Com ou sem gás 500ml", 4.90),
            ("Chá Gelado", "Pêssego, limão ou frutas vermelhas 500ml", 9.90),
            ("Milk Shake", "Chocolate, morango ou ovomaltine 400ml", 16.90),
        ]

        created_count = 0
        for name, desc, price in products:
            _, created = Product.objects.get_or_create(
                name=name,
                defaults={"short_description": desc, "price": price},
            )
            if created:
                created_count += 1

        Customer.objects.get_or_create(
            email="demo@delivery.ai",
            defaults={
                "name": "Cliente Demo",
                "phone": "(11) 99999-0000",
                "default_address": "Rua Demo, 123",
            },
        )

        self.stdout.write(self.style.SUCCESS(f"Seed concluido. {created_count} novos produtos criados."))
