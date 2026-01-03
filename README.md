# 💰 SAS Financeiro - Assistente Financeiro via WhatsApp

Sistema completo de controle financeiro familiar através do WhatsApp, utilizando ChatGPT para processamento de linguagem natural.

## 🎯 Funcionalidades

- ✅ **Registro de gastos via WhatsApp** - Basta enviar mensagens como "gastei 50 reais com almoço"
- ✅ **Relatórios automáticos** - Consultas semanais, mensais e por categoria
- ✅ **Suporte para múltiplos usuários** - Cada família pode ter vários membros
- ✅ **IA integrada** - ChatGPT processa mensagens em linguagem natural
- ✅ **API REST completa** - Para integrações futuras
- ✅ **Banco de dados SQLite** - Fácil de configurar e usar

## 🚀 Como Configurar

### 1. Instalar Dependências

```bash
# Ative o ambiente virtual
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
# ou
source .venv/bin/activate  # Linux/Mac

# Instale as dependências
pip install -r requirements.txt
```

### 2. Configurar Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# OpenAI API Key (obtenha em https://platform.openai.com/api-keys)
OPENAI_API_KEY=sk-sua-chave-aqui

# Twilio WhatsApp API (obtenha em https://www.twilio.com/)
TWILIO_ACCOUNT_SID=seu_account_sid
TWILIO_AUTH_TOKEN=seu_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=sua-chave-secreta-aqui

# Database
DATABASE_URL=sqlite:///financial_assistant.db

# Server
PORT=5000
```

### 3. Configurar Twilio WhatsApp

1. Acesse o [Twilio Console](https://console.twilio.com/)
2. Vá em "Messaging" > "Try it out" > "Send a WhatsApp message"
3. Siga as instruções para configurar um número de teste
4. Configure o webhook: `https://seu-dominio.com/webhook`
   - Para desenvolvimento local, use [ngrok](https://ngrok.com/):
     ```bash
     ngrok http 5000
     ```
   - Use a URL do ngrok no webhook do Twilio

### 4. Executar a Aplicação

```bash
python app.py
```

O servidor estará rodando em `http://localhost:5000`

## 📱 Como Usar

### Via WhatsApp

1. Envie uma mensagem para o número do WhatsApp configurado no Twilio
2. O sistema irá:
   - Identificar você pelo número de telefone
   - Criar automaticamente uma família e usuário se for a primeira vez
   - Processar sua mensagem

### Comandos Disponíveis

#### Registrar Gastos
- "gastei 50 reais com almoço"
- "comprei roupas por 100"
- "paguei 30 de uber"
- "gastei R$ 25,50 com mercado"

#### Consultar Gastos
- "quanto gastei esta semana?"
- "mostre meus gastos"
- "relatório semanal"
- "gastos do mês"

#### Ajuda
- "ajuda" ou "comandos" - mostra lista de comandos

### Via API REST

#### Listar Usuários
```bash
GET /api/users
```

#### Listar Gastos
```bash
GET /api/expenses?family_id=1
GET /api/expenses?user_id=1&limit=10
```

#### Criar Gasto
```bash
POST /api/expenses
Content-Type: application/json

{
  "user_id": 1,
  "description": "Almoço",
  "amount": 50.00,
  "category": "comida",
  "expense_date": "2024-01-15"
}
```

#### Relatório Semanal
```bash
GET /api/reports/weekly/1
```

## 🏗️ Estrutura do Projeto

```
SaSfinancialassistence/
├── app.py                 # Aplicação Flask principal
├── config.py              # Configurações
├── models.py              # Modelos do banco de dados
├── whatsapp_service.py    # Serviço de integração WhatsApp
├── chatgpt_service.py     # Serviço de integração ChatGPT
├── expense_processor.py   # Processador de gastos
├── report_service.py      # Gerador de relatórios
├── requirements.txt       # Dependências Python
├── .env.example          # Exemplo de variáveis de ambiente
├── README.md             # Este arquivo
└── .venv/                # Ambiente virtual
```

## 🗄️ Modelos de Dados

### Family (Família)
- `id`: ID único
- `name`: Nome da família
- `created_at`: Data de criação

### User (Usuário)
- `id`: ID único
- `name`: Nome do usuário
- `phone_number`: Número de telefone (único)
- `family_id`: ID da família
- `is_active`: Status ativo/inativo

### Expense (Gasto)
- `id`: ID único
- `description`: Descrição do gasto
- `amount`: Valor do gasto
- `category`: Categoria (opcional)
- `user_id`: ID do usuário
- `family_id`: ID da família
- `expense_date`: Data do gasto
- `created_at`: Data de registro

## 🔧 Melhorias Futuras

- [ ] Autenticação e segurança
- [ ] Dashboard web
- [ ] Notificações automáticas
- [ ] Metas de gastos
- [ ] Exportação de relatórios (PDF, Excel)
- [ ] Integração com bancos
- [ ] Categorias inteligentes automáticas
- [ ] Análise de padrões de gastos
- [ ] Alertas de gastos excessivos

## 📝 Licença

Este projeto é de código aberto e está disponível para uso pessoal e comercial.

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

## 📞 Suporte

Para dúvidas ou problemas, abra uma issue no repositório.

---

Desenvolvido com ❤️ usando Python, Flask, Twilio e OpenAI


