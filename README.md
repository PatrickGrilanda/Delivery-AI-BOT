# Delivery AI - Assistente Inteligente de Delivery

Um sistema de delivery completo que utiliza **Inteligência Artificial** para automatizar todo o fluxo de pedidos, desde o atendimento ao cliente até a entrega final.

## O Que Este Projeto Faz?

Imagine um restaurante onde **agentes de IA** trabalham como funcionários reais:

- **Recepcionista**: Recebe os pedidos e confirma com o cliente
- **Chef da Cozinha**: Prepara os pedidos e avisa quando está pronto
- **Entregador**: Realiza a entrega e confirma com o cliente

Cada agente é uma IA que **pensa e escreve suas próprias mensagens**, tornando cada interação única e natural.

## Como Funciona?

### O Fluxo do Pedido

```
Cliente faz pedido → Recepcionista recebe → Cozinha prepara → Entregador entrega
     ↓                      ↓                     ↓                    ↓
  [Chat IA]           [Notificação]         [Notificação]        [Notificação]
```

### Passo a Passo

1. **Cliente Conversa no Chat**
   - O cliente abre o chat e diz o que quer pedir
   - Uma IA interpreta o pedido e cria automaticamente

2. **Recepcionista IA Recebe**
   - Gera mensagem personalizada confirmando o pedido
   - Notifica a equipe do restaurante

3. **Cozinha IA Prepara**
   - Informa quando iniciou o preparo
   - Avisa quando o pedido está pronto

4. **Entregador IA Entrega**
   - Notifica que saiu para entrega
   - Confirma quando foi entregue

**Todas as mensagens são geradas pela IA em tempo real!**

## Por Que Usar IA Para Isso?

| Sem IA | Com IA |
|--------|--------|
| Mensagens genéricas e repetitivas | Mensagens únicas e personalizadas |
| Atendimento limitado ao horário | Atendimento 24/7 automatizado |
| Precisa de equipe grande | Escala sem aumentar equipe |
| Respostas padronizadas | Conversa natural com o cliente |

## Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────┐ │
│  │ Cardápio│  │Carrinho │  │Checkout │  │  Acompanhamento │ │
│  └─────────┘  └─────────┘  └─────────┘  └─────────────────┘ │
│                         │                        ↑           │
│                    ┌────┴────┐              [SSE Events]     │
│                    │  Chat   │                   │           │
│                    │   IA    │                   │           │
│                    └────┬────┘                   │           │
└─────────────────────────┼───────────────────────┼───────────┘
                          │                       │
┌─────────────────────────┼───────────────────────┼───────────┐
│                      BACKEND (Django)                        │
│                          │                       │           │
│  ┌───────────────────────┴───────────────────────┴────────┐ │
│  │                     CrewAI Engine                       │ │
│  │  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │ │
│  │  │ Recepcionista│ │    Chef      │ │  Entregador  │    │ │
│  │  │     Agent    │ │    Agent     │ │    Agent     │    │ │
│  │  └──────────────┘ └──────────────┘ └──────────────┘    │ │
│  └────────────────────────────────────────────────────────┘ │
│                          │                                   │
│  ┌───────────────────────┴────────────────────────────────┐ │
│  │                    LLM (OpenAI)                         │ │
│  │         Gera as mensagens personalizadas                │ │
│  └─────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

## Tecnologias Utilizadas

### Backend
- **Django** - Framework web Python robusto e maduro
- **Django REST Framework** - API REST para comunicação com frontend
- **CrewAI** - Framework para criar agentes de IA colaborativos
- **OpenAI API** - Modelo de linguagem que "pensa" e gera as mensagens

### Frontend
- **HTML/CSS/JavaScript** - Interface web responsiva
- **Bootstrap 5** - Design moderno e componentes prontos
- **Server-Sent Events (SSE)** - Notificações em tempo real

### Infraestrutura
- **Docker** - Containerização para fácil deploy
- **SQLite** - Banco de dados (pode ser trocado por PostgreSQL)

## Como Rodar o Projeto

### Pré-requisitos
- Docker instalado
- Chave da API OpenAI

### Configuração

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/crewai-delivery-assistant.git
cd crewai-delivery-assistant
```

2. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

3. Edite o arquivo `.env` com suas configurações (veja detalhes abaixo)

4. Inicie o projeto:
```bash
make up
```

5. Acesse no navegador:
```
http://localhost:9700
```

### Variáveis de Ambiente (.env)

| Variável | Obrigatória | Descrição |
|----------|-------------|-----------|
| `SECRET_KEY` | Sim | Chave secreta do Django para segurança |
| `DEBUG` | Não | Modo debug (`true` para desenvolvimento) |
| `ALLOWED_HOSTS` | Não | Hosts permitidos (use `*` para desenvolvimento) |
| `OPENAI_API_KEY` | **Sim** | Sua chave da API OpenAI |
| `LLM_PROVIDER` | Não | Provider do LLM (`openai` por padrão) |
| `DEFAULT_CHAT_MODEL` | Não | Modelo para chat (`gpt-4o-mini` por padrão) |
| `DEFAULT_FLOW_MODEL` | Não | Modelo para workflow (`gpt-4o-mini` por padrão) |
| `PUBLIC_BASE_URL` | Não | URL base pública (deixe vazio para localhost) |
| `SQLITE_PATH` | Não | Caminho do banco SQLite |

**Exemplo de `.env` mínimo:**
```env
SECRET_KEY=minha-chave-secreta-muito-segura
DEBUG=true
OPENAI_API_KEY=sk-sua-chave-openai-aqui
```

> **Importante**: A `OPENAI_API_KEY` é obrigatória para o funcionamento do chat e do workflow de pedidos. Você pode obter uma chave em [platform.openai.com](https://platform.openai.com/api-keys).

### Comandos Disponíveis

| Comando | Descrição |
|---------|-----------|
| `make up` | Inicia o projeto completo |
| `make down` | Para os containers |
| `make seed` | Popula o banco com produtos |
| `make docker-logs` | Mostra logs em tempo real |

## Estrutura do Projeto

```
crewai-delivery-assistant/
├── ai/                    # Lógica de IA (CrewAI)
│   ├── services/          # Workflow de processamento
│   ├── crews/             # Definição dos agentes
│   ├── tools/             # Ferramentas dos agentes
│   └── prompts/           # Prompts dos agentes
├── chat/                  # Chat com IA
├── orders/                # Gestão de pedidos
├── core/                  # Produtos e clientes
├── frontend/              # Templates e interface
├── backoffice/            # Configurações admin
└── delivery_ai/           # Configurações Django
```

## O Que Você Vai Aprender

Este projeto é excelente para aprender sobre:

1. **Agentes de IA** - Como criar IAs que colaboram entre si
2. **CrewAI** - Framework moderno para orquestração de agentes
3. **Integração LLM** - Como usar modelos de linguagem em aplicações reais
4. **Server-Sent Events** - Notificações em tempo real
5. **Django** - Desenvolvimento web com Python
6. **Arquitetura de Software** - Como estruturar um projeto completo

## Próximos Passos

- [ ] Adicionar mais agentes (atendente de reclamações, analista de dados)
- [ ] Implementar histórico de conversas no chat
- [ ] Adicionar painel administrativo com métricas
- [ ] Suporte a múltiplos restaurantes
- [ ] Integração com WhatsApp

## Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

## Licença

MIT License - sinta-se livre para usar este projeto como quiser.

---

Desenvolvido com CrewAI + Django + OpenAI
