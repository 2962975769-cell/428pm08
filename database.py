#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库管理模块
处理所有与数据库相关的操作
"""

import os
import sqlite3
import json
from datetime import datetime, timedelta
from contextlib import contextmanager
from cryptography.fernet import Fernet
import base64
import hashlib


class DatabaseManager:
    """数据库管理类"""
    
    def __init__(self, db_path=None):
        if db_path is None:
            # 默认数据库路径
            db_dir = os.path.join(os.path.expanduser("~"), ".finance_assistant")
            os.makedirs(db_dir, exist_ok=True)
            self.db_path = os.path.join(db_dir, "finance.db")
        else:
            self.db_path = db_path
        
        # 加密相关
        self._encryption_key = None
        self._cipher = None
        
        # 确保数据库连接
        self._connection = None
        self._ensure_database()
    
    def _ensure_database(self):
        """确保数据库存在且表结构正确"""
        if not os.path.exists(self.db_path):
            self._create_database()
        else:
            self._migrate_database()
    
    def _create_database(self):
        """创建数据库和表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 账户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                currency TEXT DEFAULT 'CNY',
                balance REAL DEFAULT 0.0,
                description TEXT,
                color TEXT DEFAULT '#2196F3',
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 分类表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,  -- 'income' 或 'expense'
                icon TEXT,
                color TEXT DEFAULT '#757575',
                parent_id INTEGER,
                is_default INTEGER DEFAULT 0,
                FOREIGN KEY (parent_id) REFERENCES categories (id)
            )
        ''')
        
        # 交易记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                category_id INTEGER,
                type TEXT NOT NULL,  -- 'income' 或 'expense'
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'CNY',
                description TEXT,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_flagged INTEGER DEFAULT 0,
                notes TEXT,
                attachment_path TEXT,
                FOREIGN KEY (account_id) REFERENCES accounts (id),
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # 预算表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budgets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category_id INTEGER,
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'CNY',
                period TEXT DEFAULT 'monthly',  -- 'daily', 'weekly', 'monthly', 'yearly'
                start_date DATE,
                end_date DATE,
                is_active INTEGER DEFAULT 1,
                alert_threshold REAL DEFAULT 0.8,  -- 80%时提醒
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories (id)
            )
        ''')
        
        # 用户表（用于家庭协作）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                display_name TEXT,
                role TEXT DEFAULT 'member',  -- 'owner', 'admin', 'member'
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 家庭组表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS family_groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                owner_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id) REFERENCES users (id)
            )
        ''')
        
        # 家庭组成员表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS family_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                role TEXT DEFAULT 'member',  -- 'owner', 'admin', 'member'
                can_add_transactions INTEGER DEFAULT 1,
                can_approve_transactions INTEGER DEFAULT 0,
                can_view_budgets INTEGER DEFAULT 1,
                can_manage_budgets INTEGER DEFAULT 0,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (group_id) REFERENCES family_groups (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 交易审批表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaction_approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_id INTEGER NOT NULL,
                requester_id INTEGER NOT NULL,
                approver_id INTEGER,
                status TEXT DEFAULT 'pending',  -- 'pending', 'approved', 'rejected'
                request_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                approval_time TIMESTAMP,
                notes TEXT,
                FOREIGN KEY (transaction_id) REFERENCES transactions (id),
                FOREIGN KEY (requester_id) REFERENCES users (id),
                FOREIGN KEY (approver_id) REFERENCES users (id)
            )
        ''')
        
        # 同步记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sync_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sync_type TEXT NOT NULL,  -- 'local_to_cloud', 'cloud_to_local', 'both'
                status TEXT DEFAULT 'success',
                sync_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                records_count INTEGER DEFAULT 0,
                error_message TEXT
            )
        ''')
        
        # 插入默认分类
        self._insert_default_categories(cursor)
        
        conn.commit()
        conn.close()
    
    def _insert_default_categories(self, cursor):
        """插入默认分类"""
        # 支出分类
        expense_categories = [
            ('餐饮', 'expense', '#F44336', None),
            ('交通', 'expense', '#FF9800', None),
            ('购物', 'expense', '#E91E63', None),
            ('娱乐', 'expense', '#9C27B0', None),
            ('医疗', 'expense', '#F44336', None),
            ('教育', 'expense', '#2196F3', None),
            ('住房', 'expense', '#795548', None),
            ('通讯', 'expense', '#607D8B', None),
            ('服装', 'expense', '#E91E63', None),
            ('美容', 'expense', '#9C27B0', None),
            ('运动', 'expense', '#4CAF50', None),
            ('旅行', 'expense', '#2196F3', None),
            ('礼物', 'expense', '#FF5722', None),
            ('投资', 'expense', '#009688', None),
            ('其他支出', 'expense', '#607D8B', None)
        ]
        
        # 收入分类
        income_categories = [
            ('工资', 'income', '#4CAF50', None),
            ('奖金', 'income', '#8BC34A', None),
            ('投资收益', 'income', '#009688', None),
            ('兼职收入', 'income', '#CDDC39', None),
            ('礼金', 'income', '#FF9800', None),
            ('其他收入', 'income', '#607D8B', None)
        ]
        
        # 插入分类
        for name, category_type, color, parent in expense_categories + income_categories:
            cursor.execute('''
                INSERT INTO categories (name, type, color, parent_id, is_default)
                VALUES (?, ?, ?, ?, 1)
            ''', (name, category_type, color, parent))
    
    def _migrate_database(self):
        """迁移数据库（如果需要）"""
        # 这里可以添加数据库迁移逻辑
        pass
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def execute_query(self, query, params=None):
        """执行查询语句"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            return cursor.fetchall()
    
    def execute_update(self, query, params=None):
        """执行更新语句"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor.lastrowid
    
    # 账户相关操作
    def get_all_accounts(self, active_only=True):
        """获取所有账户"""
        query = "SELECT * FROM accounts WHERE 1=1"
        params = []
        if active_only:
            query += " AND is_active = 1"
        query += " ORDER BY created_at DESC"
        return self.execute_query(query, params)
    
    def get_account_by_id(self, account_id):
        """根据ID获取账户"""
        query = "SELECT * FROM accounts WHERE id = ?"
        result = self.execute_query(query, (account_id,))
        return result[0] if result else None
    
    def create_account(self, name, account_type, currency='CNY', balance=0.0, 
                      description=None, color='#2196F3'):
        """创建账户"""
        query = '''
            INSERT INTO accounts (name, type, currency, balance, description, color)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        return self.execute_update(query, (name, account_type, currency, balance, description, color))
    
    def update_account(self, account_id, **kwargs):
        """更新账户"""
        allowed_fields = ['name', 'type', 'currency', 'balance', 'description', 'color', 'is_active']
        updates = []
        params = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")
                params.append(value)
        
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(account_id)
            query = f"UPDATE accounts SET {', '.join(updates)} WHERE id = ?"
            self.execute_update(query, params)
    
    def delete_account(self, account_id):
        """删除账户（软删除）"""
        self.update_account(account_id, is_active=0)
    
    # 分类相关操作
    def get_categories_by_type(self, category_type):
        """根据类型获取分类"""
        query = "SELECT * FROM categories WHERE type = ? ORDER BY name"
        return self.execute_query(query, (category_type,))
    
    def get_all_categories(self):
        """获取所有分类"""
        query = "SELECT * FROM categories ORDER BY type, name"
        return self.execute_query(query)
    
    def create_category(self, name, category_type, color='#757575', parent_id=None, is_default=0):
        """创建分类"""
        query = '''
            INSERT INTO categories (name, type, color, parent_id, is_default)
            VALUES (?, ?, ?, ?, ?)
        '''
        return self.execute_update(query, (name, category_type, color, parent_id, is_default))
    
    # 交易相关操作
    def get_transactions(self, account_id=None, category_id=None, start_date=None, end_date=None, 
                        transaction_type=None, limit=100):
        """获取交易记录"""
        query = '''
            SELECT t.*, a.name as account_name, c.name as category_name, c.color as category_color
            FROM transactions t
            LEFT JOIN accounts a ON t.account_id = a.id
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE 1=1
        '''
        params = []
        
        if account_id:
            query += " AND t.account_id = ?"
            params.append(account_id)
        
        if category_id:
            query += " AND t.category_id = ?"
            params.append(category_id)
        
        if start_date:
            query += " AND t.transaction_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND t.transaction_date <= ?"
            params.append(end_date)
        
        if transaction_type:
            query += " AND t.type = ?"
            params.append(transaction_type)
        
        query += " ORDER BY t.transaction_date DESC, t.created_at DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        return self.execute_query(query, params)
    
    def get_transaction_by_id(self, transaction_id):
        """根据ID获取交易"""
        query = '''
            SELECT t.*, a.name as account_name, c.name as category_name
            FROM transactions t
            LEFT JOIN accounts a ON t.account_id = a.id
            LEFT JOIN categories c ON t.category_id = c.id
            WHERE t.id = ?
        '''
        result = self.execute_query(query, (transaction_id,))
        return result[0] if result else None
    
    def create_transaction(self, account_id, transaction_type, amount, category_id=None, 
                          description=None, transaction_date=None, notes=None, attachment_path=None):
        """创建交易"""
        query = '''
            INSERT INTO transactions (
                account_id, category_id, type, amount, description, 
                transaction_date, notes, attachment_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        if transaction_date is None:
            transaction_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        transaction_id = self.execute_update(query, (
            account_id, category_id, transaction_type, amount, description,
            transaction_date, notes, attachment_path
        ))
        
        # 更新账户余额
        self._update_account_balance(account_id)
        
        return transaction_id
    
    def update_transaction(self, transaction_id, **kwargs):
        """更新交易"""
        allowed_fields = ['account_id', 'category_id', 'type', 'amount', 'description', 
                         'transaction_date', 'notes', 'attachment_path', 'is_flagged']
        updates = []
        params = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")
                params.append(value)
        
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(transaction_id)
            query = f"UPDATE transactions SET {', '.join(updates)} WHERE id = ?"
            self.execute_update(query, params)
            
            # 如果更改了账户或金额，重新计算余额
            if 'account_id' in kwargs or 'amount' in kwargs:
                # 获取交易信息
                transaction = self.get_transaction_by_id(transaction_id)
                if transaction:
                    self._update_account_balance(transaction['account_id'])
    
    def delete_transaction(self, transaction_id):
        """删除交易"""
        # 先获取交易信息以更新余额
        transaction = self.get_transaction_by_id(transaction_id)
        if transaction:
            account_id = transaction['account_id']
            query = "DELETE FROM transactions WHERE id = ?"
            self.execute_update(query, (transaction_id,))
            self._update_account_balance(account_id)
    
    def _update_account_balance(self, account_id):
        """更新账户余额"""
        # 计算收入总额
        income_query = '''
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE account_id = ? AND type = 'income'
        '''
        income_result = self.execute_query(income_query, (account_id,))
        total_income = income_result[0]['total'] if income_result else 0.0
        
        # 计算支出总额
        expense_query = '''
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE account_id = ? AND type = 'expense'
        '''
        expense_result = self.execute_query(expense_query, (account_id,))
        total_expense = expense_result[0]['total'] if expense_result else 0.0
        
        # 计算余额
        balance = total_income - total_expense
        
        # 更新账户
        self.update_account(account_id, balance=balance)
    
    # 预算相关操作
    def get_budgets(self, active_only=True):
        """获取预算"""
        query = '''
            SELECT b.*, c.name as category_name, c.color as category_color
            FROM budgets b
            LEFT JOIN categories c ON b.category_id = c.id
            WHERE 1=1
        '''
        params = []
        
        if active_only:
            query += " AND b.is_active = 1"
        
        query += " ORDER BY b.created_at DESC"
        return self.execute_query(query, params)
    
    def get_budget_by_id(self, budget_id):
        """根据ID获取预算"""
        query = '''
            SELECT b.*, c.name as category_name, c.color as category_color
            FROM budgets b
            LEFT JOIN categories c ON b.category_id = c.id
            WHERE b.id = ?
        '''
        result = self.execute_query(query, (budget_id,))
        return result[0] if result else None
    
    def create_budget(self, name, amount, category_id=None, currency='CNY', 
                      period='monthly', start_date=None, end_date=None, 
                      is_active=True, alert_threshold=0.8):
        """创建预算"""
        query = '''
            INSERT INTO budgets (
                name, category_id, amount, currency, period,
                start_date, end_date, is_active, alert_threshold
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        if start_date is None:
            # 默认从本月开始
            today = datetime.now()
            start_date = today.replace(day=1).strftime('%Y-%m-%d')
        
        if end_date is None and period == 'monthly':
            # 默认到本月结束
            today = datetime.now()
            if today.month == 12:
                end_date = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                end_date = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
            end_date = end_date.strftime('%Y-%m-%d')
        
        return self.execute_update(query, (
            name, category_id, amount, currency, period,
            start_date, end_date, 1 if is_active else 0, alert_threshold
        ))
    
    def update_budget(self, budget_id, **kwargs):
        """更新预算"""
        allowed_fields = ['name', 'category_id', 'amount', 'currency', 'period',
                         'start_date', 'end_date', 'is_active', 'alert_threshold']
        updates = []
        params = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")
                params.append(value)
        
        if updates:
            updates.append("updated_at = CURRENT_TIMESTAMP")
            params.append(budget_id)
            query = f"UPDATE budgets SET {', '.join(updates)} WHERE id = ?"
            self.execute_update(query, params)
    
    def get_budget_progress(self, budget_id):
        """获取预算进度"""
        budget = self.get_budget_by_id(budget_id)
        if not budget:
            return None
        
        # 获取当前周期内的支出
        start_date = budget['start_date']
        end_date = budget['end_date']
        category_id = budget['category_id']
        
        query = '''
            SELECT COALESCE(SUM(amount), 0) as total
            FROM transactions
            WHERE type = 'expense'
            AND transaction_date >= ?
            AND transaction_date <= ?
        '''
        params = [start_date, end_date]
        
        if category_id:
            query += " AND category_id = ?"
            params.append(category_id)
        
        result = self.execute_query(query, params)
        spent = result[0]['total'] if result else 0.0
        
        budget_amount = budget['amount']
        percentage = (spent / budget_amount * 100) if budget_amount > 0 else 0
        
        return {
            'budget_id': budget_id,
            'budget_name': budget['name'],
            'budget_amount': budget_amount,
            'spent': spent,
            'remaining': budget_amount - spent,
            'percentage': percentage,
            'alert_threshold': budget['alert_threshold'] * 100,
            'is_over_budget': spent > budget_amount,
            'is_near_budget': percentage >= (budget['alert_threshold'] * 100)
        }
    
    # 加密相关方法
    def set_encryption_key(self, password):
        """设置加密密钥"""
        # 使用密码生成加密密钥
        key = hashlib.sha256(password.encode()).digest()
        self._encryption_key = base64.urlsafe_b64encode(key)
        self._cipher = Fernet(self._encryption_key)
    
    def encrypt_data(self, data):
        """加密数据"""
        if self._cipher is None:
            raise ValueError("加密密钥未设置")
        
        if isinstance(data, str):
            data = data.encode()
        elif isinstance(data, dict):
            data = json.dumps(data).encode()
        
        return self._cipher.encrypt(data).decode()
    
    def decrypt_data(self, encrypted_data):
        """解密数据"""
        if self._cipher is None:
            raise ValueError("加密密钥未设置")
        
        decrypted = self._cipher.decrypt(encrypted_data.encode())
        try:
            return json.loads(decrypted.decode())
        except:
            return decrypted.decode()
    
    def close(self):
        """关闭数据库连接"""
        if self._connection:
            self._connection.close()
            self._connection = None


def init_database():
    """初始化数据库"""
    db = DatabaseManager()
    return db
