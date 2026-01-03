from models import db, Expense, Family
from datetime import datetime, timedelta
from sqlalchemy import func

class ReportService:
    """Serviço para gerar relatórios financeiros"""
    
    def generate_weekly_report(self, family_id: int) -> str:
        """Gera relatório semanal completo"""
        today = datetime.utcnow().date()
        week_start = today - timedelta(days=today.weekday())
        
        # Busca gastos da semana
        expenses = Expense.query.filter(
            Expense.family_id == family_id,
            Expense.expense_date >= week_start,
            Expense.expense_date <= today
        ).order_by(Expense.expense_date.desc()).all()
        
        # Calcula totais
        total = sum(exp.amount for exp in expenses)
        
        # Agrupa por categoria
        category_totals = {}
        for exp in expenses:
            cat = exp.category or 'Sem categoria'
            category_totals[cat] = category_totals.get(cat, 0) + exp.amount
        
        # Agrupa por usuário
        user_totals = {}
        for exp in expenses:
            user_name = exp.user.name
            user_totals[user_name] = user_totals.get(user_name, 0) + exp.amount
        
        # Monta o relatório
        report = f"""📊 *RELATÓRIO SEMANAL*
📅 Período: {week_start.strftime('%d/%m/%Y')} a {today.strftime('%d/%m/%Y')}

💰 *TOTAL GASTO: R$ {total:.2f}*
📝 Total de gastos: {len(expenses)}

"""
        
        if category_totals:
            report += "*Por Categoria:*\n"
            for cat, amount in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / total * 100) if total > 0 else 0
                report += f"• {cat}: R$ {amount:.2f} ({percentage:.1f}%)\n"
            report += "\n"
        
        if user_totals:
            report += "*Por Pessoa:*\n"
            for user_name, amount in sorted(user_totals.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / total * 100) if total > 0 else 0
                report += f"• {user_name}: R$ {amount:.2f} ({percentage:.1f}%)\n"
            report += "\n"
        
        if expenses:
            report += "*Últimos Gastos:*\n"
            for exp in expenses[:10]:
                date_str = exp.expense_date.strftime('%d/%m')
                report += f"• {date_str} - {exp.description}: R$ {exp.amount:.2f}\n"
        
        return report
    
    def generate_monthly_report(self, family_id: int) -> str:
        """Gera relatório mensal"""
        today = datetime.utcnow().date()
        month_start = today.replace(day=1)
        
        expenses = Expense.query.filter(
            Expense.family_id == family_id,
            Expense.expense_date >= month_start,
            Expense.expense_date <= today
        ).all()
        
        total = sum(exp.amount for exp in expenses)
        
        report = f"""📈 *RELATÓRIO MENSAL*
📅 {month_start.strftime('%B %Y')}

💰 Total: R$ {total:.2f}
📝 Gastos: {len(expenses)}
"""
        return report
    
    def generate_category_report(self, family_id: int, days: int = 30) -> str:
        """Gera relatório por categoria"""
        today = datetime.utcnow().date()
        start_date = today - timedelta(days=days)
        
        category_data = Expense.get_expenses_by_category(
            family_id,
            start_date=start_date,
            end_date=today
        )
        
        if not category_data:
            return "Nenhum gasto encontrado no período."
        
        total = sum(amount for _, amount in category_data)
        
        report = f"""📊 *RELATÓRIO POR CATEGORIA*
📅 Últimos {days} dias

"""
        for category, amount in sorted(category_data, key=lambda x: x[1], reverse=True):
            percentage = (amount / total * 100) if total > 0 else 0
            report += f"• {category or 'Sem categoria'}: R$ {amount:.2f} ({percentage:.1f}%)\n"
        
        report += f"\n💰 Total: R$ {total:.2f}"
        return report


