#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据模型模块
定义各类数据模型
"""

from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List, Dict
from enum import Enum


class TransactionType(Enum):
    """交易类型枚举"""
    INCOME = "income"
    EXPENSE = "expense"


class AccountType(Enum):
    """账户类型枚举"""
    CASH = "cash"
    BANK = "bank"
    CREDIT_CARD = "credit_card"
    INVESTMENT = "investment"
    OTHER = "other"


class BudgetPeriod(Enum):
    """预算周期枚举"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class UserRole(Enum):
    """用户角色枚举"""
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"


class ApprovalStatus(Enum):
    """审批状态枚举"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass
class Account:
    """账户数据模型"""
    id: Optional[int] = None
    name: str = ""
    type: str = AccountType.CASH.value
    currency: str = "CNY"
    balance: float = 0.0
    description: Optional[str] = None
    color: str = "#2196F3"
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'currency': self.currency,
            'balance': self.balance,
            'description': self.description,
            'color': self.color,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Account':
        """从字典创建"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            type=data.get('type', AccountType.CASH.value),
            currency=data.get('currency', 'CNY'),
            balance=float(data.get('balance', 0.0)),
            description=data.get('description'),
            color=data.get('color', '#2196F3'),
            is_active=bool(data.get('is_active', True)),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now()
        )


