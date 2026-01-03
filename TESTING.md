# 🧪 Guia de Testes - SAS Financeiro

Este guia mostra como testar o sistema de diferentes formas.

## 📋 Opções de Teste

### 1. Teste Completo do Sistema (Recomendado)

Este teste cria dados de exemplo e testa todas as funcionalidades:

```bash
# Certifique-se de que o ambiente virtual está ativo
.\.venv\Scripts\Activate.ps1

# Execute o teste completo
python test_system.py
```

**O que este teste faz:**
- ✅ Cria uma família de teste com 3 usuários
- ✅ Cria 8 gastos de exemplo
- ✅ Testa o processador de gastos
- ✅ Gera relatórios semanais e mensais
- ✅ Simula mensagens do WhatsApp
- ✅ Testa todos os endpoints da API

### 2. Teste da API REST

Primeiro, inicie o servidor em um terminal:

```bash
python app.py
```

Em outro terminal, execute:

```bash
python test_api.py
```

**O que este teste faz:**
- ✅ Testa o endpoint de health check
- ✅ Lista famílias, usuários e gastos
- ✅ Cria um gasto via API
- ✅ Gera relatório semanal

### 3. Teste Manual via Navegador

Com o servidor rodando (`python app.py`), acesse:

- **Página inicial**: http://localhost:5000/
- **Health check**: http://localhost:5000/health
- **Listar usuários**: http://localhost:5000/api/users
- **Listar famílias**: http://localhost:5000/api/families
- **Listar gastos**: http://localhost:5000/api/expenses

### 4. Teste Manual via cURL (PowerShell)

```powershell
# Health check
Invoke-WebRequest -Uri http://localhost:5000/health | Select-Object -ExpandProperty Content

# Listar usuários
Invoke-WebRequest -Uri http://localhost:5000/api/users | Select-Object -ExpandProperty Content

# Criar um gasto
$body = @{
    user_id = 1
    description = "Teste via PowerShell"
    amount = 50.00
    category = "teste"
    expense_date = "2024-01-15"
} | ConvertTo-Json

Invoke-WebRequest -Uri http://localhost:5000/api/expenses -Method POST -Body $body -ContentType "application/json"
```

### 5. Teste Interativo no Python

Abra um terminal Python e teste diretamente:

```python
from app import app, db
from models import User, Family, Expense
from expense_processor import ExpenseProcessor
from report_service import ReportService

# Cria contexto da aplicação
with app.app_context():
    # Lista usuários
    users = User.query.all()
    print(f"Usuários: {[u.name for u in users]}")
    
    # Lista gastos
    expenses = Expense.query.all()
    print(f"Total de gastos: {len(expenses)}")
    
    # Gera relatório
    if expenses:
        family_id = expenses[0].family_id
        report_service = ReportService()
        report = report_service.generate_weekly_report(family_id)
        print(report)
```

## 🎯 Cenários de Teste

### Teste 1: Criar Dados de Exemplo

```bash
python test_system.py
```

Isso criará:
- 1 família: "Família Teste"
- 3 usuários: João, Maria, Pedro
- 8 gastos variados

### Teste 2: Simular Mensagens WhatsApp

O script `test_system.py` simula estas mensagens:
- "ajuda"
- "gastei 30 reais com lanche"
- "quanto gastei esta semana?"
- "relatório semanal"
- "mostre meus gastos"

### Teste 3: Testar Validações

O sistema valida:
- ✅ Valores negativos são rejeitados
- ✅ Descrições vazias são tratadas
- ✅ Usuários são criados automaticamente

## ⚠️ Notas Importantes

### Sem OpenAI API Key

Se você não tiver configurado a OpenAI API Key:
- ✅ Os testes de banco de dados funcionam normalmente
- ✅ Os relatórios funcionam normalmente
- ⚠️ A simulação de WhatsApp pode ter respostas limitadas
- ⚠️ A extração de informações de gastos será básica (sem IA)

### Com OpenAI API Key

Configure no arquivo `.env`:
```
OPENAI_API_KEY=sk-sua-chave-aqui
```

Com a chave configurada:
- ✅ ChatGPT processa mensagens naturalmente
- ✅ Extração inteligente de informações
- ✅ Respostas mais contextuais

## 🔍 Verificar Banco de Dados

O banco de dados SQLite é criado automaticamente em `financial_assistant.db`.

Para visualizar os dados, você pode usar:
- **DB Browser for SQLite**: https://sqlitebrowser.org/
- Ou via Python:

```python
from app import app, db
from models import User, Family, Expense

with app.app_context():
    families = Family.query.all()
    for f in families:
        print(f"Família: {f.name}")
        for u in f.members:
            print(f"  - {u.name} ({u.phone_number})")
            expenses = Expense.query.filter_by(user_id=u.id).all()
            total = sum(e.amount for e in expenses)
            print(f"    Total gasto: R$ {total:.2f}")
```

## 📊 Exemplo de Saída dos Testes

```
🧪 INICIANDO TESTES DO SAS FINANCEIRO
============================================================
📝 Criando dados de teste...
✅ Família criada: Família Teste (ID: 1)
✅ Usuário criado: João (+5511999999999)
✅ Usuário criado: Maria (+5511888888888)
✅ Usuário criado: Pedro (+5511777777777)
✅ 8 gastos de teste criados

🧪 Testando ExpenseProcessor...
✅ Gasto criado: R$ 50.00 - Teste de gasto
✅ Validação funcionando: O valor deve ser maior que zero

🧪 Testando ReportService...
📊 Relatório Semanal:
--------------------------------------------------
📊 *RELATÓRIO SEMANAL*
📅 Período: 15/01/2024 a 22/01/2024

💰 *TOTAL GASTO: R$ 410.50*
📝 Total de gastos: 8
...
```

## 🚀 Próximos Passos Após Testes

1. ✅ Se os testes passaram, configure o `.env` com suas credenciais
2. ✅ Configure o Twilio para WhatsApp
3. ✅ Configure o webhook
4. ✅ Teste com mensagens reais do WhatsApp

---

**Dúvidas?** Consulte o `README.md` ou `SETUP.md`

