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


# ==================== 新增数据模型 ====================

class TransferStatus(Enum):
    """转账状态枚举"""
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class InvestmentType(Enum):
    """投资类型枚举"""
    STOCK = "stock"
    FUND = "fund"
    BOND = "bond"
    DEPOSIT = "deposit"
    OTHER = "other"


class InvestmentAction(Enum):
    """投资操作枚举"""
    BUY = "buy"
    SELL = "sell"
    DIVIDEND = "dividend"
    INTEREST = "interest"


class KeyRecoveryMethod(Enum):
    """密钥恢复方法枚举"""
    SECURITY_QUESTION = "security_question"
    EMAIL = "email"
    PHONE = "phone"
    RECOVERY_CODE = "recovery_code"


class SyncConflictType(Enum):
    """同步冲突类型枚举"""
    UPDATE_UPDATE = "update_update"
    UPDATE_DELETE = "update_delete"
    LOCAL_NEWER = "local_newer"
    CLOUD_NEWER = "cloud_newer"


class SyncConflictResolution(Enum):
    """同步冲突解决策略枚举"""
    KEEP_LOCAL = "keep_local"
    KEEP_CLOUD = "keep_cloud"
    KEEP_BOTH = "keep_both"
    MANUAL = "manual"


class TaxCategory(Enum):
    """税务分类枚举"""
    INCOME_TAX = "income_tax"
    VAT = "vat"
    CONSUMPTION_TAX = "consumption_tax"
    PERSONAL_TAX = "personal_tax"
    OTHER = "other"


class TripStatus(Enum):
    """差旅状态枚举"""
    PLANNING = "planning"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class Transfer:
    """转账记录模型（支持多币种和汇率）"""
    id: Optional[int] = None
    from_account_id: int = 0
    to_account_id: int = 0
    from_amount: float = 0.0
    to_amount: float = 0.0
    from_currency: str = "CNY"
    to_currency: str = "CNY"
    exchange_rate: float = 1.0
    fee: float = 0.0
    description: Optional[str] = None
    status: str = TransferStatus.COMPLETED.value
    transaction_date: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    # 关联数据
    from_account_name: Optional[str] = None
    to_account_name: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'from_account_id': self.from_account_id,
            'to_account_id': self.to_account_id,
            'from_amount': self.from_amount,
            'to_amount': self.to_amount,
            'from_currency': self.from_currency,
            'to_currency': self.to_currency,
            'exchange_rate': self.exchange_rate,
            'fee': self.fee,
            'description': self.description,
            'status': self.status,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'notes': self.notes,
            'from_account_name': self.from_account_name,
            'to_account_name': self.to_account_name
        }


@dataclass
class ExchangeRate:
    """汇率模型"""
    id: Optional[int] = None
    from_currency: str = "CNY"
    to_currency: str = "USD"
    rate: float = 1.0
    source: str = "manual"
    effective_date: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    is_live: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'from_currency': self.from_currency,
            'to_currency': self.to_currency,
            'rate': self.rate,
            'source': self.source,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'is_live': self.is_live,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class InvestmentAccount:
    """投资账户模型"""
    id: Optional[int] = None
    account_id: int = 0
    investment_type: str = InvestmentType.STOCK.value
    symbol: Optional[str] = None
    name: str = ""
    quantity: float = 0.0
    average_cost: float = 0.0
    current_price: float = 0.0
    currency: str = "CNY"
    total_cost: float = 0.0
    current_value: float = 0.0
    unrealized_profit: float = 0.0
    realized_profit: float = 0.0
    purchase_date: Optional[datetime] = None
    last_update: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)
    is_active: bool = True
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'account_id': self.account_id,
            'investment_type': self.investment_type,
            'symbol': self.symbol,
            'name': self.name,
            'quantity': self.quantity,
            'average_cost': self.average_cost,
            'current_price': self.current_price,
            'currency': self.currency,
            'total_cost': self.total_cost,
            'current_value': self.current_value,
            'unrealized_profit': self.unrealized_profit,
            'realized_profit': self.realized_profit,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'last_update': self.last_update.isoformat() if self.last_update else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active,
            'notes': self.notes
        }