@dataclass
class Category:
    """分类数据模型"""
    id: Optional[int] = None
    name: str = ""
    type: str = TransactionType.EXPENSE.value
    icon: Optional[str] = None
    color: str = "#757575"
    parent_id: Optional[int] = None
    is_default: bool = False
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'icon': self.icon,
            'color': self.color,
            'parent_id': self.parent_id,
            'is_default': self.is_default
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Category':
        """从字典创建"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            type=data.get('type', TransactionType.EXPENSE.value),
            icon=data.get('icon'),
            color=data.get('color', '#757575'),
            parent_id=data.get('parent_id'),
            is_default=bool(data.get('is_default', False))
        )


@dataclass
class Transaction:
    """交易数据模型"""
    id: Optional[int] = None
    account_id: int = 0
    category_id: Optional[int] = None
    type: str = TransactionType.EXPENSE.value
    amount: float = 0.0
    currency: str = "CNY"
    description: Optional[str] = None
    transaction_date: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    is_flagged: bool = False
    notes: Optional[str] = None
    attachment_path: Optional[str] = None
    
    # 关联数据
    account_name: Optional[str] = None
    category_name: Optional[str] = None
    category_color: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'account_id': self.account_id,
            'category_id': self.category_id,
            'type': self.type,
            'amount': self.amount,
            'currency': self.currency,
            'description': self.description,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_flagged': self.is_flagged,
            'notes': self.notes,
            'attachment_path': self.attachment_path,
            'account_name': self.account_name,
            'category_name': self.category_name,
            'category_color': self.category_color
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Transaction':
        """从字典创建"""
        return cls(
            id=data.get('id'),
            account_id=data.get('account_id', 0),
            category_id=data.get('category_id'),
            type=data.get('type', TransactionType.EXPENSE.value),
            amount=float(data.get('amount', 0.0)),
            currency=data.get('currency', 'CNY'),
            description=data.get('description'),
            transaction_date=datetime.fromisoformat(data['transaction_date']) if data.get('transaction_date') else datetime.now(),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            is_flagged=bool(data.get('is_flagged', False)),
            notes=data.get('notes'),
            attachment_path=data.get('attachment_path'),
            account_name=data.get('account_name'),
            category_name=data.get('category_name'),
            category_color=data.get('category_color')
        )


@dataclass
class Budget:
    """预算数据模型"""
    id: Optional[int] = None
    name: str = ""
    category_id: Optional[int] = None
    amount: float = 0.0
    currency: str = "CNY"
    period: str = BudgetPeriod.MONTHLY.value
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: bool = True
    alert_threshold: float = 0.8
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    # 关联数据
    category_name: Optional[str] = None
    category_color: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'category_id': self.category_id,
            'amount': self.amount,
            'currency': self.currency,
            'period': self.period,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'is_active': self.is_active,
            'alert_threshold': self.alert_threshold,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'category_name': self.category_name,
            'category_color': self.category_color
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Budget':
        """从字典创建"""
        return cls(
            id=data.get('id'),
            name=data.get('name', ''),
            category_id=data.get('category_id'),
            amount=float(data.get('amount', 0.0)),
            currency=data.get('currency', 'CNY'),
            period=data.get('period', BudgetPeriod.MONTHLY.value),
            start_date=datetime.fromisoformat(data['start_date']) if data.get('start_date') else None,
            end_date=datetime.fromisoformat(data['end_date']) if data.get('end_date') else None,
            is_active=bool(data.get('is_active', True)),
            alert_threshold=float(data.get('alert_threshold', 0.8)),
            created_at=datetime.fromisoformat(data['created_at']) if data.get('created_at') else datetime.now(),
            updated_at=datetime.fromisoformat(data['updated_at']) if data.get('updated_at') else datetime.now(),
            category_name=data.get('category_name'),
            category_color=data.get('category_color')
        )


@dataclass
class BudgetProgress:
    """预算进度模型"""
    budget_id: int = 0
    budget_name: str = ""
    budget_amount: float = 0.0
    spent: float = 0.0
    remaining: float = 0.0
    percentage: float = 0.0
    alert_threshold: float = 80.0
    is_over_budget: bool = False
    is_near_budget: bool = False
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'budget_id': self.budget_id,
            'budget_name': self.budget_name,
            'budget_amount': self.budget_amount,
            'spent': self.spent,
            'remaining': self.remaining,
            'percentage': self.percentage,
            'alert_threshold': self.alert_threshold,
            'is_over_budget': self.is_over_budget,
            'is_near_budget': self.is_near_budget
        }


@dataclass
class User:
    """用户数据模型"""
    id: Optional[int] = None
    username: str = ""
    password_hash: str = ""
    email: Optional[str] = None
    display_name: Optional[str] = None
    role: str = UserRole.MEMBER.value
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'password_hash': self.password_hash,
            'email': self.email,
            'display_name': self.display_name,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class FamilyGroup:
    """家庭组数据模型"""
    id: Optional[int] = None
    name: str = ""
    owner_id: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'owner_id': self.owner_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class TransactionApproval:
    """交易审批数据模型"""
    id: Optional[int] = None
    transaction_id: int = 0
    requester_id: int = 0
    approver_id: Optional[int] = None
    status: str = ApprovalStatus.PENDING.value
    request_time: datetime = field(default_factory=datetime.now)
    approval_time: Optional[datetime] = None
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'requester_id': self.requester_id,
            'approver_id': self.approver_id,
            'status': self.status,
            'request_time': self.request_time.isoformat() if self.request_time else None,
            'approval_time': self.approval_time.isoformat() if self.approval_time else None,
            'notes': self.notes
        }


@dataclass
class AnalyticsResult:
    """分析结果模型"""
    total_income: float = 0.0
    total_expense: float = 0.0
    net_balance: float = 0.0
    income_by_category: Dict[str, float] = field(default_factory=dict)
    expense_by_category: Dict[str, float] = field(default_factory=dict)
    transactions_by_day: Dict[str, float] = field(default_factory=dict)
    average_transaction: float = 0.0
    largest_transaction: Optional[Transaction] = None
    most_frequent_category: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'total_income': self.total_income,
            'total_expense': self.total_expense,
            'net_balance': self.net_balance,
            'income_by_category': self.income_by_category,
            'expense_by_category': self.expense_by_category,
            'transactions_by_day': self.transactions_by_day,
            'average_transaction': self.average_transaction,
            'largest_transaction': self.largest_transaction.to_dict() if self.largest_transaction else None,
            'most_frequent_category': self.most_frequent_category
        }
