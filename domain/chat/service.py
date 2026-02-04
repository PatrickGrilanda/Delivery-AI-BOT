"""
Serviço de Chat com Injeção de Dependências.
Orquestra o processamento de mensagens do chat.
"""
import json
import re
import logging
from dataclasses import dataclass
from typing import Any

from domain.protocols import (
    ConfigProviderProtocol,
    ProductRepositoryProtocol,
    CustomerRepositoryProtocol,
    OrderRepositoryProtocol,
    NotificationServiceProtocol,
    LLMClientProtocol,
)
from domain.chat.tools import (
    ToolRegistry,
    ListProductsTool,
    FindCustomerTool,
    CreateOrderTool,
    QueryOrderTool,
)

logger = logging.getLogger(__name__)


@dataclass
class ChatResponse:
    """Resposta do chat."""
    message: str
    order_id: int | None = None
    metadata: dict[str, Any] | None = None


class ChatService:
    """
    Serviço de chat inteligente.

    Responsável por:
    - Processar mensagens do usuário
    - Executar tools quando necessário
    - Gerar respostas contextualizadas

    Não é responsável por:
    - Persistir mensagens (delegado para repository)
    - Gerenciar sessão (delegado para view/controller)
    """

    def __init__(
        self,
        config_provider: ConfigProviderProtocol,
        llm_client: LLMClientProtocol,
        product_repository: ProductRepositoryProtocol,
        customer_repository: CustomerRepositoryProtocol,
        order_repository: OrderRepositoryProtocol,
        notification_service: NotificationServiceProtocol | None = None,
        tool_registry: ToolRegistry | None = None,
    ):
        self._config = config_provider
        self._llm = llm_client
        self._product_repo = product_repository
        self._customer_repo = customer_repository
        self._order_repo = order_repository
        self._notifier = notification_service

        # Configurar registry de tools
        self._tools = tool_registry or self._create_default_registry()

    def _create_default_registry(self) -> ToolRegistry:
        """Cria registry com tools padrão."""
        registry = ToolRegistry()
        registry.register_many([
            ListProductsTool(self._product_repo),
            FindCustomerTool(self._customer_repo),
            CreateOrderTool(
                self._order_repo,
                self._customer_repo,
                self._product_repo,
            ),
            QueryOrderTool(self._order_repo),
        ])
        return registry

    def process_message(
        self,
        message: str,
        history: list[dict[str, str]] | None = None
    ) -> ChatResponse:
        """
        Processa uma mensagem do chat.

        Args:
            message: Mensagem do usuário
            history: Histórico de mensagens anteriores

        Returns:
            ChatResponse com a resposta
        """
        try:
            return self._process_message_internal(message, history or [])
        except Exception as e:
            logger.exception(f"Erro ao processar mensagem: {e}")
            return ChatResponse(
                message="Desculpe, ocorreu um erro. Por favor, tente novamente."
            )

    def _process_message_internal(
        self,
        message: str,
        history: list[dict[str, str]]
    ) -> ChatResponse:
        """Implementação interna do processamento."""
        model = self._config.get_chat_model()
        logger.info(f"Processando mensagem com modelo: {model}")

        # Construir mensagens
        messages = self._build_messages(message, history)

        # Primeira chamada - pode retornar tool calls
        response = self._llm.chat_with_tools(
            model=model,
            messages=messages,
            tools=self._tools.get_all_schemas(),
        )

        logger.debug(f"Resposta LLM: content={response.content[:100] if response.content else 'None'}")
        logger.debug(f"Tool calls: {len(response.tool_calls) if response.tool_calls else 0}")

        # Se não há tool calls, retornar resposta direta
        if not response.tool_calls:
            if not response.content:
                return ChatResponse(
                    message="Desculpe, não consegui processar sua mensagem. Tente novamente."
                )
            return ChatResponse(message=response.content)

        # Executar tools
        tool_results, order_id = self._execute_tools(response.tool_calls)

        # Adicionar resultados ao contexto
        messages.append({
            "role": "user",
            "content": self._format_tool_results(tool_results)
        })

        # Segunda chamada para resposta final
        final_response = self._llm.chat(model=model, messages=messages)

        if not final_response.content:
            # Fallback para resultados das tools
            combined = "\n\n".join([r["result"] for r in tool_results])
            return ChatResponse(message=combined, order_id=order_id)

        return ChatResponse(
            message=final_response.content,
            order_id=order_id,
        )

    def _build_messages(
        self,
        current_message: str,
        history: list[dict[str, str]]
    ) -> list[dict[str, str]]:
        """Constrói lista de mensagens para o LLM."""
        messages = [{"role": "system", "content": self._get_system_prompt()}]

        # Adicionar histórico (últimas 10 mensagens)
        for msg in history[-10:]:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role in ["user", "assistant"] and content:
                messages.append({"role": role, "content": content})

        # Adicionar mensagem atual
        messages.append({"role": "user", "content": current_message})

        return messages

    def _execute_tools(
        self,
        tool_calls: list[dict]
    ) -> tuple[list[dict], int | None]:
        """Executa tools e retorna resultados."""
        results = []
        order_id = None

        for call in tool_calls:
            tool_name = call.get("name", "")
            arguments = call.get("arguments", {})

            # Parse arguments se for string
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    arguments = {}

            logger.info(f"Executando tool: {tool_name}")

            result = self._tools.execute(tool_name, arguments)

            # Extrair order_id se foi criado
            if tool_name == "criar_pedido" and result.metadata:
                order_id = result.metadata.get("order_id")
                if order_id:
                    logger.info(f"Pedido criado: #{order_id}")

            results.append({
                "tool": tool_name,
                "result": result.output,
            })

        return results, order_id

    def _format_tool_results(self, results: list[dict]) -> str:
        """Formata resultados das tools para o LLM."""
        tool_results_text = "\n\n".join([
            f"[Resultado de {r['tool']}]:\n{r['result']}"
            for r in results
        ])

        return f"""[DADOS DO SISTEMA - Use EXATAMENTE estes valores na sua resposta]

{tool_results_text}

REGRAS:
1. Use EXATAMENTE o número do pedido mostrado acima (ex: #24). NUNCA invente números.
2. SEMPRE mencione o número do pedido quando um pedido for criado.
3. Use os preços e valores EXATOS mostrados acima.
4. Responda de forma amigável usando Markdown.
5. Se um pedido foi criado, mencione que o cliente pode acompanhar."""

    def _get_system_prompt(self) -> str:
        """Gera system prompt com contexto de produtos."""
        products = self._product_repo.find_available()
        products_info = self._format_products_for_prompt(products)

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
- Use emojis para ser mais amigável
- Formate preços assim: **R$ 29,90**

## REGRAS IMPORTANTES
- Sempre responda em português brasileiro
- Seja conciso mas amigável
- **NUNCA** mencione palavras técnicas como "tool", "function", "API", "JSON", "sistema"
- **NUNCA** mostre código, JSON ou dados técnicos para o cliente
- Responda sempre de forma natural e humana, como um atendente real
- Quando criar um pedido, apenas informe o número do pedido e os detalhes de forma amigável
- Se algo der errado, diga apenas "desculpe, houve um problema" sem detalhes técnicos"""

    def _format_products_for_prompt(self, products: list) -> str:
        """Formata lista de produtos para o prompt."""
        if not products:
            return "Nenhum produto disponível"

        # Agrupar por categoria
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

        # Formatar
        result = ""
        for cat, items in categories.items():
            if items:
                result += f"\n**{cat}:**\n"
                for p in items:
                    result += f"- {p.name}: R$ {p.price:.2f}\n"

        return result or "Nenhum produto disponível"
