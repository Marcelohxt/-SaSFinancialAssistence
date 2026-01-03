from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
from config import Config
from models import db, User, Expense, Family
from chatgpt_service import ChatGPTService
from expense_processor import ExpenseProcessor
from report_service import ReportService
from datetime import datetime, timedelta
import re

class WhatsAppService:
    """Serviço para gerenciar comunicação via WhatsApp"""
    
    def __init__(self):
        self.twilio_client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
        self.chatgpt_service = ChatGPTService()
        self.expense_processor = ExpenseProcessor()
        self.report_service = ReportService()
    
    def send_message(self, to: str, message: str):
        """Envia uma mensagem via WhatsApp"""
        try:
            message = self.twilio_client.messages.create(
                body=message,
                from_=Config.TWILIO_WHATSAPP_NUMBER,
                to=f'whatsapp:{to}'
            )
            return message.sid
        except Exception as e:
            print(f"Erro ao enviar mensagem: {str(e)}")
            return None
    
    def process_incoming_message(self, from_number: str, message_body: str) -> str:
        """
        Processa uma mensagem recebida e retorna uma resposta
        
        Args:
            from_number: Número do remetente (formato: whatsapp:+5511999999999)
            message_body: Corpo da mensagem recebida
        """
        # Limpa o número do telefone
        phone_number = self._clean_phone_number(from_number)
        
        # Busca ou cria o usuário
        user = self._get_or_create_user(phone_number)
        
        if not user:
            return "Desculpe, não foi possível identificar seu usuário. Por favor, entre em contato com o suporte."
        
        # Normaliza a mensagem
        message_lower = message_body.lower().strip()
        
        # Comandos especiais (processados antes do ChatGPT)
        if message_lower in ['ajuda', 'help', 'comandos', 'menu']:
            return self._get_help_message()
        
        if message_lower.startswith('relatório') or message_lower.startswith('relatorio'):
            return self._handle_report_request(user, message_lower)
        
        # Tenta extrair informações de gasto
        expense_info = self.chatgpt_service.extract_expense_info(message_body)
        
        if expense_info.get('has_expense') and expense_info.get('amount'):
            # Processa o gasto
            result = self.expense_processor.process_expense(
                user=user,
                amount=expense_info.get('amount'),
                description=expense_info.get('description', 'Gasto não especificado'),
                category=expense_info.get('category')
            )
            
            if result['success']:
                # Busca contexto para resposta mais informativa
                context = self._get_user_context(user)
                response = self.chatgpt_service.process_message(
                    f"Gasto registrado: {expense_info.get('description')} - R$ {expense_info.get('amount')}. Confirme e dê uma resposta amigável.",
                    user,
                    context
                )
                return response
            else:
                return f"❌ Erro ao registrar gasto: {result.get('error', 'Erro desconhecido')}"
        
        # Consultas sobre gastos
        if any(word in message_lower for word in ['quanto', 'gastei', 'gastos', 'gasto', 'total', 'semana', 'mês', 'mes']):
            return self._handle_expense_query(user, message_lower)
        
        # Outras mensagens - processa com ChatGPT
        context = self._get_user_context(user)
        response = self.chatgpt_service.process_message(message_body, user, context)
        return response
    
    def _clean_phone_number(self, phone_number: str) -> str:
        """Limpa e formata o número de telefone"""
        # Remove 'whatsapp:' se presente
        phone = phone_number.replace('whatsapp:', '').strip()
        # Remove caracteres não numéricos exceto +
        phone = re.sub(r'[^\d+]', '', phone)
        return phone
    
    def _get_or_create_user(self, phone_number: str) -> User:
        """Busca ou cria um usuário baseado no número de telefone"""
        user = User.query.filter_by(phone_number=phone_number).first()
        
        if not user:
            # Cria uma família padrão para o usuário
            family = Family(name=f"Família {phone_number[-4:]}", created_at=datetime.utcnow())
            db.session.add(family)
            db.session.flush()
            
            # Cria o usuário
            user = User(
                name=f"Usuário {phone_number[-4:]}",
                phone_number=phone_number,
                family_id=family.id,
                is_active=True
            )
            db.session.add(user)
            db.session.commit()
        
        return user
    
    def _get_user_context(self, user: User) -> dict:
        """Obtém contexto do usuário para o ChatGPT"""
        # Calcula gastos da semana
        today = datetime.utcnow().date()
        week_start = today - timedelta(days=today.weekday())
        
        weekly_total = Expense.get_weekly_total(
            user.family_id,
            start_date=week_start,
            end_date=today
        )
        
        # Busca gastos recentes
        recent_expenses = Expense.query.filter_by(
            family_id=user.family_id
        ).order_by(
            Expense.created_at.desc()
        ).limit(5).all()
        
        return {
            'weekly_total': weekly_total,
            'recent_expenses': [exp.to_dict() for exp in recent_expenses]
        }
    
    def _handle_expense_query(self, user: User, message: str) -> str:
        """Processa consultas sobre gastos"""
        today = datetime.utcnow().date()
        
        if 'semana' in message or 'semanal' in message:
            week_start = today - timedelta(days=today.weekday())
            expenses = Expense.query.filter(
                Expense.family_id == user.family_id,
                Expense.expense_date >= week_start,
                Expense.expense_date <= today
            ).all()
            
            total = sum(exp.amount for exp in expenses)
            response = f"📊 RELATÓRIO SEMANAL\n\n"
            response += f"Total gasto: R$ {total:.2f}\n"
            response += f"Gastos registrados: {len(expenses)}\n\n"
            
            if expenses:
                response += "Últimos gastos:\n"
                for exp in expenses[:10]:
                    response += f"• {exp.description}: R$ {exp.amount:.2f}\n"
            
            return response
        
        elif 'mês' in message or 'mes' in message or 'mensal' in message:
            month_start = today.replace(day=1)
            expenses = Expense.query.filter(
                Expense.family_id == user.family_id,
                Expense.expense_date >= month_start,
                Expense.expense_date <= today
            ).all()
            
            total = sum(exp.amount for exp in expenses)
            return f"📈 RELATÓRIO MENSAL\n\nTotal: R$ {total:.2f}\nGastos: {len(expenses)}"
        
        else:
            # Consulta geral - usa ChatGPT com contexto
            context = self._get_user_context(user)
            return self.chatgpt_service.process_message(message, user, context)
    
    def _handle_report_request(self, user: User, message: str) -> str:
        """Processa solicitações de relatório"""
        return self.report_service.generate_weekly_report(user.family_id)
    
    def _get_help_message(self) -> str:
        """Retorna mensagem de ajuda"""
        return """💰 *SAS Financeiro - Assistente de Controle Financeiro*

*Comandos disponíveis:*

📝 *Registrar gastos:*
• "gastei 50 reais com almoço"
• "comprei roupas por 100"
• "paguei 30 de uber"

📊 *Consultar gastos:*
• "quanto gastei esta semana?"
• "mostre meus gastos"
• "relatório semanal"
• "gastos do mês"

💡 *Outros:*
• "ajuda" - mostra esta mensagem
• "relatório" - relatório completo

*Como usar:*
Simplesmente envie suas mensagens em português natural e eu te ajudo! 😊"""


