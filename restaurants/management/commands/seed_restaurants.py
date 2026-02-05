from django.core.management.base import BaseCommand
from restaurants.models import RestaurantCategory, Restaurant, MenuCategory
from core.models import Product


class Command(BaseCommand):
    help = 'Popula o banco com restaurantes e produtos de exemplo'

    def handle(self, *args, **options):
        # Categorias de restaurantes
        categories_data = [
            ('pizza', 'Pizzaria', '🍕', 1),
            ('burger', 'Hamburgueria', '🍔', 2),
            ('japonesa', 'Japonesa', '🍣', 3),
            ('brasileira', 'Brasileira', '🍛', 4),
            ('saudavel', 'Saudável', '🥗', 5),
            ('bebidas', 'Bebidas', '🍺', 6),
            ('acai', 'Açaí', '🫐', 7),
            ('doces', 'Doces & Sobremesas', '🍰', 8),
        ]

        for slug, name, icon, order in categories_data:
            RestaurantCategory.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon, 'order': order}
            )
        self.stdout.write(self.style.SUCCESS(f'{len(categories_data)} categorias criadas/verificadas'))

        # Restaurantes com seus produtos
        restaurants_config = [
            {
                'restaurant': {
                    'name': 'Pizza da Nonna',
                    'slug': 'pizza-da-nonna',
                    'category_slug': 'pizza',
                    'description': 'Pizzas artesanais com receitas tradicionais italianas',
                    'address': 'Rua das Flores, 123 - Jardim Europa',
                    'delivery_fee': 6.00,
                    'avg_delivery_time': 40,
                    'min_order_value': 35.00,
                    'rating': 4.7,
                    'total_reviews': 234,
                },
                'menu_categories': ['Pizzas Tradicionais', 'Pizzas Especiais', 'Bebidas', 'Sobremesas'],
                'products': [
                    ('Pizzas Tradicionais', 'Pizza Margherita', 'Molho de tomate, mussarela e manjericão fresco', 39.90),
                    ('Pizzas Tradicionais', 'Pizza Calabresa', 'Calabresa fatiada, cebola e mussarela', 42.90),
                    ('Pizzas Tradicionais', 'Pizza Portuguesa', 'Presunto, ovos, cebola, azeitona e mussarela', 45.90),
                    ('Pizzas Tradicionais', 'Pizza Quatro Queijos', 'Mussarela, gorgonzola, parmesão e catupiry', 49.90),
                    ('Pizzas Especiais', 'Pizza Pepperoni', 'Pepperoni importado com mussarela especial', 52.90),
                    ('Pizzas Especiais', 'Pizza Frango Catupiry', 'Frango desfiado com catupiry cremoso', 47.90),
                    ('Pizzas Especiais', 'Pizza Napolitana', 'Tomate, mussarela de búfala, anchova e alcaparras', 54.90),
                    ('Pizzas Especiais', 'Pizza Vegetariana', 'Abobrinha, berinjela, tomate seco e rúcula', 46.90),
                    ('Bebidas', 'Refrigerante Lata', 'Coca-Cola, Guaraná ou Sprite 350ml', 6.90),
                    ('Bebidas', 'Suco Natural 500ml', 'Laranja, limão ou maracujá', 12.90),
                    ('Bebidas', 'Água Mineral', 'Com ou sem gás 500ml', 4.90),
                    ('Sobremesas', 'Petit Gateau', 'Bolinho de chocolate com sorvete de creme', 24.90),
                    ('Sobremesas', 'Tiramisu', 'Tradicional italiano com mascarpone', 22.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Burger House',
                    'slug': 'burger-house',
                    'category_slug': 'burger',
                    'description': 'Hambúrgueres premium com blend especial de carnes nobres',
                    'address': 'Av. Paulista, 1000 - Bela Vista',
                    'delivery_fee': 5.00,
                    'avg_delivery_time': 35,
                    'min_order_value': 25.00,
                    'rating': 4.5,
                    'total_reviews': 189,
                },
                'menu_categories': ['Burgers Clássicos', 'Burgers Especiais', 'Acompanhamentos', 'Bebidas', 'Sobremesas'],
                'products': [
                    ('Burgers Clássicos', 'Classic Burger', 'Pão brioche, 180g de blend, queijo cheddar, alface e tomate', 29.90),
                    ('Burgers Clássicos', 'Cheese Burger', 'Pão brioche, 180g de blend, duplo cheddar derretido', 32.90),
                    ('Burgers Clássicos', 'Bacon Burger', 'Pão brioche, 180g de blend, bacon crocante e cheddar', 34.90),
                    ('Burgers Especiais', 'Smash Burger', 'Dois smash burgers com queijo derretido e molho especial', 36.90),
                    ('Burgers Especiais', 'BBQ Burger', 'Blend 200g, bacon, cebola crispy e molho BBQ da casa', 38.90),
                    ('Burgers Especiais', 'Truffle Burger', 'Blend wagyu, queijo brie e maionese trufada', 49.90),
                    ('Burgers Especiais', 'Veggie Burger', 'Hambúrguer de grão-de-bico com guacamole', 32.90),
                    ('Acompanhamentos', 'Batata Frita', 'Porção de batatas fritas crocantes', 18.90),
                    ('Acompanhamentos', 'Onion Rings', 'Anéis de cebola empanados', 22.90),
                    ('Acompanhamentos', 'Batata com Cheddar', 'Batatas fritas com cheddar e bacon', 26.90),
                    ('Bebidas', 'Milk Shake Chocolate', 'Cremoso milk shake de chocolate 400ml', 18.90),
                    ('Bebidas', 'Milk Shake Ovomaltine', 'Milk shake com ovomaltine crocante 400ml', 19.90),
                    ('Bebidas', 'Refrigerante Lata', 'Diversas opções 350ml', 6.90),
                    ('Sobremesas', 'Brownie com Sorvete', 'Brownie quentinho com sorvete de creme', 19.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Sushi Master',
                    'slug': 'sushi-master',
                    'category_slug': 'japonesa',
                    'description': 'Culinária japonesa autêntica com ingredientes frescos',
                    'address': 'Rua Liberdade, 500 - Liberdade',
                    'delivery_fee': 8.00,
                    'avg_delivery_time': 50,
                    'min_order_value': 50.00,
                    'rating': 4.8,
                    'total_reviews': 312,
                },
                'menu_categories': ['Sushis & Sashimis', 'Combinados', 'Hot Rolls', 'Temakis', 'Pratos Quentes', 'Bebidas'],
                'products': [
                    ('Sushis & Sashimis', 'Sashimi de Salmão', '10 fatias de salmão fresco', 45.90),
                    ('Sushis & Sashimis', 'Sashimi de Atum', '10 fatias de atum premium', 52.90),
                    ('Sushis & Sashimis', 'Nigiri Variado', '8 peças de nigiri sortidas', 38.90),
                    ('Sushis & Sashimis', 'Sushi Especial', '10 peças com cream cheese e cebolinha', 42.90),
                    ('Combinados', 'Combo Individual', '15 peças variadas', 54.90),
                    ('Combinados', 'Combo Casal', '30 peças variadas para 2 pessoas', 99.90),
                    ('Combinados', 'Combo Família', '50 peças variadas para 4 pessoas', 159.90),
                    ('Hot Rolls', 'Hot Roll Salmão', '8 peças empanadas de salmão com cream cheese', 38.90),
                    ('Hot Rolls', 'Hot Roll Camarão', '8 peças empanadas de camarão', 44.90),
                    ('Hot Rolls', 'Hot Roll Filadélfia', '8 peças com salmão e cream cheese', 36.90),
                    ('Temakis', 'Temaki Salmão', 'Cone de alga com salmão e arroz temperado', 28.90),
                    ('Temakis', 'Temaki Atum', 'Cone de alga com atum fresco', 32.90),
                    ('Temakis', 'Temaki Skin', 'Cone com pele de salmão crocante', 26.90),
                    ('Pratos Quentes', 'Yakisoba Tradicional', 'Macarrão com legumes e frango', 42.90),
                    ('Pratos Quentes', 'Missoshiru', 'Sopa tradicional japonesa', 14.90),
                    ('Bebidas', 'Chá Gelado', 'Chá verde ou de pêssego 500ml', 9.90),
                    ('Bebidas', 'Refrigerante', 'Diversas opções 350ml', 6.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Sabor Brasileiro',
                    'slug': 'sabor-brasileiro',
                    'category_slug': 'brasileira',
                    'description': 'Comida caseira brasileira com aquele tempero de vó',
                    'address': 'Rua Augusta, 200 - Consolação',
                    'delivery_fee': 4.00,
                    'avg_delivery_time': 30,
                    'min_order_value': 20.00,
                    'rating': 4.4,
                    'total_reviews': 156,
                },
                'menu_categories': ['Pratos Executivos', 'Porções', 'Sobremesas', 'Bebidas'],
                'products': [
                    ('Pratos Executivos', 'Feijoada Completa', 'Feijoada com arroz, couve, farofa e laranja', 45.90),
                    ('Pratos Executivos', 'Picanha Grelhada', 'Picanha com arroz, feijão, farofa e vinagrete', 52.90),
                    ('Pratos Executivos', 'Frango à Parmegiana', 'Filé de frango empanado com molho e queijo gratinado', 38.90),
                    ('Pratos Executivos', 'Bife Acebolado', 'Bife grelhado com cebolas douradas, arroz e feijão', 36.90),
                    ('Pratos Executivos', 'Peixe Grelhado', 'Filé de tilápia com legumes e arroz', 42.90),
                    ('Pratos Executivos', 'Escondidinho de Carne Seca', 'Carne seca desfiada com purê de mandioca gratinado', 39.90),
                    ('Porções', 'Porção de Mandioca Frita', 'Mandioca frita crocante com molho especial', 24.90),
                    ('Porções', 'Porção de Calabresa Acebolada', 'Calabresa fatiada com cebolas', 32.90),
                    ('Porções', 'Torresmo', 'Torresmo crocante de porco', 28.90),
                    ('Sobremesas', 'Pudim de Leite', 'Pudim cremoso com calda de caramelo', 14.90),
                    ('Sobremesas', 'Brigadeiro de Colher', 'Brigadeiro gourmet no potinho', 12.90),
                    ('Sobremesas', 'Romeu e Julieta', 'Goiabada com queijo minas', 16.90),
                    ('Bebidas', 'Suco Natural', 'Laranja, limão, maracujá ou abacaxi 500ml', 12.90),
                    ('Bebidas', 'Guaraná Antarctica 600ml', 'Refrigerante brasileiro', 8.90),
                    ('Bebidas', 'Água de Coco', 'Água de coco natural 300ml', 7.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Vita Salads',
                    'slug': 'vita-salads',
                    'category_slug': 'saudavel',
                    'description': 'Saladas, bowls e opções saudáveis para o seu dia',
                    'address': 'Rua Oscar Freire, 800 - Pinheiros',
                    'delivery_fee': 7.00,
                    'avg_delivery_time': 25,
                    'min_order_value': 30.00,
                    'rating': 4.6,
                    'total_reviews': 98,
                },
                'menu_categories': ['Saladas', 'Bowls', 'Wraps', 'Sucos Detox', 'Sobremesas Fit'],
                'products': [
                    ('Saladas', 'Salada Caesar', 'Alface romana, croutons, parmesão e frango grelhado', 32.90),
                    ('Saladas', 'Salada Caprese', 'Tomate, mussarela de búfala e manjericão', 34.90),
                    ('Saladas', 'Salada Tropical', 'Mix de folhas com manga, abacate e frango', 36.90),
                    ('Saladas', 'Salada Grega', 'Pepino, tomate, azeitonas e queijo feta', 30.90),
                    ('Bowls', 'Bowl Proteico', 'Quinoa, frango, legumes grelhados e molho tahine', 38.90),
                    ('Bowls', 'Bowl Vegano', 'Arroz integral, grão-de-bico, legumes e guacamole', 36.90),
                    ('Bowls', 'Bowl Salmão', 'Arroz japonês, salmão, pepino, manga e gergelim', 48.90),
                    ('Bowls', 'Açaí Bowl', 'Açaí com granola, banana e mel', 26.90),
                    ('Wraps', 'Wrap de Frango', 'Tortilha integral com frango, cream cheese e rúcula', 28.90),
                    ('Wraps', 'Wrap Vegetariano', 'Tortilha com hummus, legumes grelhados e queijo', 26.90),
                    ('Sucos Detox', 'Suco Verde', 'Couve, limão, gengibre e maçã', 14.90),
                    ('Sucos Detox', 'Suco Energizante', 'Laranja, cenoura e beterraba', 14.90),
                    ('Sucos Detox', 'Suco Tropical', 'Abacaxi, hortelã e gengibre', 14.90),
                    ('Sobremesas Fit', 'Mousse de Maracujá Fit', 'Mousse sem açúcar com cobertura de frutas', 16.90),
                    ('Sobremesas Fit', 'Brownie Fit', 'Brownie de batata doce com cacau', 14.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Açaí do Parque',
                    'slug': 'acai-do-parque',
                    'category_slug': 'acai',
                    'description': 'O melhor açaí da cidade com frutas frescas e muito sabor',
                    'address': 'Av. Ibirapuera, 1500 - Moema',
                    'delivery_fee': 5.00,
                    'avg_delivery_time': 20,
                    'min_order_value': 25.00,
                    'rating': 4.9,
                    'total_reviews': 445,
                },
                'menu_categories': ['Açaí no Copo', 'Açaí na Tigela', 'Cremes', 'Adicionais'],
                'products': [
                    ('Açaí no Copo', 'Açaí Puro 300ml', 'Açaí cremoso batido na hora', 14.90),
                    ('Açaí no Copo', 'Açaí Puro 500ml', 'Açaí cremoso batido na hora', 19.90),
                    ('Açaí no Copo', 'Açaí Puro 700ml', 'Açaí cremoso batido na hora', 24.90),
                    ('Açaí na Tigela', 'Tigela Tradicional', 'Açaí com granola, banana e mel', 22.90),
                    ('Açaí na Tigela', 'Tigela Tropical', 'Açaí com morango, kiwi, manga e granola', 28.90),
                    ('Açaí na Tigela', 'Tigela Proteica', 'Açaí com whey protein, banana e pasta de amendoim', 32.90),
                    ('Açaí na Tigela', 'Tigela Nutella', 'Açaí com Nutella, morango e granola', 34.90),
                    ('Cremes', 'Creme de Cupuaçu 300ml', 'Cupuaçu cremoso', 16.90),
                    ('Cremes', 'Creme de Pitaya 300ml', 'Pitaya rosa cremosa', 18.90),
                    ('Cremes', 'Mix Açaí e Cupuaçu', 'Blend dos dois sabores', 19.90),
                    ('Adicionais', 'Granola Extra', 'Porção extra de granola crocante', 4.00),
                    ('Adicionais', 'Leite em Pó', 'Cobertura de leite em pó', 3.00),
                    ('Adicionais', 'Paçoca', 'Paçoca triturada', 4.00),
                    ('Adicionais', 'Nutella', 'Porção de Nutella', 6.00),
                ],
            },
            {
                'restaurant': {
                    'name': 'Doce Tentação',
                    'slug': 'doce-tentacao',
                    'category_slug': 'doces',
                    'description': 'Sobremesas artesanais e doces finos para adoçar seu dia',
                    'address': 'Rua dos Pinheiros, 300 - Pinheiros',
                    'delivery_fee': 6.00,
                    'avg_delivery_time': 30,
                    'min_order_value': 35.00,
                    'rating': 4.7,
                    'total_reviews': 178,
                },
                'menu_categories': ['Bolos', 'Tortas', 'Doces Finos', 'Sorvetes', 'Bebidas'],
                'products': [
                    ('Bolos', 'Fatia de Bolo de Chocolate', 'Bolo de chocolate com ganache', 16.90),
                    ('Bolos', 'Fatia de Red Velvet', 'Bolo red velvet com cream cheese', 18.90),
                    ('Bolos', 'Fatia de Cenoura', 'Bolo de cenoura com cobertura de chocolate', 14.90),
                    ('Bolos', 'Bolo no Pote', 'Camadas de bolo e recheio no potinho', 19.90),
                    ('Tortas', 'Fatia de Cheesecake', 'Cheesecake NY com calda de frutas vermelhas', 22.90),
                    ('Tortas', 'Fatia de Torta de Limão', 'Torta de limão siciliano com merengue', 18.90),
                    ('Tortas', 'Fatia de Torta Holandesa', 'Tradicional torta holandesa', 19.90),
                    ('Doces Finos', 'Brigadeiro Gourmet (6 un)', 'Brigadeiros sortidos', 24.90),
                    ('Doces Finos', 'Trufa de Chocolate (4 un)', 'Trufas artesanais', 28.90),
                    ('Doces Finos', 'Macarons (6 un)', 'Macarons franceses sortidos', 36.90),
                    ('Doces Finos', 'Brownie', 'Brownie de chocolate com nozes', 12.90),
                    ('Sorvetes', 'Sundae de Chocolate', 'Sorvete com calda quente e chantilly', 18.90),
                    ('Sorvetes', 'Banana Split', 'Banana com 3 bolas de sorvete e coberturas', 24.90),
                    ('Sorvetes', 'Milk Shake', 'Chocolate, morango ou baunilha 400ml', 16.90),
                    ('Bebidas', 'Café Espresso', 'Café espresso tradicional', 6.90),
                    ('Bebidas', 'Cappuccino', 'Cappuccino cremoso', 9.90),
                    ('Bebidas', 'Chocolate Quente', 'Chocolate quente com chantilly', 12.90),
                ],
            },
            {
                'restaurant': {
                    'name': 'Taco Loco',
                    'slug': 'taco-loco',
                    'category_slug': 'brasileira',  # Usando brasileira como fallback
                    'description': 'Comida mexicana autêntica com sabores intensos',
                    'address': 'Rua Augusta, 500 - Consolação',
                    'delivery_fee': 5.00,
                    'avg_delivery_time': 35,
                    'min_order_value': 30.00,
                    'rating': 4.5,
                    'total_reviews': 210,
                },
                'menu_categories': ['Tacos', 'Burritos', 'Nachos', 'Bebidas'],
                'products': [
                    ('Tacos', 'Taco de Carne', '3 tacos com carne moída, queijo, alface e tomate', 32.90),
                    ('Tacos', 'Taco de Frango', '3 tacos com frango desfiado e guacamole', 30.90),
                    ('Tacos', 'Taco de Carnitas', '3 tacos com carne de porco desfiada', 34.90),
                    ('Tacos', 'Taco Vegetariano', '3 tacos com feijão, queijo e legumes', 28.90),
                    ('Burritos', 'Burrito Tradicional', 'Tortilha grande com carne, arroz, feijão e queijo', 36.90),
                    ('Burritos', 'Burrito de Frango', 'Tortilha com frango grelhado e molho especial', 34.90),
                    ('Burritos', 'Burrito Vegano', 'Tortilha com guacamole, feijão e legumes', 32.90),
                    ('Nachos', 'Nachos Supreme', 'Nachos com carne, queijo, guacamole e sour cream', 42.90),
                    ('Nachos', 'Nachos com Queijo', 'Nachos crocantes com queijo cheddar derretido', 28.90),
                    ('Bebidas', 'Margarita Zero', 'Margarita sem álcool com limão', 16.90),
                    ('Bebidas', 'Limonada Mexicana', 'Limonada com um toque de pimenta', 12.90),
                    ('Bebidas', 'Refrigerante', 'Diversas opções 350ml', 6.90),
                ],
            },
        ]

        restaurants_created = 0
        products_created = 0

        for config in restaurants_config:
            restaurant_data = config['restaurant'].copy()
            category_slug = restaurant_data.pop('category_slug')

            try:
                category = RestaurantCategory.objects.get(slug=category_slug)
            except RestaurantCategory.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'Categoria {category_slug} não encontrada, pulando restaurante'))
                continue

            restaurant, created = Restaurant.objects.get_or_create(
                slug=restaurant_data['slug'],
                defaults={**restaurant_data, 'category': category}
            )

            if created:
                restaurants_created += 1

            # Criar categorias de menu
            menu_cats = {}
            for idx, menu_cat_name in enumerate(config['menu_categories']):
                menu_cat, _ = MenuCategory.objects.get_or_create(
                    restaurant=restaurant,
                    name=menu_cat_name,
                    defaults={'order': idx}
                )
                menu_cats[menu_cat_name] = menu_cat

            # Criar produtos
            for menu_cat_name, product_name, description, price in config['products']:
                menu_cat = menu_cats.get(menu_cat_name)
                product, prod_created = Product.objects.get_or_create(
                    restaurant=restaurant,
                    name=product_name,
                    defaults={
                        'short_description': description,
                        'price': price,
                        'menu_category': menu_cat,
                        'is_available': True,
                    }
                )
                if prod_created:
                    products_created += 1

        self.stdout.write(self.style.SUCCESS(f'{restaurants_created} restaurantes criados'))
        self.stdout.write(self.style.SUCCESS(f'{products_created} produtos criados'))
        self.stdout.write(self.style.SUCCESS('Seed de restaurantes e produtos concluído!'))