@dataclass
class InvestmentTransaction:
    """投资交易模型"""
    id: Optional[int] = None
    investment_account_id: int = 0
    action: str = InvestmentAction.BUY.value
    quantity: float = 0.0
    price: float = 0.0
    amount: float = 0.0
    fee: float = 0.0
    tax: float = 0.0
    total_amount: float = 0.0
    currency: str = "CNY"
    transaction_date: datetime = field(default_factory=datetime.now)
    settlement_date: Optional[datetime] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'investment_account_id': self.investment_account_id,
            'action': self.action,
            'quantity': self.quantity,
            'price': self.price,
            'amount': self.amount,
            'fee': self.fee,
            'tax': self.tax,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'settlement_date': self.settlement_date.isoformat() if self.settlement_date else None,
            'description': self.description,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class BudgetAllocation:
    """动态预算分配模型"""
    id: Optional[int] = None
    budget_id: int = 0
    source_category_id: Optional[int] = None
    target_category_id: int = 0
    amount: float = 0.0
    reason: Optional[str] = None
    allocation_date: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)
    is_rollover: bool = False
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'budget_id': self.budget_id,
            'source_category_id': self.source_category_id,
            'target_category_id': self.target_category_id,
            'amount': self.amount,
            'reason': self.reason,
            'allocation_date': self.allocation_date.isoformat() if self.allocation_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_rollover': self.is_rollover
        }


@dataclass
class BudgetAdjustment:
    """预算调整模型（动态调整）"""
    id: Optional[int] = None
    budget_id: int = 0
    original_amount: float = 0.0
    new_amount: float = 0.0
    adjustment_amount: float = 0.0
    reason: str = ""
    adjustment_type: str = "manual"
    adjustment_date: datetime = field(default_factory=datetime.now)
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'budget_id': self.budget_id,
            'original_amount': self.original_amount,
            'new_amount': self.new_amount,
            'adjustment_amount': self.adjustment_amount,
            'reason': self.reason,
            'adjustment_type': self.adjustment_type,
            'adjustment_date': self.adjustment_date.isoformat() if self.adjustment_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class KeyRecoveryQuestion:
    """密钥恢复问题模型"""
    id: Optional[int] = None
    user_id: int = 0
    question: str = ""
    answer_hash: str = ""
    question_order: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    last_verified_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'question': self.question,
            'answer_hash': self.answer_hash,
            'question_order': self.question_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_verified_at': self.last_verified_at.isoformat() if self.last_verified_at else None
        }


@dataclass
class RecoveryCode:
    """恢复码模型"""
    id: Optional[int] = None
    user_id: int = 0
    code_hash: str = ""
    code_index: int = 0
    is_used: bool = False
    used_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'code_hash': self.code_hash,
            'code_index': self.code_index,
            'is_used': self.is_used,
            'used_at': self.used_at.isoformat() if self.used_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class KeyRecoveryLog:
    """密钥恢复日志模型"""
    id: Optional[int] = None
    user_id: int = 0
    method: str = KeyRecoveryMethod.SECURITY_QUESTION.value
    success: bool = False
    ip_address: Optional[str] = None
    device_info: Optional[str] = None
    attempt_time: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'method': self.method,
            'success': self.success,
            'ip_address': self.ip_address,
            'device_info': self.device_info,
            'attempt_time': self.attempt_time.isoformat() if self.attempt_time else None,
            'notes': self.notes
        }


@dataclass
class SyncConflict:
    """同步冲突模型"""
    id: Optional[int] = None
    conflict_type: str = SyncConflictType.UPDATE_UPDATE.value
    entity_type: str = ""
    local_entity_id: Optional[int] = None
    cloud_entity_id: Optional[str] = None
    local_data: Optional[str] = None
    cloud_data: Optional[str] = None
    local_modified_at: Optional[datetime] = None
    cloud_modified_at: Optional[datetime] = None
    resolution: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'conflict_type': self.conflict_type,
            'entity_type': self.entity_type,
            'local_entity_id': self.local_entity_id,
            'cloud_entity_id': self.cloud_entity_id,
            'local_data': self.local_data,
            'cloud_data': self.cloud_data,
            'local_modified_at': self.local_modified_at.isoformat() if self.local_modified_at else None,
            'cloud_modified_at': self.cloud_modified_at.isoformat() if self.cloud_modified_at else None,
            'resolution': self.resolution,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolved_by': self.resolved_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'notes': self.notes
        }


@dataclass
class SyncLog:
    """同步日志模型"""
    id: Optional[int] = None
    sync_direction: str = "local_to_cloud"
    entity_type: str = ""
    entity_id: Optional[int] = None
    operation: str = ""
    sync_time: datetime = field(default_factory=datetime.now)
    success: bool = True
    error_message: Optional[str] = None
    cloud_sync_id: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'sync_direction': self.sync_direction,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'operation': self.operation,
            'sync_time': self.sync_time.isoformat() if self.sync_time else None,
            'success': self.success,
            'error_message': self.error_message,
            'cloud_sync_id': self.cloud_sync_id
        }


