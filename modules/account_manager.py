#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
账户管理模块
处理多账户和多币种管理功能
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QSplitter, QFrame, QGridLayout, QHeaderView
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QBrush

from models import Account, AccountType


class AccountManagerWidget(QWidget):
    """账户管理部件"""
    
    account_updated = pyqtSignal()
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_accounts()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("账户管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.add_btn = QPushButton("添加账户")
        self.add_btn.setMinimumWidth(100)
        self.add_btn.clicked.connect(self._add_account)
        
        self.edit_btn = QPushButton("编辑账户")
        self.edit_btn.setMinimumWidth(100)
        self.edit_btn.clicked.connect(self._edit_account)
        
        self.delete_btn = QPushButton("删除账户")
        self.delete_btn.setMinimumWidth(100)
        self.delete_btn.clicked.connect(self._delete_account)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(100)
        self.refresh_btn.clicked.connect(self._load_accounts)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 账户列表
        self.account_table = QTableWidget()
        self.account_table.setColumnCount(8)
        self.account_table.setHorizontalHeaderLabels([
            "ID", "账户名称", "账户类型", "币种", "余额", "描述", "状态", "创建时间"
        ])
        self.account_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.account_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.account_table.setSelectionMode(QTableWidget.SingleSelection)
        self.account_table.setAlternatingRowColors(True)
        self.account_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.account_table)
        
        # 账户统计信息
        stats_group = QGroupBox("账户统计")
        stats_layout = QGridLayout(stats_group)
        
        # 总余额
        total_balance_label = QLabel("总余额:")
        total_balance_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(total_balance_label, 0, 0)
        
        self.total_balance_value = QLabel("¥0.00")
        self.total_balance_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.total_balance_value, 0, 1)
        
        # 账户数量
        account_count_label = QLabel("账户数量:")
        account_count_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(account_count_label, 0, 2)
        
        self.account_count_value = QLabel("0")
        self.account_count_value.setStyleSheet("font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.account_count_value, 0, 3)
        
        # 活跃账户
        active_label = QLabel("活跃账户:")
        active_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(active_label, 1, 0)
        
        self.active_value = QLabel("0")
        self.active_value.setStyleSheet("font-size: 14px; font-weight: bold; color: #2196F3;")
        stats_layout.addWidget(self.active_value, 1, 1)
        
        # 非活跃账户
        inactive_label = QLabel("非活跃账户:")
        inactive_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(inactive_label, 1, 2)
        
        self.inactive_value = QLabel("0")
        self.inactive_value.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.inactive_value, 1, 3)
        
        layout.addWidget(stats_group)
    
    def _load_accounts(self):
        """加载账户列表"""
        accounts = self.db_manager.get_all_accounts(active_only=False)
        
        self.account_table.setRowCount(len(accounts))
        
        total_balance = 0.0
        active_count = 0
        inactive_count = 0
        
        account_types = {
            'cash': '现金',
            'bank': '银行卡',
            'credit_card': '信用卡',
            'investment': '投资账户',
            'other': '其他'
        }
        
        for row, account in enumerate(accounts):
            # ID
            id_item = QTableWidgetItem(str(account['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.account_table.setItem(row, 0, id_item)
            
            # 账户名称
            name_item = QTableWidgetItem(account['name'])
            # 设置颜色
            color = QColor(account['color'])
            name_item.setForeground(QBrush(color))
            self.account_table.setItem(row, 1, name_item)
            
            # 账户类型
            type_text = account_types.get(account['type'], account['type'])
            type_item = QTableWidgetItem(type_text)
            self.account_table.setItem(row, 2, type_item)
            
            # 币种
            currency_item = QTableWidgetItem(account['currency'])
            self.account_table.setItem(row, 3, currency_item)
            
            # 余额
            balance = float(account['balance'])
            balance_item = QTableWidgetItem("¥{:,.2f}".format(balance))
            balance_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            # 根据余额正负设置颜色
            if balance >= 0:
                balance_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                balance_item.setForeground(QBrush(QColor('#F44336')))
            
            self.account_table.setItem(row, 4, balance_item)
            
            # 描述
            description = account['description'] or ""
            desc_item = QTableWidgetItem(description)
            self.account_table.setItem(row, 5, desc_item)
            
            # 状态
            is_active = bool(account['is_active'])
            status_text = "活跃" if is_active else "非活跃"
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if is_active:
                status_item.setForeground(QBrush(QColor('#2196F3')))
                active_count += 1
            else:
                status_item.setForeground(QBrush(QColor('#F44336')))
                inactive_count += 1
            
            self.account_table.setItem(row, 6, status_item)
            
            # 创建时间
            created_at = account['created_at']
            date_item = QTableWidgetItem(str(created_at))
            self.account_table.setItem(row, 7, date_item)
            
            # 计算总余额
            if is_active:
                total_balance += balance
        
        # 更新统计信息
        self.total_balance_value.setText("¥{:,.2f}".format(total_balance))
        self.account_count_value.setText(str(len(accounts)))
        self.active_value.setText(str(active_count))
        self.inactive_value.setText(str(inactive_count))
    
    def _get_selected_account_id(self):
        """获取选中的账户ID"""
        selected_rows = self.account_table.selectedItems()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        id_item = self.account_table.item(row, 0)
        if id_item:
            return int(id_item.text())
        
        return None
    
    def _add_account(self):
        """添加账户"""
        dialog = AccountDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_accounts()
            self.account_updated.emit()
    
    def _edit_account(self):
        """编辑账户"""
        account_id = self._get_selected_account_id()
        if not account_id:
            QMessageBox.warning(self, "提示", "请先选择一个账户")
            return
        
        account = self.db_manager.get_account_by_id(account_id)
        if not account:
            QMessageBox.warning(self, "提示", "账户不存在")
            return
        
        dialog = AccountDialog(self.db_manager, self, account)
        if dialog.exec_() == QDialog.Accepted:
            self._load_accounts()
            self.account_updated.emit()
    
    def _delete_account(self):
        """删除账户（软删除）"""
        account_id = self._get_selected_account_id()
        if not account_id:
            QMessageBox.warning(self, "提示", "请先选择一个账户")
            return
        
        account = self.db_manager.get_account_by_id(account_id)
        if not account:
            QMessageBox.warning(self, "提示", "账户不存在")
            return
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除账户 \"{}\" 吗？\n\n注意：这是软删除，账户数据仍会保留。".format(account['name']),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.delete_account(account_id)
            self._load_accounts()
            self.account_updated.emit()
            QMessageBox.information(self, "成功", "账户已删除")
    
    def refresh_accounts(self):
        """刷新账户列表"""
        self._load_accounts()


class AccountDialog(QDialog):
    """账户对话框（添加/编辑）"""
    
    def __init__(self, db_manager, parent=None, account=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.account = account
        self._init_ui()
        
        if account:
            self._load_account_data()
    
    def _init_ui(self):
        """初始化UI"""
        if self.account:
            self.setWindowTitle("编辑账户")
        else:
            self.setWindowTitle("添加账户")
        
        self.setMinimumSize(400, 350)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 账户名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入账户名称")
        form_layout.addRow("账户名称:", self.name_edit)
        
        # 账户类型
        self.type_combo = QComboBox()
        account_types = [
            ('cash', '现金'),
            ('bank', '银行卡'),
            ('credit_card', '信用卡'),
            ('investment', '投资账户'),
            ('other', '其他')
        ]
        
        for value, label in account_types:
            self.type_combo.addItem(label, value)
        
        form_layout.addRow("账户类型:", self.type_combo)
        
        # 币种
        self.currency_combo = QComboBox()
        currencies = [
            ('CNY', '人民币 (¥)'),
            ('USD', '美元 ($)'),
            ('EUR', '欧元 (€)'),
            ('GBP', '英镑 (£)'),
            ('JPY', '日元 (¥)'),
            ('HKD', '港币 (HK$)')
        ]
        
        for value, label in currencies:
            self.currency_combo.addItem(label, value)
        
        form_layout.addRow("币种:", self.currency_combo)
        
        # 初始余额
        self.balance_spin = QDoubleSpinBox()
        self.balance_spin.setRange(-1000000000, 1000000000)
        self.balance_spin.setDecimals(2)
        self.balance_spin.setPrefix("¥")
        self.balance_spin.setSpecialValueText("¥0.00")
        form_layout.addRow("初始余额:", self.balance_spin)
        
        # 账户颜色
        self.color_combo = QComboBox()
        colors = [
            ('#2196F3', '蓝色'),
            ('#4CAF50', '绿色'),
            ('#F44336', '红色'),
            ('#FF9800', '橙色'),
            ('#9C27B0', '紫色'),
            ('#E91E63', '粉色'),
            ('#00BCD4', '青色'),
            ('#795548', '棕色'),
            ('#607D8B', '灰色')
        ]
        
        for value, label in colors:
            self.color_combo.addItem(label, value)
        
        form_layout.addRow("账户颜色:", self.color_combo)
        
        # 描述
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        self.description_edit.setPlaceholderText("请输入账户描述（可选）")
        form_layout.addRow("描述:", self.description_edit)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self._on_ok)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _load_account_data(self):
        """加载账户数据"""
        if not self.account:
            return
        
        # 名称
        self.name_edit.setText(self.account['name'])
        
        # 类型
        type_value = self.account['type']
        index = self.type_combo.findData(type_value)
        if index >= 0:
            self.type_combo.setCurrentIndex(index)
        
        # 币种
        currency_value = self.account['currency']
        index = self.currency_combo.findData(currency_value)
        if index >= 0:
            self.currency_combo.setCurrentIndex(index)
        
        # 余额
        self.balance_spin.setValue(float(self.account['balance']))
        
        # 颜色
        color_value = self.account['color']
        index = self.color_combo.findData(color_value)
        if index >= 0:
            self.color_combo.setCurrentIndex(index)
        
        # 描述
        description = self.account['description'] or ""
        self.description_edit.setText(description)
    
    def _on_ok(self):
        """确定按钮点击"""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入账户名称")
            self.name_edit.setFocus()
            return
        
        # 获取表单数据
        account_type = self.type_combo.currentData()
        currency = self.currency_combo.currentData()
        balance = self.balance_spin.value()
        color = self.color_combo.currentData()
        description = self.description_edit.toPlainText().strip() or None
        
        try:
            if self.account:
                # 更新账户
                self.db_manager.update_account(
                    self.account['id'],
                    name=name,
                    type=account_type,
                    currency=currency,
                    balance=balance,
                    color=color,
                    description=description
                )
                QMessageBox.information(self, "成功", "账户更新成功")
            else:
                # 创建账户
                self.db_manager.create_account(
                    name=name,
                    account_type=account_type,
                    currency=currency,
                    balance=balance,
                    description=description,
                    color=color
                )
                QMessageBox.information(self, "成功", "账户添加成功")
            
            self.accept()
        
        except Exception as e:
            QMessageBox.warning(self, "错误", "操作失败: {}".format(str(e)))
