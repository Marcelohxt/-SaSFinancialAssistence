from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

db = SQLAlchemy()

class Family(db.Model):
    """Modelo para representar uma família"""
    __tablename__ = 'families'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    members = db.relationship('User', backref='family', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='family', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat(),
            'members_count': len(self.members)
        }

class User(db.Model):
    """Modelo para representar um usuário (membro da família)"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relacionamentos
    expenses = db.relationship('Expense', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone_number': self.phone_number,
            'family_id': self.family_id,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }

class Expense(db.Model):
    """Modelo para representar um gasto"""
    __tablename__ = 'expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    family_id = db.Column(db.Integer, db.ForeignKey('families.id'), nullable=False)
    expense_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'description': self.description,
            'amount': self.amount,
            'category': self.category,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'family_id': self.family_id,
            'expense_date': self.expense_date.isoformat(),
            'created_at': self.created_at.isoformat()
        }
    
    @staticmethod
    def get_weekly_total(family_id, start_date=None, end_date=None):
        """Calcula o total de gastos da semana para uma família"""
        query = db.session.query(func.sum(Expense.amount)).filter(
            Expense.family_id == family_id
        )
        
        if start_date:
            query = query.filter(Expense.expense_date >= start_date)
        if end_date:
            query = query.filter(Expense.expense_date <= end_date)
        
        result = query.scalar()
        return result if result else 0.0
    
    @staticmethod
    def get_expenses_by_category(family_id, start_date=None, end_date=None):
        """Retorna gastos agrupados por categoria"""
        query = db.session.query(
            Expense.category,
            func.sum(Expense.amount).label('total')
        ).filter(
            Expense.family_id == family_id
        )
        
        if start_date:
            query = query.filter(Expense.expense_date >= start_date)
        if end_date:
            query = query.filter(Expense.expense_date <= end_date)
        
        return query.group_by(Expense.category).all()