@dataclass
class AnomalyDetectionRule:
    """异常检测规则模型（动态阈值）"""
    id: Optional[int] = None
    name: str = ""
    rule_type: str = ""
    category_id: Optional[int] = None
    account_id: Optional[int] = None
    
    # 阈值参数
    threshold_type: str = "static"
    static_threshold: Optional[float] = None
    standard_deviations: float = 3.0
    percentage_of_average: float = 3.0
    
    # 时间窗口
    time_window_days: int = 30
    min_samples: int = 5
    
    # 规则条件
    min_amount: float = 0.0
    max_amount: Optional[float] = None
    start_hour: Optional[int] = None
    end_hour: Optional[int] = None
    
    is_active: bool = True
    priority: int = 1
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    description: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'rule_type': self.rule_type,
            'category_id': self.category_id,
            'account_id': self.account_id,
            'threshold_type': self.threshold_type,
            'static_threshold': self.static_threshold,
            'standard_deviations': self.standard_deviations,
            'percentage_of_average': self.percentage_of_average,
            'time_window_days': self.time_window_days,
            'min_samples': self.min_samples,
            'min_amount': self.min_amount,
            'max_amount': self.max_amount,
            'start_hour': self.start_hour,
            'end_hour': self.end_hour,
            'is_active': self.is_active,
            'priority': self.priority,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'description': self.description
        }


@dataclass
class AnomalyIncident:
    """异常事件模型"""
    id: Optional[int] = None
    transaction_id: int = 0
    rule_id: Optional[int] = None
    anomaly_type: str = ""
    severity: str = "medium"
    confidence: float = 0.0
    detected_at: datetime = field(default_factory=datetime.now)
    is_reviewed: bool = False
    reviewed_by: Optional[int] = None
    reviewed_at: Optional[datetime] = None
    is_false_positive: bool = False
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'rule_id': self.rule_id,
            'anomaly_type': self.anomaly_type,
            'severity': self.severity,
            'confidence': self.confidence,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'is_reviewed': self.is_reviewed,
            'reviewed_by': self.reviewed_by,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'is_false_positive': self.is_false_positive,
            'notes': self.notes
        }


@dataclass
class TaxRecord:
    """税务记录模型"""
    id: Optional[int] = None
    transaction_id: Optional[int] = None
    tax_category: str = TaxCategory.OTHER.value
    tax_amount: float = 0.0
    tax_rate: float = 0.0
    taxable_amount: float = 0.0
    currency: str = "CNY"
    tax_date: Optional[datetime] = None
    filing_date: Optional[datetime] = None
    tax_authority: Optional[str] = None
    tax_reference: Optional[str] = None
    is_deductible: bool = False
    deduction_category: Optional[str] = None
    status: str = "pending"
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'tax_category': self.tax_category,
            'tax_amount': self.tax_amount,
            'tax_rate': self.tax_rate,
            'taxable_amount': self.taxable_amount,
            'currency': self.currency,
            'tax_date': self.tax_date.isoformat() if self.tax_date else None,
            'filing_date': self.filing_date.isoformat() if self.filing_date else None,
            'tax_authority': self.tax_authority,
            'tax_reference': self.tax_reference,
            'is_deductible': self.is_deductible,
            'deduction_category': self.deduction_category,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


@dataclass
class TripRecord:
    """差旅记录模型"""
    id: Optional[int] = None
    name: str = ""
    purpose: Optional[str] = None
    destination: Optional[str] = None
    status: str = TripStatus.PLANNING.value
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    budget_amount: float = 0.0
    actual_amount: float = 0.0
    currency: str = "CNY"
    advance_amount: float = 0.0
    reimbursement_status: str = "pending"
    reimbursement_amount: float = 0.0
    reimbursed_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'purpose': self.purpose,
            'destination': self.destination,
            'status': self.status,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'budget_amount': self.budget_amount,
            'actual_amount': self.actual_amount,
            'currency': self.currency,
            'advance_amount': self.advance_amount,
            'reimbursement_status': self.reimbursement_status,
            'reimbursement_amount': self.reimbursement_amount,
            'reimbursed_at': self.reimbursed_at.isoformat() if self.reimbursed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'notes': self.notes
        }


@dataclass
class TripExpense:
    """差旅费用模型"""
    id: Optional[int] = None
    trip_id: int = 0
    transaction_id: Optional[int] = None
    expense_type: str = ""
    amount: float = 0.0
    currency: str = "CNY"
    expense_date: Optional[datetime] = None
    description: Optional[str] = None
    merchant: Optional[str] = None
    location: Optional[str] = None
    is_reimbursable: bool = True
    receipt_path: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'trip_id': self.trip_id,
            'transaction_id': self.transaction_id,
            'expense_type': self.expense_type,
            'amount': self.amount,
            'currency': self.currency,
            'expense_date': self.expense_date.isoformat() if self.expense_date else None,
            'description': self.description,
            'merchant': self.merchant,
            'location': self.location,
            'is_reimbursable': self.is_reimbursable,
            'receipt_path': self.receipt_path,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class AASplit:
    """AA分摊模型"""
    id: Optional[int] = None
    name: str = ""
    total_amount: float = 0.0
    currency: str = "CNY"
    split_type: str = "equal"
    created_at: datetime = field(default_factory=datetime.now)
    settled_at: Optional[datetime] = None
    is_settled: bool = False
    payer_id: Optional[int] = None
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'total_amount': self.total_amount,
            'currency': self.currency,
            'split_type': self.split_type,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'settled_at': self.settled_at.isoformat() if self.settled_at else None,
            'is_settled': self.is_settled,
            'payer_id': self.payer_id,
            'notes': self.notes
        }


