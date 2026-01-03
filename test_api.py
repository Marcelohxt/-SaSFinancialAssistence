"""
Script simples para testar a API via requisições HTTP
Execute: python test_api.py
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

def print_response(title, response):
    """Imprime resposta formatada"""
    print(f"\n{'='*60}")
    print(f"📡 {title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        data = response.json()
        print(f"Resposta: {json.dumps(data, indent=2, ensure_ascii=False)}")
    except:
        print(f"Resposta: {response.text}")

def test_health():
    """Testa endpoint de health"""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)

def test_families():
    """Testa endpoint de famílias"""
    response = requests.get(f"{BASE_URL}/api/families")
    print_response("Listar Famílias", response)
    return response.json() if response.status_code == 200 else []

def test_users():
    """Testa endpoint de usuários"""
    response = requests.get(f"{BASE_URL}/api/users")
    print_response("Listar Usuários", response)
    return response.json() if response.status_code == 200 else []

def test_expenses(family_id=None):
    """Testa endpoint de gastos"""
    url = f"{BASE_URL}/api/expenses"
    if family_id:
        url += f"?family_id={family_id}"
    response = requests.get(url)
    print_response("Listar Gastos", response)
    return response.json() if response.status_code == 200 else []

def test_create_expense(user_id, description, amount, category=None):
    """Cria um gasto via API"""
    data = {
        "user_id": user_id,
        "description": description,
        "amount": amount,
        "category": category,
        "expense_date": datetime.now().strftime("%Y-%m-%d")
    }
    response = requests.post(
        f"{BASE_URL}/api/expenses",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    print_response(f"Criar Gasto: {description}", response)
    return response.json() if response.status_code == 201 else None

def test_weekly_report(family_id):
    """Testa relatório semanal"""
    response = requests.get(f"{BASE_URL}/api/reports/weekly/{family_id}")
    print_response(f"Relatório Semanal (Família {family_id})", response)

def main():
    """Executa todos os testes da API"""
    print("🚀 TESTANDO API DO SAS FINANCEIRO")
    print("⚠️  Certifique-se de que o servidor está rodando (python app.py)")
    
    try:
        # Health check
        test_health()
        
        # Listar famílias
        families = test_families()
        
        # Listar usuários
        users = test_users()
        
        # Listar gastos
        if families:
            family_id = families[0]['id']
            expenses = test_expenses(family_id)
            
            # Relatório semanal
            test_weekly_report(family_id)
        
        # Criar um gasto de teste
        if users:
            user_id = users[0]['id']
            test_create_expense(
                user_id=user_id,
                description="Teste via API Script",
                amount=99.99,
                category="teste"
            )
        
        print("\n" + "="*60)
        print("✅ TESTES DA API CONCLUÍDOS!")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERRO: Não foi possível conectar ao servidor!")
        print("   Certifique-se de que o servidor está rodando:")
        print("   python app.py")
    except Exception as e:
        print(f"\n❌ ERRO: {str(e)}")

if __name__ == '__main__':
    main()

