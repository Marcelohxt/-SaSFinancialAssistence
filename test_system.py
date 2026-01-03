"""
Script de teste para o SAS Financeiro
Testa todas as funcionalidades sem precisar do WhatsApp configurado
"""
from app import app, db
from models import User, Family, Expense
from whatsapp_service import WhatsAppService
from report_service import ReportService
from expense_processor import ExpenseProcessor
from datetime import datetime, timedelta
import json

def create_test_data():
    """Cria dados de teste"""
    print("📝 Criando dados de teste...")
    
    with app.app_context():
        # Limpa dados existentes (opcional)
        # db.drop_all()
        db.create_all()
        
        # Cria uma família de teste
        family = Family.query.filter_by(name="Família Teste").first()
        if not family:
            family = Family(name="Família Teste", created_at=datetime.utcnow())
            db.session.add(family)
            db.session.flush()
            print(f"✅ Família criada: {family.name} (ID: {family.id})")
        
        # Cria usuários de teste
        users_data = [
            {"name": "João", "phone": "+5511999999999"},
            {"name": "Maria", "phone": "+5511888888888"},
            {"name": "Pedro", "phone": "+5511777777777"}
        ]
        
        users = []
        for user_data in users_data:
            user = User.query.filter_by(phone_number=user_data["phone"]).first()
            if not user:
                user = User(
                    name=user_data["name"],
                    phone_number=user_data["phone"],
                    family_id=family.id,
                    is_active=True
                )
                db.session.add(user)
                users.append(user)
                print(f"✅ Usuário criado: {user.name} ({user.phone_number})")
            else:
                users.append(user)
        
        db.session.commit()
        
        # Cria gastos de teste
        today = datetime.utcnow().date()
        expenses_data = [
            {"user": users[0], "desc": "Almoço no restaurante", "amount": 45.50, "cat": "comida", "days_ago": 1},
            {"user": users[0], "desc": "Uber para trabalho", "amount": 25.00, "cat": "transporte", "days_ago": 2},
            {"user": users[1], "desc": "Supermercado", "amount": 150.00, "cat": "comida", "days_ago": 0},
            {"user": users[1], "desc": "Farmácia", "amount": 35.00, "cat": "saúde", "days_ago": 3},
            {"user": users[2], "desc": "Cinema", "amount": 40.00, "cat": "lazer", "days_ago": 1},
            {"user": users[2], "desc": "Roupas", "amount": 120.00, "cat": "vestuário", "days_ago": 4},
            {"user": users[0], "desc": "Café da manhã", "amount": 15.00, "cat": "comida", "days_ago": 0},
            {"user": users[1], "desc": "Conta de luz", "amount": 80.00, "cat": "utilidades", "days_ago": 5},
        ]
        
        for exp_data in expenses_data:
            expense_date = today - timedelta(days=exp_data["days_ago"])
            expense = Expense(
                description=exp_data["desc"],
                amount=exp_data["amount"],
                category=exp_data["cat"],
                user_id=exp_data["user"].id,
                family_id=family.id,
                expense_date=expense_date,
                created_at=datetime.utcnow() - timedelta(days=exp_data["days_ago"])
            )
            db.session.add(expense)
        
        db.session.commit()
        print(f"✅ {len(expenses_data)} gastos de teste criados")
        
        return family, users

def test_expense_processor():
    """Testa o processador de gastos"""
    print("\n🧪 Testando ExpenseProcessor...")
    
    with app.app_context():
        user = User.query.first()
        if not user:
            print("❌ Nenhum usuário encontrado. Execute create_test_data() primeiro.")
            return
        
        processor = ExpenseProcessor()
        
        # Teste 1: Criar gasto válido
        result = processor.process_expense(
            user=user,
            amount=50.00,
            description="Teste de gasto",
            category="teste"
        )
        
        if result['success']:
            print(f"✅ Gasto criado: R$ {result['expense']['amount']:.2f} - {result['expense']['description']}")
        else:
            print(f"❌ Erro ao criar gasto: {result.get('error')}")
        
        # Teste 2: Tentar criar gasto inválido
        result = processor.process_expense(
            user=user,
            amount=-10.00,
            description="Gasto inválido"
        )
        
        if not result['success']:
            print(f"✅ Validação funcionando: {result.get('error')}")

