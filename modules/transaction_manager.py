#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易管理模块
处理交易记录的添加、编辑、删除和查看功能
支持智能识别（语音/图像识别）功能
"""

from datetime import datetime, timedelta
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QSplitter, QFrame, QGridLayout, QHeaderView,
    QDateEdit, QTimeEdit, QTabWidget, QScrollArea, QFileDialog,
    QRadioButton, QButtonGroup, QSpinBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate, QTime
from PyQt5.QtGui import QColor, QFont, QBrush

from models import Transaction, TransactionType, Account


class TransactionManagerWidget(QWidget):
    """交易管理部件"""
    
    transaction_added = pyqtSignal(object)
    transaction_updated = pyqtSignal()
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_transactions()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("交易记录")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.add_income_btn = QPushButton("添加收入")
        self.add_income_btn.setMinimumWidth(100)
        self.add_income_btn.setStyleSheet("background-color: #4CAF50;")
        self.add_income_btn.clicked.connect(lambda: self._add_transaction('income'))
        
        self.add_expense_btn = QPushButton("添加支出")
        self.add_expense_btn.setMinimumWidth(100)
        self.add_expense_btn.setStyleSheet("background-color: #F44336;")
        self.add_expense_btn.clicked.connect(lambda: self._add_transaction('expense'))
        
        self.smart_recognize_btn = QPushButton("智能识别")
        self.smart_recognize_btn.setMinimumWidth(100)
        self.smart_recognize_btn.setStyleSheet("background-color: #FF9800;")
        self.smart_recognize_btn.clicked.connect(self._smart_recognize)
        
        self.edit_btn = QPushButton("编辑")
        self.edit_btn.setMinimumWidth(80)
        self.edit_btn.clicked.connect(self._edit_transaction)
        
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setMinimumWidth(80)
        self.delete_btn.clicked.connect(self._delete_transaction)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(80)
        self.refresh_btn.clicked.connect(self._load_transactions)
        
        button_layout.addWidget(self.add_income_btn)
        button_layout.addWidget(self.add_expense_btn)
        button_layout.addWidget(self.smart_recognize_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 筛选条件
        filter_group = QGroupBox("筛选条件")
        filter_layout = QHBoxLayout(filter_group)
        filter_layout.setSpacing(10)
        
        # 交易类型
        type_label = QLabel("类型:")
        filter_layout.addWidget(type_label)
        
        self.type_filter = QComboBox()
        self.type_filter.addItem("全部", None)
        self.type_filter.addItem("收入", "income")
        self.type_filter.addItem("支出", "expense")
        self.type_filter.setMinimumWidth(80)
        self.type_filter.currentIndexChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.type_filter)
        
        # 账户筛选
        account_label = QLabel("账户:")
        filter_layout.addWidget(account_label)
        
        self.account_filter = QComboBox()
        self.account_filter.addItem("全部", None)
        self._load_accounts_to_filter()
        self.account_filter.setMinimumWidth(120)
        self.account_filter.currentIndexChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.account_filter)
        
        # 日期范围
        date_label = QLabel("日期:")
        filter_layout.addWidget(date_label)
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setMinimumWidth(100)
        self.start_date.dateChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.start_date)
        
        to_label = QLabel("至")
        filter_layout.addWidget(to_label)
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setMinimumWidth(100)
        self.end_date.dateChanged.connect(self._apply_filters)
        filter_layout.addWidget(self.end_date)
        
        # 快速筛选按钮
        quick_filter_layout = QHBoxLayout()
        
        today_btn = QPushButton("今天")
        today_btn.setMaximumWidth(60)
        today_btn.clicked.connect(self._filter_today)
        
        week_btn = QPushButton("本周")
        week_btn.setMaximumWidth(60)
        week_btn.clicked.connect(self._filter_week)
        
        month_btn = QPushButton("本月")
        month_btn.setMaximumWidth(60)
        month_btn.clicked.connect(self._filter_month)
        
        clear_btn = QPushButton("清除筛选")
        clear_btn.setMaximumWidth(80)
        clear_btn.clicked.connect(self._clear_filters)
        
        quick_filter_layout.addWidget(today_btn)
        quick_filter_layout.addWidget(week_btn)
        quick_filter_layout.addWidget(month_btn)
        quick_filter_layout.addWidget(clear_btn)
        quick_filter_layout.addStretch()
        
        filter_layout.addLayout(quick_filter_layout)
        
        layout.addWidget(filter_group)
        
        # 交易列表
        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(9)
        self.transaction_table.setHorizontalHeaderLabels([
            "ID", "日期", "类型", "账户", "分类", "金额", "描述", "标记", "备注"
        ])
        self.transaction_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.transaction_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.transaction_table.setSelectionMode(QTableWidget.SingleSelection)
        self.transaction_table.setAlternatingRowColors(True)
        self.transaction_table.verticalHeader().setVisible(False)
        self.transaction_table.doubleClicked.connect(self._edit_transaction)
        
        layout.addWidget(self.transaction_table)
        
        # 统计信息
        stats_group = QGroupBox("交易统计")
        stats_layout = QGridLayout(stats_group)
        
        # 总收入
        income_label = QLabel("总收入:")
        income_label.setStyleSheet("font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(income_label, 0, 0)
        
        self.income_value = QLabel("¥0.00")
        self.income_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.income_value, 0, 1)
        
        # 总支出
        expense_label = QLabel("总支出:")
        expense_label.setStyleSheet("font-weight: bold; color: #F44336;")
        stats_layout.addWidget(expense_label, 0, 2)
        
        self.expense_value = QLabel("¥0.00")
        self.expense_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.expense_value, 0, 3)
        
        # 净收入
        net_label = QLabel("净收入:")
        net_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(net_label, 0, 4)
        
        self.net_value = QLabel("¥0.00")
        self.net_value.setStyleSheet("font-size: 16px; font-weight: bold;")
        stats_layout.addWidget(self.net_value, 0, 5)
        
        # 交易笔数
        count_label = QLabel("交易笔数:")
        count_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(count_label, 1, 0)
        
        self.count_value = QLabel("0")
        self.count_value.setStyleSheet("font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.count_value, 1, 1)
        
        # 平均金额
        avg_label = QLabel("平均金额:")
        avg_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(avg_label, 1, 2)
        
        self.avg_value = QLabel("¥0.00")
        self.avg_value.setStyleSheet("font-size: 14px; font-weight: bold;")
        stats_layout.addWidget(self.avg_value, 1, 3)
        
        layout.addWidget(stats_group)
    
    def _load_accounts_to_filter(self):
        """加载账户到筛选器"""
        accounts = self.db_manager.get_all_accounts()
        for account in accounts:
            self.account_filter.addItem(account['name'], account['id'])
    
    def _load_transactions(self):
        """加载交易记录"""
        # 获取筛选条件
        transaction_type = self.type_filter.currentData()
        account_id = self.account_filter.currentData()
        start_date = self.start_date.date().toString(Qt.ISODate)
        end_date = self.end_date.date().toString(Qt.ISODate) + " 23:59:59"
        
        # 查询交易
        transactions = self.db_manager.get_transactions(
            account_id=account_id,
            transaction_type=transaction_type,
            start_date=start_date,
            end_date=end_date,
            limit=None
        )
        
        self.transaction_table.setRowCount(len(transactions))
        
        total_income = 0.0
        total_expense = 0.0
        count = 0
        
        for row, transaction in enumerate(transactions):
            # ID
            id_item = QTableWidgetItem(str(transaction['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.transaction_table.setItem(row, 0, id_item)
            
            # 日期
            date_str = str(transaction['transaction_date'])
            date_item = QTableWidgetItem(date_str[:19] if len(date_str) > 19 else date_str)
            self.transaction_table.setItem(row, 1, date_item)
            
            # 类型
            trans_type = transaction['type']
            type_text = "收入" if trans_type == "income" else "支出"
            type_item = QTableWidgetItem(type_text)
            type_item.setTextAlignment(Qt.AlignCenter)
            
            if trans_type == "income":
                type_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                type_item.setForeground(QBrush(QColor('#F44336')))
            
            self.transaction_table.setItem(row, 2, type_item)
            
            # 账户
            account_name = transaction['account_name'] or "未知账户"
            account_item = QTableWidgetItem(account_name)
            self.transaction_table.setItem(row, 3, account_item)
            
            # 分类
            category_name = transaction['category_name'] or "未分类"
            category_item = QTableWidgetItem(category_name)
            
            # 设置分类颜色
            category_color = transaction.get('category_color')
            if category_color:
                category_item.setForeground(QBrush(QColor(category_color)))
            
            self.transaction_table.setItem(row, 4, category_item)
            
            # 金额
            amount = float(transaction['amount'])
            amount_text = "¥{:,.2f}".format(amount)
            if trans_type == "income":
                amount_text = "+" + amount_text
            else:
                amount_text = "-" + amount_text
            
            amount_item = QTableWidgetItem(amount_text)
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            if trans_type == "income":
                amount_item.setForeground(QBrush(QColor('#4CAF50')))
                total_income += amount
            else:
                amount_item.setForeground(QBrush(QColor('#F44336')))
                total_expense += amount
            
            self.transaction_table.setItem(row, 5, amount_item)
            
            # 描述
            description = transaction['description'] or ""
            desc_item = QTableWidgetItem(description)
            self.transaction_table.setItem(row, 6, desc_item)
            
            # 标记
            is_flagged = bool(transaction['is_flagged'])
            flag_text = "已标记" if is_flagged else ""
            flag_item = QTableWidgetItem(flag_text)
            flag_item.setTextAlignment(Qt.AlignCenter)
            
            if is_flagged:
                flag_item.setForeground(QBrush(QColor('#FF9800')))
            
            self.transaction_table.setItem(row, 7, flag_item)
            
            # 备注
            notes = transaction['notes'] or ""
            notes_item = QTableWidgetItem(notes)
            self.transaction_table.setItem(row, 8, notes_item)
            
            count += 1
        
        # 更新统计信息
        net_income = total_income - total_expense
        avg_amount = (total_income + total_expense) / count if count > 0 else 0.0
        
        self.income_value.setText("¥{:,.2f}".format(total_income))
        self.expense_value.setText("¥{:,.2f}".format(total_expense))
        self.net_value.setText("¥{:,.2f}".format(net_income))
        
        # 设置净收入颜色
        if net_income >= 0:
            self.net_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        else:
            self.net_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        
        self.count_value.setText(str(count))
        self.avg_value.setText("¥{:,.2f}".format(avg_amount))
    
    def _apply_filters(self):
        """应用筛选条件"""
        self._load_transactions()
    
    def _filter_today(self):
        """筛选今天的交易"""
        today = QDate.currentDate()
        self.start_date.setDate(today)
        self.end_date.setDate(today)
    
    def _filter_week(self):
        """筛选本周的交易"""
        today = QDate.currentDate()
        week_start = today.addDays(-today.dayOfWeek() + 1)
        self.start_date.setDate(week_start)
        self.end_date.setDate(today)
    
    def _filter_month(self):
        """筛选本月的交易"""
        today = QDate.currentDate()
        month_start = QDate(today.year(), today.month(), 1)
        self.start_date.setDate(month_start)
        self.end_date.setDate(today)
    
    def _clear_filters(self):
        """清除筛选条件"""
        self.type_filter.setCurrentIndex(0)
        self.account_filter.setCurrentIndex(0)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.end_date.setDate(QDate.currentDate())
    
    def _get_selected_transaction_id(self):
        """获取选中的交易ID"""
        selected_rows = self.transaction_table.selectedItems()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        id_item = self.transaction_table.item(row, 0)
        if id_item:
            return int(id_item.text())
        
        return None
    
    def _add_transaction(self, transaction_type):
        """添加交易"""
        dialog = TransactionDialog(self.db_manager, self, transaction_type=transaction_type)
        if dialog.exec_() == QDialog.Accepted:
            # 发送交易添加信号
            transaction = dialog.get_transaction()
            if transaction:
                self.transaction_added.emit(transaction)
            
            self._load_transactions()
    
    def _edit_transaction(self):
        """编辑交易"""
        transaction_id = self._get_selected_transaction_id()
        if not transaction_id:
            QMessageBox.warning(self, "提示", "请先选择一个交易")
            return
        
        transaction = self.db_manager.get_transaction_by_id(transaction_id)
        if not transaction:
            QMessageBox.warning(self, "提示", "交易不存在")
            return
        
        dialog = TransactionDialog(self.db_manager, self, transaction=transaction)
        if dialog.exec_() == QDialog.Accepted:
            self._load_transactions()
            self.transaction_updated.emit()
    
    def _delete_transaction(self):
        """删除交易"""
        transaction_id = self._get_selected_transaction_id()
        if not transaction_id:
            QMessageBox.warning(self, "提示", "请先选择一个交易")
            return
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除这条交易吗？\n\n此操作不可撤销！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.delete_transaction(transaction_id)
            self._load_transactions()
            self.transaction_updated.emit()
            QMessageBox.information(self, "成功", "交易已删除")
    
    def _smart_recognize(self):
        """智能识别（语音/图像识别）"""
        dialog = SmartRecognizeDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_transactions()
            QMessageBox.information(self, "成功", "智能识别完成，交易已添加")


class TransactionDialog(QDialog):
    """交易对话框（添加/编辑）"""
    
    def __init__(self, db_manager, parent=None, transaction=None, transaction_type='expense'):
        super().__init__(parent)
        self.db_manager = db_manager
        self.transaction = transaction
        self.transaction_type = transaction_type
        self._result_transaction = None
        self._init_ui()
        
        if transaction:
            self._load_transaction_data()
    
    def _init_ui(self):
        """初始化UI"""
        if self.transaction:
            self.setWindowTitle("编辑交易")
        else:
            if self.transaction_type == 'income':
                self.setWindowTitle("添加收入")
            else:
                self.setWindowTitle("添加支出")
        
        self.setMinimumSize(500, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 交易类型选择（仅在添加时显示）
        if not self.transaction:
            type_group = QGroupBox("交易类型")
            type_layout = QHBoxLayout(type_group)
            
            self.income_radio = QRadioButton("收入")
            self.expense_radio = QRadioButton("支出")
            
            if self.transaction_type == 'income':
                self.income_radio.setChecked(True)
            else:
                self.expense_radio.setChecked(True)
            
            type_layout.addWidget(self.income_radio)
            type_layout.addWidget(self.expense_radio)
            type_layout.addStretch()
            
            layout.addWidget(type_group)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 账户
        self.account_combo = QComboBox()
        self.account_combo.setMinimumWidth(200)
        self._load_accounts()
        form_layout.addRow("账户:", self.account_combo)
        
        # 分类
        self.category_combo = QComboBox()
        self.category_combo.setMinimumWidth(200)
        self._load_categories()
        form_layout.addRow("分类:", self.category_combo)
        
        # 金额
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setSpecialValueText("¥0.00")
        self.amount_spin.setMinimumWidth(200)
        form_layout.addRow("金额:", self.amount_spin)
        
        # 日期
        date_layout = QHBoxLayout()
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(100)
        
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        self.time_edit.setMinimumWidth(80)
        
        date_layout.addWidget(self.date_edit)
        date_layout.addWidget(self.time_edit)
        date_layout.addStretch()
        
        form_layout.addRow("日期时间:", date_layout)
        
        # 描述
        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("请输入交易描述")
        form_layout.addRow("描述:", self.description_edit)
        
        # 备注
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("请输入备注（可选）")
        form_layout.addRow("备注:", self.notes_edit)
        
        # 标记
        self.flag_check = QPushButton("标记为异常交易")
        self.flag_check.setCheckable(True)
        form_layout.addRow("标记:", self.flag_check)
        
        # 附件
        attachment_layout = QHBoxLayout()
        
        self.attachment_edit = QLineEdit()
        self.attachment_edit.setPlaceholderText("选择附件（如发票、收据图片）")
        self.attachment_edit.setReadOnly(True)
        
        self.browse_btn = QPushButton("浏览...")
        self.browse_btn.clicked.connect(self._browse_attachment)
        
        attachment_layout.addWidget(self.attachment_edit)
        attachment_layout.addWidget(self.browse_btn)
        
        form_layout.addRow("附件:", attachment_layout)
        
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
        
        # 连接信号
        if hasattr(self, 'income_radio'):
            self.income_radio.toggled.connect(self._on_type_changed)
            self.expense_radio.toggled.connect(self._on_type_changed)
    
    def _load_accounts(self):
        """加载账户"""
        accounts = self.db_manager.get_all_accounts()
        for account in accounts:
            self.account_combo.addItem(account['name'], account['id'])
    
    def _load_categories(self):
        """加载分类"""
        self.category_combo.clear()
        
        # 根据交易类型加载分类
        if hasattr(self, 'income_radio') and self.income_radio.isChecked():
            category_type = 'income'
        elif hasattr(self, 'expense_radio') and self.expense_radio.isChecked():
            category_type = 'expense'
        elif self.transaction:
            category_type = self.transaction['type']
        else:
            category_type = 'expense'
        
        categories = self.db_manager.get_categories_by_type(category_type)
        for category in categories:
            self.category_combo.addItem(category['name'], category['id'])
    
    def _on_type_changed(self):
        """交易类型改变时更新分类"""
        self._load_categories()
    
    def _load_transaction_data(self):
        """加载交易数据"""
        if not self.transaction:
            return
        
        # 账户
        account_id = self.transaction['account_id']
        index = self.account_combo.findData(account_id)
        if index >= 0:
            self.account_combo.setCurrentIndex(index)
        
        # 分类
        category_id = self.transaction['category_id']
        if category_id:
            index = self.category_combo.findData(category_id)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
        
        # 金额
        self.amount_spin.setValue(float(self.transaction['amount']))
        
        # 日期时间
        transaction_date = self.transaction['transaction_date']
        if isinstance(transaction_date, str):
            # 解析日期字符串
            try:
                dt = datetime.fromisoformat(transaction_date.replace(' ', 'T'))
                self.date_edit.setDate(QDate(dt.year, dt.month, dt.day))
                self.time_edit.setTime(QTime(dt.hour, dt.minute, dt.second))
            except:
                pass
        
        # 描述
        description = self.transaction['description'] or ""
        self.description_edit.setText(description)
        
        # 备注
        notes = self.transaction['notes'] or ""
        self.notes_edit.setText(notes)
        
        # 标记
        is_flagged = bool(self.transaction['is_flagged'])
        self.flag_check.setChecked(is_flagged)
        
        # 附件
        attachment = self.transaction['attachment_path'] or ""
        self.attachment_edit.setText(attachment)
    
    def _browse_attachment(self):
        """浏览附件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择附件",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp);;所有文件 (*.*)"
        )
        
        if file_path:
            self.attachment_edit.setText(file_path)
    
    def _on_ok(self):
        """确定按钮点击"""
        # 验证
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的金额")
            self.amount_spin.setFocus()
            return
        
        if self.account_combo.currentData() is None:
            QMessageBox.warning(self, "提示", "请选择账户")
            self.account_combo.setFocus()
            return
        
        # 获取数据
        account_id = self.account_combo.currentData()
        category_id = self.category_combo.currentData()
        
        # 确定交易类型
        if self.transaction:
            transaction_type = self.transaction['type']
        elif self.income_radio.isChecked():
            transaction_type = 'income'
        else:
            transaction_type = 'expense'
        
        # 构建日期时间
        date = self.date_edit.date()
        time = self.time_edit.time()
        transaction_date = datetime(
            date.year(), date.month(), date.day(),
            time.hour(), time.minute(), time.second()
        ).isoformat().replace('T', ' ')
        
        description = self.description_edit.text().strip()
        notes = self.notes_edit.toPlainText().strip() or None
        is_flagged = self.flag_check.isChecked()
        attachment_path = self.attachment_edit.text() or None
        
        try:
            if self.transaction:
                # 更新交易
                self.db_manager.update_transaction(
                    self.transaction['id'],
                    account_id=account_id,
                    category_id=category_id,
                    type=transaction_type,
                    amount=amount,
                    description=description,
                    transaction_date=transaction_date,
                    notes=notes,
                    is_flagged=is_flagged,
                    attachment_path=attachment_path
                )
                QMessageBox.information(self, "成功", "交易更新成功")
            else:
                # 创建交易
                transaction_id = self.db_manager.create_transaction(
                    account_id=account_id,
                    transaction_type=transaction_type,
                    amount=amount,
                    category_id=category_id,
                    description=description,
                    transaction_date=transaction_date,
                    notes=notes,
                    attachment_path=attachment_path
                )
                
                # 获取创建的交易
                self._result_transaction = self.db_manager.get_transaction_by_id(transaction_id)
                
                QMessageBox.information(self, "成功", "交易添加成功")
            
            self.accept()
        
        except Exception as e:
            QMessageBox.warning(self, "错误", "操作失败: {}".format(str(e)))
    
    def get_transaction(self):
        """获取结果交易"""
        return self._result_transaction


