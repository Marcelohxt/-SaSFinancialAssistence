from flask import Flask, request, jsonify
from flask_cors import CORS
from twilio.twiml.messaging_response import MessagingResponse
from config import Config
from models import db, User, Expense, Family
from whatsapp_service import WhatsAppService
from datetime import datetime
import os

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
CORS(app)

# Inicializa serviços
whatsapp_service = WhatsAppService()

@app.route('/')
def index():
    """Página inicial"""
    return """
    <h1>💰 SAS Financeiro - Assistente Financeiro via WhatsApp</h1>
    <p>Sistema ativo e funcionando!</p>
    <p>Webhook: /webhook</p>
    <p>Status: ✅ Online</p>
    """

@app.route('/webhook', methods=['POST'])
def webhook():
    """Webhook para receber mensagens do WhatsApp via Twilio"""
    try:
        # Obtém dados da mensagem
        from_number = request.values.get('From', '')
        message_body = request.values.get('Body', '')
        
        if not message_body:
            return str(MessagingResponse().message("Mensagem vazia recebida."))
        
        print(f"📨 Mensagem recebida de {from_number}: {message_body}")
        
        # Processa a mensagem
        response_text = whatsapp_service.process_incoming_message(from_number, message_body)
        
        # Cria resposta TwiML
        resp = MessagingResponse()
        resp.message(response_text)
        
        return str(resp)
    
    except Exception as e:
        print(f"❌ Erro no webhook: {str(e)}")
        resp = MessagingResponse()
        resp.message("Desculpe, ocorreu um erro ao processar sua mensagem. Tente novamente.")
        return str(resp)

@app.route('/api/users', methods=['GET'])
def get_users():
    """API: Lista todos os usuários"""
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """API: Obtém um usuário específico"""
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """API: Lista gastos (com filtros opcionais)"""
    family_id = request.args.get('family_id', type=int)
    user_id = request.args.get('user_id', type=int)
    limit = request.args.get('limit', 50, type=int)
    
    query = Expense.query
    
    if family_id:
        query = query.filter_by(family_id=family_id)
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    expenses = query.order_by(Expense.created_at.desc()).limit(limit).all()
    return jsonify([exp.to_dict() for exp in expenses])

@app.route('/api/expenses', methods=['POST'])
def create_expense():
    """API: Cria um novo gasto"""
    data = request.json
    
    user = User.query.get_or_404(data.get('user_id'))
    
    expense = Expense(
        description=data.get('description'),
        amount=float(data.get('amount')),
        category=data.get('category'),
        user_id=user.id,
        family_id=user.family_id,
        expense_date=datetime.strptime(data.get('expense_date'), '%Y-%m-%d').date() if data.get('expense_date') else datetime.utcnow().date()
    )
    
    db.session.add(expense)
    db.session.commit()
    
    return jsonify(expense.to_dict()), 201

@app.route('/api/families', methods=['GET'])
def get_families():
    """API: Lista todas as famílias"""
    families = Family.query.all()
    return jsonify([family.to_dict() for family in families])

@app.route('/api/reports/weekly/<int:family_id>', methods=['GET'])
def get_weekly_report(family_id):
    """API: Gera relatório semanal"""
    from report_service import ReportService
    report_service = ReportService()
    report = report_service.generate_weekly_report(family_id)
    return jsonify({'report': report})

@app.route('/health', methods=['GET'])
def health():
    """Endpoint de health check"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    })

if __name__ == '__main__':
    # Cria as tabelas se não existirem
    with app.app_context():
        db.create_all()
        print("✅ Banco de dados inicializado!")
        print("🚀 Servidor iniciando...")
        print(f"📱 Webhook URL: http://seu-dominio.com/webhook")
        print(f"💡 Configure esta URL no Twilio Console")
    
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.FLASK_DEBUG)