def test_report_service():
    """Testa o serviço de relatórios"""
    print("\n🧪 Testando ReportService...")
    
    with app.app_context():
        family = Family.query.first()
        if not family:
            print("❌ Nenhuma família encontrada.")
            return
        
        report_service = ReportService()
        
        # Teste relatório semanal
        weekly_report = report_service.generate_weekly_report(family.id)
        print("\n📊 Relatório Semanal:")
        print("-" * 50)
        print(weekly_report)
        print("-" * 50)
        
        # Teste relatório mensal
        monthly_report = report_service.generate_monthly_report(family.id)
        print("\n📈 Relatório Mensal:")
        print("-" * 50)
        print(monthly_report)
        print("-" * 50)

def test_whatsapp_service_simulation():
    """Simula mensagens do WhatsApp"""
    print("\n🧪 Testando simulação de mensagens WhatsApp...")
    
    with app.app_context():
        whatsapp_service = WhatsAppService()
        
        # Simula número de telefone
        test_phone = "+5511999999999"
        
        # Testes de mensagens
        test_messages = [
            "ajuda",
            "gastei 30 reais com lanche",
            "quanto gastei esta semana?",
            "relatório semanal",
            "mostre meus gastos"
        ]
        
        print(f"\n📱 Simulando mensagens de {test_phone}:\n")
        
        for message in test_messages:
            print(f"👤 Usuário: {message}")
            try:
                response = whatsapp_service.process_incoming_message(
                    f"whatsapp:{test_phone}",
                    message
                )
                print(f"🤖 Bot: {response[:200]}...")  # Primeiros 200 caracteres
                print("-" * 50)
            except Exception as e:
                print(f"❌ Erro: {str(e)}")
                print("-" * 50)

def test_api_endpoints():
    """Testa os endpoints da API"""
    print("\n🧪 Testando endpoints da API...")
    
    with app.test_client() as client:
        # Health check
        response = client.get('/health')
        print(f"✅ GET /health: {response.status_code}")
        print(f"   Resposta: {response.get_json()}")
        
        # Listar famílias
        response = client.get('/api/families')
        print(f"\n✅ GET /api/families: {response.status_code}")
        families = response.get_json()
        print(f"   Famílias encontradas: {len(families)}")
        
        # Listar usuários
        response = client.get('/api/users')
        print(f"\n✅ GET /api/users: {response.status_code}")
        users = response.get_json()
        print(f"   Usuários encontrados: {len(users)}")
        
        # Listar gastos
        if families:
            family_id = families[0]['id']
            response = client.get(f'/api/expenses?family_id={family_id}')
            print(f"\n✅ GET /api/expenses?family_id={family_id}: {response.status_code}")
            expenses = response.get_json()
            print(f"   Gastos encontrados: {len(expenses)}")
            
            # Relatório semanal
            response = client.get(f'/api/reports/weekly/{family_id}')
            print(f"\n✅ GET /api/reports/weekly/{family_id}: {response.status_code}")
            report = response.get_json()
            print(f"   Relatório gerado: {len(report.get('report', ''))} caracteres")
        
        # Criar gasto via API
        if users:
            user_id = users[0]['id']
            new_expense = {
                "user_id": user_id,
                "description": "Teste via API",
                "amount": 25.50,
                "category": "teste",
                "expense_date": datetime.utcnow().date().isoformat()
            }
            response = client.post('/api/expenses', 
                                 json=new_expense,
                                 content_type='application/json')
            print(f"\n✅ POST /api/expenses: {response.status_code}")
            if response.status_code == 201:
                expense = response.get_json()
                print(f"   Gasto criado: ID {expense['id']} - R$ {expense['amount']:.2f}")

def run_all_tests():
    """Executa todos os testes"""
    print("=" * 60)
    print("🧪 INICIANDO TESTES DO SAS FINANCEIRO")
    print("=" * 60)
    
    # Cria dados de teste
    create_test_data()
    
    # Testa processador de gastos
    test_expense_processor()
    
    # Testa relatórios
    test_report_service()
    
    # Testa simulação WhatsApp (pode falhar se não tiver OpenAI configurado)
    print("\n⚠️  Teste de WhatsApp requer OpenAI API Key configurada")
    try:
        test_whatsapp_service_simulation()
    except Exception as e:
        print(f"⚠️  Erro no teste WhatsApp (normal se não tiver OpenAI configurado): {str(e)}")
    
    # Testa API
    test_api_endpoints()
    
    print("\n" + "=" * 60)
    print("✅ TESTES CONCLUÍDOS!")
    print("=" * 60)
    print("\n💡 Próximos passos:")
    print("   1. Configure o arquivo .env com suas credenciais")
    print("   2. Execute 'python app.py' para iniciar o servidor")
    print("   3. Configure o webhook do Twilio")

if __name__ == '__main__':
    run_all_tests()

