"""
Serviço de chat inteligente com contexto do sistema.
Usa LLM com tools para criar pedidos e consultar informações.
"""
import json
from ai.llm_client import LLMClient
from backoffice.services import get_or_create_ai_config
from core.models import Customer, Product
from orders.models import Order, OrderItem


# ==================== TOOLS DEFINITIONS ====================

CHAT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "listar_produtos",
            "description": "Lista todos os produtos disponíveis no cardápio com preços",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "criar_pedido",
            "description": "Cria um novo pedido para o cliente. Use quando o cliente confirmar que quer fazer o pedido.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {
                        "type": "string",
                        "description": "Nome do cliente"
                    },
                    "items": {
                        "type": "array",
                        "description": "Lista de itens do pedido",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_name": {
                                    "type": "string",
                                    "description": "Nome do produto (ex: Burger Artesanal, Pizza Margherita)"
                                },
                                "quantity": {
                                    "type": "integer",
                                    "description": "Quantidade do produto"
                                }
                            },
                            "required": ["product_name", "quantity"]
                        }
                    },
                    "delivery_type": {
                        "type": "string",
                        "enum": ["delivery", "retirada"],
                        "description": "Tipo de entrega"
                    },
                    "address": {
                        "type": "string",
                        "description": "Endereço de entrega (apenas se delivery_type for 'delivery')"
                    }
                },
                "required": ["customer_name", "items", "delivery_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_pedido",
            "description": "Consulta o status e detalhes de um pedido específico",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "Número do pedido"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "buscar_cliente",
            "description": "Busca um cliente pelo nome ou cria um novo se não existir",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Nome do cliente"
                    },
                    "phone": {
                        "type": "string",
                        "description": "Telefone do cliente (opcional)"
                    }
                },
                "required": ["name"]
            }
        }
    }
]


# ==================== TOOL IMPLEMENTATIONS ====================

def tool_listar_produtos() -> str:
    """Lista produtos disponíveis."""
    products = Product.objects.filter(is_available=True)
    if not products:
        return "Nenhum produto disponível no momento."

    result = "PRODUTOS DISPONÍVEIS:\n\n"
    for p in products:
        result += f"• {p.name} - R$ {p.price:.2f}\n"
        if p.short_description:
            result += f"  {p.short_description}\n"
    return result


