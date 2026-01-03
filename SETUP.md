# 🚀 Guia de Configuração - Próximos Passos

## ✅ O que já está pronto:

1. ✅ Estrutura completa do projeto criada
2. ✅ Dependências instaladas
3. ✅ Código implementado e funcional
4. ✅ Banco de dados configurado (SQLite)

## 📋 Próximos Passos para Colocar em Funcionamento:

### 1. Criar arquivo `.env` com suas credenciais

Copie o arquivo `env_example.txt` para `.env` e preencha com suas credenciais:

```bash
# No PowerShell:
Copy-Item env_example.txt .env
```

Depois edite o arquivo `.env` e adicione:

#### **OpenAI API Key** (ChatGPT)
1. Acesse: https://platform.openai.com/api-keys
2. Crie uma conta ou faça login
3. Clique em "Create new secret key"
4. Copie a chave e cole no `.env`:
   ```
   OPENAI_API_KEY=sk-sua-chave-aqui
   ```

#### **Twilio WhatsApp API**
1. Acesse: https://www.twilio.com/
2. Crie uma conta gratuita (trial)
3. Vá em Console > Account > API Keys & Tokens
4. Copie o Account SID e Auth Token
5. Para WhatsApp, vá em Messaging > Try it out > Send a WhatsApp message
6. Siga as instruções para configurar um número de teste
7. Adicione no `.env`:
   ```
   TWILIO_ACCOUNT_SID=seu_account_sid
   TWILIO_AUTH_TOKEN=seu_auth_token
   TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
   ```

### 2. Configurar Webhook do Twilio

Para desenvolvimento local, você precisa expor seu servidor local:

#### Opção A: Usando ngrok (Recomendado)
1. Baixe ngrok: https://ngrok.com/download
2. Execute:
   ```bash
   ngrok http 5000
   ```
3. Copie a URL HTTPS (ex: `https://abc123.ngrok.io`)
4. No Twilio Console, vá em Messaging > Settings > WhatsApp Sandbox Settings
5. Configure o webhook: `https://abc123.ngrok.io/webhook`

#### Opção B: Deploy em servidor
- Use serviços como Heroku, Railway, Render, etc.
- Configure a URL do webhook no Twilio

### 3. Testar o Servidor

```bash
# Certifique-se de que o ambiente virtual está ativo
.\.venv\Scripts\Activate.ps1

# Execute o servidor
python app.py
```

Você deve ver:
```
✅ Banco de dados inicializado!
🚀 Servidor iniciando...
📱 Webhook URL: http://seu-dominio.com/webhook
💡 Configure esta URL no Twilio Console
 * Running on http://0.0.0.0:5000
```

### 4. Testar via WhatsApp

1. Envie uma mensagem para o número do WhatsApp configurado no Twilio
2. O sistema irá:
   - Identificar você automaticamente
   - Criar sua família e usuário
   - Processar sua mensagem

### 5. Comandos para Testar

Envie pelo WhatsApp:
- `"gastei 50 reais com almoço"`
- `"quanto gastei esta semana?"`
- `"relatório semanal"`
- `"ajuda"`

## 🧪 Testar sem WhatsApp (API REST)

Você pode testar a API diretamente:

```bash
# Health check
curl http://localhost:5000/health

# Listar usuários
curl http://localhost:5000/api/users

# Listar famílias
curl http://localhost:5000/api/families
```

## 📝 Estrutura de Arquivos Criada

```
SaSfinancialassistence/
├── app.py                 # Aplicação Flask principal
├── config.py              # Configurações
├── models.py              # Modelos do banco de dados
├── whatsapp_service.py    # Serviço WhatsApp
├── chatgpt_service.py     # Serviço ChatGPT
├── expense_processor.py   # Processador de gastos
├── report_service.py      # Gerador de relatórios
├── requirements.txt       # Dependências
├── env_example.txt        # Exemplo de .env
├── README.md              # Documentação completa
├── SETUP.md               # Este arquivo
└── .venv/                 # Ambiente virtual
```

## ⚠️ Problemas Comuns

### Erro: "OPENAI_API_KEY not found"
- Verifique se o arquivo `.env` existe
- Verifique se as variáveis estão corretas no `.env`

### Erro: "Twilio authentication failed"
- Verifique Account SID e Auth Token
- Certifique-se de que não há espaços extras

### Webhook não recebe mensagens
- Verifique se o ngrok está rodando
- Verifique se a URL do webhook no Twilio está correta
- Verifique os logs do servidor

## 🎯 Próximas Melhorias Sugeridas

1. **Dashboard Web** - Interface visual para ver gastos
2. **Autenticação** - Sistema de login seguro
3. **Notificações** - Alertas de gastos excessivos
4. **Metas** - Definir limites de gastos
5. **Exportação** - Gerar PDFs/Excel dos relatórios
6. **Categorias Inteligentes** - IA sugere categorias automaticamente

## 💡 Dicas

- Use o modo de desenvolvimento primeiro para testar
- O banco de dados SQLite será criado automaticamente
- Cada número de telefone cria automaticamente uma família
- Você pode ter múltiplos usuários na mesma família

---

**Pronto para começar!** 🚀

Se tiver dúvidas, consulte o `README.md` ou abra uma issue.

