from models import db, Expense, User
from datetime import datetime

class ExpenseProcessor:
    """Processa e registra gastos"""
    
    def process_expense(self, user: User, amount: float, description: str, category: str = None) -> dict:
        """
        Processa e registra um gasto
        
        Args:
            user: Usuário que está registrando o gasto
            amount: Valor do gasto
            description: Descrição do gasto
            category: Categoria (opcional)
        
        Returns:
            dict com 'success' (bool) e 'expense' (Expense) ou 'error' (str)
        """
        try:
            # Validações
            if amount <= 0:
                return {'success': False, 'error': 'O valor deve ser maior que zero'}
            
            if not description or len(description.strip()) == 0:
                description = 'Gasto não especificado'
            
            # Cria o gasto
            expense = Expense(
                description=description.strip(),
                amount=float(amount),
                category=category,
                user_id=user.id,
                family_id=user.family_id,
                expense_date=datetime.utcnow().date(),
                created_at=datetime.utcnow()
            )
            
            db.session.add(expense)
            db.session.commit()
            
            return {
                'success': True,
                'expense': expense.to_dict(),
                'message': f'Gasto de R$ {amount:.2f} registrado com sucesso!'
            }
        
        except Exception as e:
            db.session.rollback()
            return {'success': False, 'error': str(e)}