class SmartRecognizeDialog(QDialog):
    """智能识别对话框（语音/图像识别）"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("智能识别记账")
        self.setMinimumSize(500, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 识别方式选择
        method_group = QGroupBox("识别方式")
        method_layout = QVBoxLayout(method_group)
        
        self.voice_radio = QRadioButton("语音识别（模拟）")
        self.voice_radio.setChecked(True)
        self.image_radio = QRadioButton("图像识别（模拟）")
        
        method_layout.addWidget(self.voice_radio)
        method_layout.addWidget(self.image_radio)
        
        layout.addWidget(method_group)
        
        # 语音识别区域
        self.voice_group = QGroupBox("语音输入")
        voice_layout = QVBoxLayout(self.voice_group)
        
        voice_label = QLabel("请输入语音识别的模拟文本（例如：\"今天午餐花了35元\"）：")
        voice_layout.addWidget(voice_label)
        
        self.voice_text = QTextEdit()
        self.voice_text.setMaximumHeight(80)
        self.voice_text.setPlaceholderText("例如：\n- 午餐花费35元\n- 收到工资5000元\n- 购物支出200元")
        voice_layout.addWidget(self.voice_text)
        
        self.voice_recognize_btn = QPushButton("开始识别")
        self.voice_recognize_btn.clicked.connect(self._recognize_voice)
        voice_layout.addWidget(self.voice_recognize_btn)
        
        layout.addWidget(self.voice_group)
        
        # 图像识别区域
        self.image_group = QGroupBox("图像识别")
        self.image_group.setVisible(False)
        image_layout = QVBoxLayout(self.image_group)
        
        image_label = QLabel("选择发票或收据图片：")
        image_layout.addWidget(image_label)
        
        image_input_layout = QHBoxLayout()
        self.image_path_edit = QLineEdit()
        self.image_path_edit.setReadOnly(True)
        self.image_browse_btn = QPushButton("浏览...")
        self.image_browse_btn.clicked.connect(self._browse_image)
        
        image_input_layout.addWidget(self.image_path_edit)
        image_input_layout.addWidget(self.image_browse_btn)
        
        image_layout.addLayout(image_input_layout)
        
        self.image_recognize_btn = QPushButton("开始识别")
        self.image_recognize_btn.clicked.connect(self._recognize_image)
        image_layout.addWidget(self.image_recognize_btn)
        
        layout.addWidget(self.image_group)
        
        # 识别结果
        result_group = QGroupBox("识别结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setPlaceholderText("识别结果将显示在这里...")
        result_layout.addWidget(self.result_text)
        
        layout.addWidget(result_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("添加交易")
        self.add_btn.setEnabled(False)
        self.add_btn.clicked.connect(self._add_transaction)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        # 连接信号
        self.voice_radio.toggled.connect(self._on_method_changed)
        self.image_radio.toggled.connect(self._on_method_changed)
        
        # 存储识别出的交易数据
        self._recognized_data = None
    
    def _on_method_changed(self):
        """识别方式改变"""
        if self.voice_radio.isChecked():
            self.voice_group.setVisible(True)
            self.image_group.setVisible(False)
        else:
            self.voice_group.setVisible(False)
            self.image_group.setVisible(True)
    
    def _browse_image(self):
        """浏览图片"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择图片",
            "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp);;所有文件 (*.*)"
        )
        
        if file_path:
            self.image_path_edit.setText(file_path)
    
    def _recognize_voice(self):
        """模拟语音识别"""
        text = self.voice_text.toPlainText().strip()
        if not text:
            QMessageBox.warning(self, "提示", "请输入语音识别文本")
            return
        
        # 简单的规则识别
        recognized = self._parse_text(text)
        
        if recognized:
            self._recognized_data = recognized
            self._display_result()
            self.add_btn.setEnabled(True)
        else:
            QMessageBox.warning(self, "提示", "无法识别该文本，请重新输入")
            self.result_text.setPlainText("识别失败：无法解析文本")
    
    def _recognize_image(self):
        """模拟图像识别"""
        image_path = self.image_path_edit.text().strip()
        if not image_path:
            QMessageBox.warning(self, "提示", "请选择图片文件")
            return
        
        # 模拟图像识别结果
        import random
        
        # 随机生成一个识别结果
        categories = ['餐饮', '交通', '购物', '娱乐']
        amounts = [25.5, 50.0, 128.0, 35.8, 99.9]
        descriptions = ['午餐', '打车', '超市购物', '电影票', '咖啡']
        
        recognized = {
            'type': 'expense',
            'amount': random.choice(amounts),
            'category': random.choice(categories),
            'description': random.choice(descriptions),
            'confidence': random.uniform(0.7, 0.95)
        }
        
        self._recognized_data = recognized
        self._display_result()
        self.add_btn.setEnabled(True)
    
    def _parse_text(self, text):
        """解析文本，识别交易信息"""
        import re
        
        text = text.lower()
        
        # 初始化
        recognized = {
            'type': 'expense',
            'amount': 0.0,
            'category': '其他支出',
            'description': '',
            'confidence': 0.5
        }
        
        # 识别收入/支出
        income_keywords = ['收入', '收到', '工资', '奖金', '赚了', '入账', '收益']
        expense_keywords = ['支出', '花费', '花了', '消费', '购买', '午餐', '晚餐', '早餐', '打车', '购物']
        
        for keyword in income_keywords:
            if keyword in text:
                recognized['type'] = 'income'
                recognized['confidence'] += 0.1
                break
        
        for keyword in expense_keywords:
            if keyword in text:
                recognized['type'] = 'expense'
                recognized['confidence'] += 0.1
                break
        
        # 识别金额
        amount_patterns = [
            r'(\d+(?:\.\d+)?)\s*元',
            r'(\d+(?:\.\d+)?)\s*块',
            r'(\d+(?:\.\d+)?)\s*rmb',
            r'(\d+(?:\.\d+)?)\s*¥',
        ]
        
        for pattern in amount_patterns:
            match = re.search(pattern, text)
            if match:
                recognized['amount'] = float(match.group(1))
                recognized['confidence'] += 0.2
                break
        
        # 识别分类
        category_mapping = {
            '餐饮': ['午餐', '晚餐', '早餐', '吃饭', '餐厅', '外卖', '咖啡'],
            '交通': ['打车', '公交', '地铁', '加油', '停车', '火车票', '机票'],
            '购物': ['购物', '购买', '超市', '商场', '网购', '淘宝'],
            '娱乐': ['电影', '游戏', 'KTV', '旅游', '娱乐'],
            '工资': ['工资', '薪水', '薪资'],
            '奖金': ['奖金', '奖励', '红包']
        }
        
        for category, keywords in category_mapping.items():
            for keyword in keywords:
                if keyword in text:
                    recognized['category'] = category
                    recognized['confidence'] += 0.1
                    break
        
        # 提取描述
        recognized['description'] = text
        
        # 验证
        if recognized['amount'] <= 0:
            return None
        
        return recognized
    
    def _display_result(self):
        """显示识别结果"""
        if not self._recognized_data:
            return
        
        data = self._recognized_data
        
        result_text = """识别结果：
━━━━━━━━━━━━━━━━━━━━
交易类型：{}
金额：¥{:.2f}
分类：{}
描述：{}
置信度：{:.1%}
━━━━━━━━━━━━━━━━━━━━
""".format(
            "收入" if data['type'] == 'income' else "支出",
            data['amount'],
            data['category'],
            data['description'],
            data['confidence']
        )
        
        self.result_text.setPlainText(result_text)
    
    def _add_transaction(self):
        """添加识别出的交易"""
        if not self._recognized_data:
            QMessageBox.warning(self, "提示", "没有识别出的交易")
            return
        
        data = self._recognized_data
        
        # 获取账户
        accounts = self.db_manager.get_all_accounts()
        if not accounts:
            QMessageBox.warning(self, "提示", "请先创建账户")
            return
        
        account_id = accounts[0]['id']
        
        # 获取分类
        categories = self.db_manager.get_categories_by_type(data['type'])
        category_id = None
        
        for category in categories:
            if category['name'] == data['category']:
                category_id = category['id']
                break
        
        # 如果没找到对应分类，使用第一个
        if not category_id and categories:
            category_id = categories[0]['id']
        
        try:
            # 创建交易
            self.db_manager.create_transaction(
                account_id=account_id,
                transaction_type=data['type'],
                amount=data['amount'],
                category_id=category_id,
                description=data['description']
            )
            
            self.accept()
        
        except Exception as e:
            QMessageBox.warning(self, "错误", "添加交易失败: {}".format(str(e)))
