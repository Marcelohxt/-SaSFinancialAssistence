import openai
from config import Config
from datetime import datetime, timedelta
from models import db, Expense, User, Family

class ChatGPTService:
    """Serviço para interagir com ChatGPT/OpenAI"""
    
    def __init__(self):
        openai.api_key = Config.OPENAI_API_KEY
        if Config.OPENAI_API_KEY:
            self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
        else:
            self.client = None
    
    def process_message(self, message: str, user: User, context: dict = None) -> str:
        """
        Processa uma mensagem do usuário e retorna uma resposta usando ChatGPT
        
        Args:
            message: Mensagem do usuário
            user: Objeto User do banco de dados
            context: Contexto adicional (gastos recentes, etc)
        """
        system_prompt = self._build_system_prompt(user, context)
        
        if not self.client:
            return "⚠️ OpenAI API Key não configurada. Configure no arquivo .env"
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Desculpe, ocorreu um erro ao processar sua mensagem: {str(e)}"
    
    def _build_system_prompt(self, user: User, context: dict = None) -> str:
        """Constrói o prompt do sistema com contexto do usuário"""
        prompt = f"""Você é um assistente financeiro inteligente chamado SAS Financeiro. 
Você ajuda a família {user.family.name} a controlar seus gastos através do WhatsApp.

INFORMAÇÕES DO USUÁRIO:
- Nome: {user.name}
- Família: {user.family.name}
- Telefone: {user.phone_number}

FUNCIONALIDADES DISPONÍVEIS:
1. Registrar gastos: O usuário pode dizer "gastei 50 reais com comida" ou "comprei algo por 30"
2. Consultar gastos: "quanto gastei esta semana?" ou "mostre meus gastos"
3. Relatórios: "relatório semanal" ou "gastos por categoria"
4. Ajuda: "ajuda" ou "comandos"

COMANDOS QUE VOCÊ DEVE RECONHECER E PROCESSAR:
- Para registrar gastos: identifique valores e descrições em mensagens como:
  * "gastei R$ 50 com almoço"
  * "comprei roupas por 100 reais"
  * "paguei 30 de uber"
  
- Para consultas: identifique perguntas sobre gastos e responda de forma amigável

IMPORTANTE:
- Seja sempre educado e prestativo
- Use emojis moderadamente (💰 📊 📈 💸)
- Quando o usuário mencionar um gasto, confirme os detalhes antes de registrar
- Se não entender algo, peça esclarecimentos
- Mantenha respostas concisas mas informativas

"""
        
        if context:
            if 'weekly_total' in context:
                prompt += f"\nGASTO SEMANAL ATUAL: R$ {context['weekly_total']:.2f}\n"
            if 'recent_expenses' in context:
                prompt += "\nGASTOS RECENTES:\n"
                for expense in context['recent_expenses'][:5]:
                    prompt += f"- {expense['description']}: R$ {expense['amount']:.2f}\n"
        
        return prompt
    
    def extract_expense_info(self, message: str) -> dict:
        """
        Extrai informações de um gasto da mensagem usando ChatGPT
        
        Retorna um dicionário com: amount, description, category (se identificado)
        """
        if not self.client:
            # Fallback: tenta extrair informações básicas sem ChatGPT
            import re
            numbers = re.findall(r'[\d,]+\.?\d*', message.replace(',', '.'))
            if numbers:
                try:
                    amount = float(numbers[0].replace(',', '.'))
                    return {
                        "has_expense": True,
                        "amount": amount,
                        "description": message,
                        "category": None
                    }
                except:
                    pass
            return {"has_expense": False}
        
        extraction_prompt = f"""Analise a seguinte mensagem e extraia informações sobre um gasto financeiro.
Mensagem: "{message}"

Retorne APENAS um JSON no formato:
{{
    "has_expense": true/false,
    "amount": valor numérico ou null,
    "description": "descrição do gasto" ou null,
    "category": "categoria (comida, transporte, roupas, etc)" ou null
}}

Se não houver informação de gasto, retorne has_expense: false.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Você é um assistente que extrai informações financeiras de mensagens. Retorne APENAS JSON válido."},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            import json
            result = json.loads(response.choices[0].message.content.strip())
            return result
        except Exception as e:
            return {"has_expense": False, "error": str(e)}


