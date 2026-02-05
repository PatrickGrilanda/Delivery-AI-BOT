# CrewAI Delivery Assistant - Estudo de Caso Completo

Sistema de delivery inteligente que utiliza **CrewAI** para automatizar todo o fluxo de pedidos. Este projeto é um **showcase completo** das funcionalidades avançadas do CrewAI.

## Features Implementadas

| Feature | Status | Descrição |
|---------|--------|-----------|
| Configuração YAML | ✅ | Agentes e tarefas definidos em YAML |
| Knowledge Sources | ✅ | Cardápio, políticas e FAQ como base de conhecimento |
| Memory | ✅ | Short/Long-term memory para contexto |
| Planning | ✅ | AgentPlanner para melhor coordenação |
| Flows com Decoradores | ✅ | @start, @listen, @router |
| Notificações SSE | ✅ | Tempo real para cliente e equipe |
| Arquitetura SOLID | ✅ | Clean Architecture com DI |

## Arquitetura

```
crewai-delivery-assistant/
├── ai/
│   ├── config/                    # Configurações YAML
│   │   ├── agents.yaml            # Definição de agentes
│   │   ├── tasks.yaml             # Definição de tarefas
│   │   └── knowledge/             # Base de conhecimento
│   │       ├── cardapio.md        # Menu completo
│   │       ├── politicas.md       # Políticas do restaurante
│   │       └── faq.md             # Perguntas frequentes
│   │
│   ├── crews/                     # Crews com @CrewBase
│   │   ├── delivery_crew.py       # Crew principal
│   │   └── chat_crew.py           # Crew de atendimento
│   │
│   ├── flows/                     # Flows com decoradores
│   │   ├── delivery_flow.py       # Flow principal @start/@listen
│   │   └── order_event_flow.py    # Flow de eventos
│   │
│   └── services/                  # Serviços de orquestração
│       └── workflow_service.py    # Integração com Django
│
├── domain/                        # Camada de domínio (SOLID)
│   ├── chat/                      # Serviço de chat
│   ├── ai/workflow/               # Orquestrador de workflow
│   └── protocols/                 # Interfaces/contratos
│
└── infrastructure/                # Implementações concretas
    ├── django/                    # Repositórios Django
    ├── crewai/                    # Factories CrewAI
    └── sse/                       # Notificações SSE
```

## Fluxo do Pedido

```
1. RECEPÇÃO     →  2. CONFIRMAÇÃO  →  3. PREPARO
   [Recepcionista]    [Recepcionista]    [Chef]
        ↓                  ↓                ↓
   📋 Recebido        ✅ Confirmado     👨‍🍳 Preparando

4. PRONTO       →  5. ENTREGA      →  6. ENTREGUE
   [Chef]             [Entregador]      [Entregador]
      ↓                   ↓                  ↓
   🍽️ Pronto          🚴 A caminho      🎉 Entregue!
```

## Como Rodar

### Pré-requisitos
- Python 3.11+
- Docker (opcional)
- Chave da API OpenAI

### Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/crewai-delivery-assistant.git
cd crewai-delivery-assistant

# Crie ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instale dependências
pip install -r requirements.txt

# Configure variáveis de ambiente
cp .env.example .env
# Edite .env com sua OPENAI_API_KEY

# Execute migrações
python manage.py migrate

# Popule dados iniciais
python manage.py seed_products

# Inicie o servidor
python manage.py runserver 9700
```

### Com Docker

```bash
make up
```

Acesse: http://localhost:9700

## Variáveis de Ambiente

| Variável | Obrigatória | Descrição |
|----------|-------------|-----------|
| `SECRET_KEY` | Sim | Chave secreta Django |
| `OPENAI_API_KEY` | **Sim** | Chave da API OpenAI |
| `DEBUG` | Não | Modo debug (default: false) |
| `DEFAULT_CHAT_MODEL` | Não | Modelo para chat (default: gpt-4o-mini) |
| `DEFAULT_FLOW_MODEL` | Não | Modelo para workflow (default: gpt-4o-mini) |

## Exemplos de Uso

### Chat com IA

```bash
curl -X POST http://localhost:9700/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "Quero uma pizza margherita"}'
```

### Iniciar Workflow

```bash
curl -X POST http://localhost:9700/api/delivery/workflow \
  -H "Content-Type: application/json" \
  -d '{"order_id": 1}'
```

### Acompanhar via SSE

```bash
curl http://localhost:9700/api/delivery/sse/1/
```

## Configuração YAML

### agents.yaml

```yaml
receptionist:
  role: Recepcionista do Restaurante
  goal: Receber pedidos com excelência
  backstory: Você é o recepcionista experiente...
  verbose: false

kitchen_manager:
  role: Chef e Gerente de Cozinha
  goal: Coordenar preparo com qualidade
  backstory: Você é o chef responsável...
```

### tasks.yaml

```yaml
reception_customer_task:
  description: >
    Confirme o pedido #{order_id} para {customer_name}.
    Itens: {items}. Total: {total}
  expected_output: Mensagem amigável de confirmação
  agent: receptionist
```

## Knowledge Sources

O sistema usa 3 fontes de conhecimento:

1. **cardapio.md** - Menu completo com preços
2. **politicas.md** - Regras de entrega, pagamento, cancelamento
3. **faq.md** - Perguntas frequentes dos clientes

Os agentes consultam essas fontes automaticamente para responder perguntas.

## Memory

Com `memory=True`, os agentes:
- Lembram pedidos anteriores do cliente
- Mantêm contexto entre interações
- Consideram preferências em novos pedidos

## Comandos Úteis

```bash
# Limpar memórias
crewai reset-memories

# Rodar testes
python manage.py test

# Ver logs detalhados
DEBUG=true python manage.py runserver

# Verificar status de pedido
curl http://localhost:9700/api/orders/1/
```

## Tecnologias

- **CrewAI** - Orquestração de agentes de IA
- **Django** - Framework web Python
- **Django REST Framework** - API REST
- **OpenAI** - Modelos de linguagem (GPT-4o-mini)
- **Server-Sent Events** - Notificações tempo real
- **SQLite/PostgreSQL** - Banco de dados

## Aprendizados

### Boas Práticas CrewAI

1. **Use YAML para configuração** - Facilita manutenção
2. **Ative Memory** - Melhora contexto entre interações
3. **Use Flows** - Orquestre workflows complexos
4. **Knowledge Sources** - Dê contexto aos agentes

### Armadilhas a Evitar

1. **Crews muito grandes** - Prefira crews menores e focados
2. **Sem Knowledge** - Agentes sem contexto geram respostas genéricas
3. **Verbose=True em produção** - Gera muito log
4. **Ignorar Planning** - Melhora coordenação em tarefas complexas

## Contribuindo

Contribuições são bem-vindas! Abra issues ou PRs.

## Licença

MIT License

---

Desenvolvido com ❤️ usando CrewAI + Django + OpenAI