def tool_criar_pedido(customer_name: str = None, items: list = None, delivery_type: str = None, address: str = None) -> str:
    """Cria um novo pedido."""
    try:
        print(f"[TOOL criar_pedido] customer_name={customer_name}, items={items}, delivery_type={delivery_type}")

        # Validar parâmetros obrigatórios
        if not customer_name:
            return "Erro: Nome do cliente não informado. Por favor, informe seu nome."

        if not items or len(items) == 0:
            return "Erro: Nenhum item no pedido. Por favor, informe o que deseja pedir."

        if not delivery_type:
            delivery_type = "retirada"  # Default

        # Buscar ou criar cliente
        customer, created = Customer.objects.get_or_create(
            name__iexact=customer_name,
            defaults={"name": customer_name, "email": f"{customer_name.lower().replace(' ', '.')}@cliente.com"}
        )

        # Criar pedido
        order = Order.objects.create(
            customer=customer,
            status="created"
        )

        total = 0
        items_created = []

        for item in items:
            # Suportar diferentes formatos de item
            if isinstance(item, str):
                product_name = item
                quantity = 1
            else:
                product_name = item.get("product_name", "") or item.get("name", "") or item.get("produto", "")
                quantity = item.get("quantity", 1) or item.get("quantidade", 1) or 1

            if not product_name:
                continue

            print(f"[TOOL criar_pedido] Buscando produto: {product_name}")

            # Buscar produto pelo nome (case insensitive, parcial)
            product = None
            search_terms = product_name.lower().split()

            for term in search_terms:
                if len(term) >= 3:  # Ignorar termos muito curtos
                    product = Product.objects.filter(
                        name__icontains=term,
                        is_available=True
                    ).first()
                    if product:
                        break

            if not product:
                # Tenta busca mais flexível
                product = Product.objects.filter(is_available=True).first()

            if product:
                print(f"[TOOL criar_pedido] Encontrado: {product.name}")
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    unit_price=product.price
                )
                subtotal = product.price * quantity
                total += subtotal
                items_created.append(f"{quantity}x {product.name} - R$ {subtotal:.2f}")

        if not items_created:
            order.delete()
            return "Erro: Não foi possível encontrar os produtos solicitados no cardápio."

        # Atualizar total
        order.total = total
        order.save()

        delivery_info = f"Endereço: {address}" if delivery_type == "delivery" and address else "Retirada no local"

        print(f"[TOOL criar_pedido] Pedido #{order.id} criado com sucesso!")

        return f"""PEDIDO CRIADO COM SUCESSO!

Número do Pedido: #{order.id}
Cliente: {customer.name}
Tipo: {delivery_type.upper()}
{delivery_info}

Itens:
{chr(10).join(items_created)}

TOTAL: R$ {total:.2f}

O pedido será processado em breve! Você pode acompanhar em /acompanhamento?order_id={order.id}&auto=1"""

    except Exception as e:
        print(f"[TOOL criar_pedido] ERRO: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return f"Erro ao criar pedido: {str(e)}"


def tool_consultar_pedido(order_id: int) -> str:
    """Consulta detalhes de um pedido."""
    try:
        order = Order.objects.select_related('customer').prefetch_related('items__product').get(pk=order_id)

        status_map = {
            'created': '📝 Criado',
            'received': '📋 Recebido',
            'confirmed': '✅ Confirmado',
            'preparing': '👨‍🍳 Em Preparo',
            'ready': '🍽️ Pronto para Entrega',
            'delivering': '🚴 A Caminho',
            'delivered': '📦 Entregue',
        }

        items = "\n".join([
            f"  • {item.quantity}x {item.product.name} - R$ {item.unit_price:.2f}"
            for item in order.items.all()
        ])

        return f"""PEDIDO #{order.id}

Cliente: {order.customer.name}
Status: {status_map.get(order.status, order.status)}
Criado em: {order.created_at.strftime('%d/%m/%Y %H:%M')}

Itens:
{items}

Total: R$ {order.total:.2f}"""

    except Order.DoesNotExist:
        return f"Pedido #{order_id} não encontrado."


def tool_buscar_cliente(name: str, phone: str = None) -> str:
    """Busca ou cria cliente."""
    customer, created = Customer.objects.get_or_create(
        name__iexact=name,
        defaults={
            "name": name,
            "email": f"{name.lower().replace(' ', '.')}@cliente.com",
            "phone": phone or ""
        }
    )

    if created:
        return f"Novo cliente cadastrado: {customer.name} (ID: {customer.id})"
    else:
        return f"Cliente encontrado: {customer.name} (ID: {customer.id})"


# ==================== TOOL EXECUTOR ====================

def execute_tool(tool_name: str, arguments: dict) -> str:
    """Executa uma tool e retorna o resultado."""
    # Garantir que arguments é um dict
    if arguments is None:
        arguments = {}

    print(f"[EXECUTE_TOOL] {tool_name} with args: {arguments}")

    if tool_name == "listar_produtos":
        return tool_listar_produtos()
    elif tool_name == "criar_pedido":
        return tool_criar_pedido(
            customer_name=arguments.get("customer_name"),
            items=arguments.get("items", []),
            delivery_type=arguments.get("delivery_type"),
            address=arguments.get("address")
        )
    elif tool_name == "consultar_pedido":
        return tool_consultar_pedido(arguments.get("order_id", 0))
    elif tool_name == "buscar_cliente":
        return tool_buscar_cliente(
            name=arguments.get("name", ""),
            phone=arguments.get("phone")
        )
    else:
        return f"Tool '{tool_name}' não encontrada."


# ==================== MAIN CHAT FUNCTION ====================

def get_system_prompt() -> str:
    """Retorna o system prompt com contexto."""
    products = Product.objects.filter(is_available=True)

    # Agrupar produtos por categoria (baseado no nome)
    categories = {
        'Pizzas': [],
        'Burgers': [],
        'Japonês': [],
        'Saudáveis': [],
        'Sobremesas': [],
        'Bebidas': [],
        'Outros': []
    }

    for p in products:
        name_lower = p.name.lower()
        if 'pizza' in name_lower:
            categories['Pizzas'].append(p)
        elif 'burger' in name_lower or 'hambur' in name_lower:
            categories['Burgers'].append(p)
        elif any(x in name_lower for x in ['sushi', 'sashimi', 'temaki', 'roll', 'combinado']):
            categories['Japonês'].append(p)
        elif any(x in name_lower for x in ['salada', 'bowl', 'açaí', 'acai', 'wrap', 'fresh']):
            categories['Saudáveis'].append(p)
        elif any(x in name_lower for x in ['sobremesa', 'choco', 'cheese', 'brownie', 'pudim', 'tiramisu']):
            categories['Sobremesas'].append(p)
        elif any(x in name_lower for x in ['refri', 'suco', 'água', 'agua', 'chá', 'cha', 'shake']):
            categories['Bebidas'].append(p)
        else:
            categories['Outros'].append(p)

    # Formatar lista de produtos
    products_info = ""
    for cat, items in categories.items():
        if items:
            products_info += f"\n**{cat}:**\n"
            for p in items:
                products_info += f"- {p.name}: R$ {p.price:.2f}\n"

    if not products_info:
        products_info = "Nenhum produto disponível"

    return f"""Você é o assistente virtual do **Delivery AI**, um sistema de delivery de comida.

## Suas Responsabilidades
1. Ajudar clientes a fazer pedidos
2. Responder perguntas sobre produtos e preços
3. Informar status de pedidos
4. Ser educado, prestativo e objetivo

## Produtos Disponíveis
{products_info}

## Fluxo para Criar Pedido
1. Pergunte o que o cliente deseja pedir
2. Confirme os itens e quantidades
3. Pergunte o nome do cliente
4. Pergunte se é para **entrega** ou **retirada**
5. Se for entrega, peça o endereço
6. Finalize o pedido quando tiver todas as informações

## Regras de Formatação
- **SEMPRE** responda usando Markdown
- Use **negrito** para destacar informações importantes
- Use listas para organizar itens
- Use emojis para ser mais amigável 😊
- Formate preços assim: **R$ 29,90**

## REGRAS IMPORTANTES
- Sempre responda em português brasileiro
- Seja conciso mas amigável
- **NUNCA** mencione palavras técnicas como "tool", "function", "API", "JSON", "sistema"
- **NUNCA** mostre código, JSON ou dados técnicos para o cliente
- Responda sempre de forma natural e humana, como um atendente real
- Quando criar um pedido, apenas informe o número do pedido e os detalhes de forma amigável
- Se algo der errado, diga apenas "desculpe, houve um problema" sem detalhes técnicos"""


def process_chat_message(message: str, history: list = None) -> dict:
    """
    Processa mensagem do chat com suporte a tools.
    Retorna: {"response": str, "order_id": int | None}
    """
    import traceback

    try:
        return _process_chat_message_internal(message, history)
    except Exception as e:
        print(f"[CHAT ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
        return {"response": "Desculpe, ocorreu um erro. Por favor, tente novamente.", "order_id": None}


def _process_chat_message_internal(message: str, history: list = None) -> dict:
    """Implementação interna do processamento de chat."""
    import re

    config = get_or_create_ai_config()
    print(f"[CHAT] Using model: {config.chat_model}")

    client = LLMClient()

    if history is None:
        history = []

    system_prompt = get_system_prompt()

    # Construir mensagens
    messages = [{"role": "system", "content": system_prompt}]

    # Adicionar histórico
    for msg in history[-10:]:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role in ["user", "assistant"] and content:
            messages.append({"role": role, "content": content})

    # Adicionar mensagem atual
    messages.append({"role": "user", "content": message})

    print(f"[CHAT] Sending message: {message[:100]}...")

    # Primeira chamada - pode retornar tool calls
    response = client.chat_with_tools(
        model=config.chat_model,
        messages=messages,
        tools=CHAT_TOOLS
    )

    print(f"[CHAT] Response content: {response.content[:100] if response.content else 'None'}")
    print(f"[CHAT] Tool calls: {len(response.tool_calls) if response.tool_calls else 0}")

    # Track order_id if created
    created_order_id = None

    # Verificar se há tool calls
    if response.tool_calls:
        # Executar cada tool
        tool_results = []
        for tool_call in response.tool_calls:
            tool_name = tool_call.get("name", "")
            arguments = tool_call.get("arguments", {})

            print(f"[CHAT] Executing tool: {tool_name}")
            print(f"[CHAT] Raw arguments: {arguments}")

            # Se arguments é string, fazer parse
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                    print(f"[CHAT] Parsed arguments: {arguments}")
                except Exception as parse_err:
                    print(f"[CHAT] Failed to parse arguments: {parse_err}")
                    arguments = {}

            try:
                result = execute_tool(tool_name, arguments)
                print(f"[CHAT] Tool result: {result[:200] if result else 'None'}...")
            except Exception as tool_err:
                print(f"[CHAT] Tool execution error: {type(tool_err).__name__}: {tool_err}")
                import traceback
                traceback.print_exc()
                result = f"Erro ao executar {tool_name}: {str(tool_err)}"

            # Extract order_id if this was a criar_pedido call
            if tool_name == "criar_pedido":
                match = re.search(r'Número do Pedido:\s*#(\d+)', result)
                if match:
                    created_order_id = int(match.group(1))
                    print(f"[CHAT] Order created: #{created_order_id}")

            tool_results.append({
                "tool": tool_name,
                "result": result
            })

        # Combinar resultados das tools em uma única mensagem
        tool_results_text = "\n\n".join([
            f"[Resultado de {tr['tool']}]:\n{tr['result']}"
            for tr in tool_results
        ])

        # Adicionar resultado como mensagem de usuário (mais compatível)
        messages.append({
            "role": "user",
            "content": f"""[DADOS DO SISTEMA - Use EXATAMENTE estes valores na sua resposta]

{tool_results_text}

REGRAS:
1. Use EXATAMENTE o número do pedido mostrado acima (ex: #24). NUNCA invente números.
2. SEMPRE mencione o número do pedido quando um pedido for criado.
3. Use os preços e valores EXATOS mostrados acima.
4. Responda de forma amigável usando Markdown.
5. Se um pedido foi criado, mencione que o cliente pode acompanhar."""
        })

        print(f"[CHAT] Calling second LLM for friendly response...")

        # Segunda chamada para gerar resposta final amigável
        final_response = client.chat(
            model=config.chat_model,
            messages=messages
        )

        print(f"[CHAT] Final response: {final_response.content[:100] if final_response.content else 'None'}")

        if not final_response.content:
            # Fallback se resposta estiver vazia
            return {"response": tool_results_text, "order_id": created_order_id}

        return {"response": final_response.content, "order_id": created_order_id}

    # Sem tool calls, retornar resposta direta
    if not response.content:
        return {"response": "Desculpe, não consegui processar sua mensagem. Tente novamente.", "order_id": None}

    return {"response": response.content, "order_id": None}