@dataclass
class AASplitParticipant:
    """AA分摊参与者模型"""
    id: Optional[int] = None
    split_id: int = 0
    user_id: Optional[int] = None
    participant_name: str = ""
    amount: float = 0.0
    percentage: float = 0.0
    weight: float = 1.0
    is_payer: bool = False
    paid_amount: float = 0.0
    owes_amount: float = 0.0
    is_settled: bool = False
    settled_at: Optional[datetime] = None
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'split_id': self.split_id,
            'user_id': self.user_id,
            'participant_name': self.participant_name,
            'amount': self.amount,
            'percentage': self.percentage,
            'weight': self.weight,
            'is_payer': self.is_payer,
            'paid_amount': self.paid_amount,
            'owes_amount': self.owes_amount,
            'is_settled': self.is_settled,
            'settled_at': self.settled_at.isoformat() if self.settled_at else None,
            'notes': self.notes
        }


@dataclass
class ConsumptionPrediction:
    """消费预测模型"""
    id: Optional[int] = None
    prediction_date: datetime = field(default_factory=datetime.now)
    target_month: int = 0
    target_year: int = 0
    category_id: Optional[int] = None
    predicted_amount: float = 0.0
    lower_bound: float = 0.0
    upper_bound: float = 0.0
    confidence: float = 0.0
    model_version: str = "1.0"
    training_data_points: int = 0
    historical_average: float = 0.0
    historical_trend: float = 0.0
    seasonal_factor: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'prediction_date': self.prediction_date.isoformat() if self.prediction_date else None,
            'target_month': self.target_month,
            'target_year': self.target_year,
            'category_id': self.category_id,
            'predicted_amount': self.predicted_amount,
            'lower_bound': self.lower_bound,
            'upper_bound': self.upper_bound,
            'confidence': self.confidence,
            'model_version': self.model_version,
            'training_data_points': self.training_data_points,
            'historical_average': self.historical_average,
            'historical_trend': self.historical_trend,
            'seasonal_factor': self.seasonal_factor,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


@dataclass
class PersonalizedSuggestion:
    """个性化建议模型"""
    id: Optional[int] = None
    suggestion_type: str = ""
    category_id: Optional[int] = None
    title: str = ""
    description: str = ""
    priority: int = 1
    confidence: float = 0.0
    suggested_action: Optional[str] = None
    estimated_impact: float = 0.0
    impact_unit: str = "CNY"
    is_read: bool = False
    is_dismissed: bool = False
    is_applied: bool = False
    applied_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    valid_until: Optional[datetime] = None
    metadata: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'suggestion_type': self.suggestion_type,
            'category_id': self.category_id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'confidence': self.confidence,
            'suggested_action': self.suggested_action,
            'estimated_impact': self.estimated_impact,
            'impact_unit': self.impact_unit,
            'is_read': self.is_read,
            'is_dismissed': self.is_dismissed,
            'is_applied': self.is_applied,
            'applied_at': self.applied_at.isoformat() if self.applied_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'valid_until': self.valid_until.isoformat() if self.valid_until else None,
            'metadata': self.metadata
        }


@dataclass
class DataMigrationLog:
    """数据迁移日志模型"""
    id: Optional[int] = None
    migration_type: str = ""
    source_version: str = ""
    target_version: str = ""
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    status: str = "running"
    records_processed: int = 0
    records_total: int = 0
    errors: int = 0
    error_details: Optional[str] = None
    backup_path: Optional[str] = None
    rollback_available: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'migration_type': self.migration_type,
            'source_version': self.source_version,
            'target_version': self.target_version,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'status': self.status,
            'records_processed': self.records_processed,
            'records_total': self.records_total,
            'errors': self.errors,
            'error_details': self.error_details,
            'backup_path': self.backup_path,
            'rollback_available': self.rollback_available,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'notes': self.notes
        }


@dataclass
class UserPreference:
    """用户偏好模型（无障碍设计）"""
    id: Optional[int] = None
    user_id: int = 0
    preference_key: str = ""
    preference_value: str = ""
    preference_type: str = "string"
    category: str = "general"
    description: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict:
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'preference_key': self.preference_key,
            'preference_value': self.preference_value,
            'preference_type': self.preference_type,
            'category': self.category,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
