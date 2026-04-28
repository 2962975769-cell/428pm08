#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
转账管理模块
支持多币种汇率处理、账户间转账、投资账户联动
"""

from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QDateEdit, QTimeEdit, QTabWidget
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate, QTime
from PyQt5.QtGui import QColor, QFont, QBrush

from models import Transfer, TransferStatus, ExchangeRate, AccountType


class TransferManagerWidget(QWidget):
    """转账管理部件"""
    
    transfer_completed = pyqtSignal(object)
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_transfers()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("转账管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 说明
        desc_label = QLabel("支持多币种转账、汇率自动计算、投资账户联动")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.new_transfer_btn = QPushButton("新建转账")
        self.new_transfer_btn.setMinimumWidth(120)
        self.new_transfer_btn.clicked.connect(self._new_transfer)
        
        self.exchange_rate_btn = QPushButton("汇率管理")
        self.exchange_rate_btn.setMinimumWidth(120)
        self.exchange_rate_btn.clicked.connect(self._manage_exchange_rates)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(100)
        self.refresh_btn.clicked.connect(self._load_transfers)
        
        button_layout.addWidget(self.new_transfer_btn)
        button_layout.addWidget(self.exchange_rate_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 转账列表
        transfer_group = QGroupBox("转账记录")
        transfer_layout = QVBoxLayout(transfer_group)
        
        self.transfer_table = QTableWidget()
        self.transfer_table.setColumnCount(10)
        self.transfer_table.setHorizontalHeaderLabels([
            "ID", "日期", "转出账户", "转入账户", "转出金额", 
            "转入金额", "汇率", "手续费", "状态", "描述"
        ])
        self.transfer_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.transfer_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.transfer_table.setAlternatingRowColors(True)
        self.transfer_table.verticalHeader().setVisible(False)
        
        transfer_layout.addWidget(self.transfer_table)
        
        layout.addWidget(transfer_group)
        
        # 汇率概览
        rate_group = QGroupBox("当前汇率概览")
        rate_layout = QHBoxLayout(rate_group)
        
        # 主要货币对
        self.rate_labels = {}
        
        main_currencies = [
            ('USD', '美元'),
            ('EUR', '欧元'),
            ('GBP', '英镑'),
            ('JPY', '日元')
        ]
        
        for code, name in main_currencies:
            rate_frame = QGroupBox(f"CNY → {name}")
            rate_frame.setMaximumWidth(150)
            rate_frame_layout = QVBoxLayout(rate_frame)
            
            rate_label = QLabel("1.0000")
            rate_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3;")
            rate_label.setAlignment(Qt.AlignCenter)
            rate_frame_layout.addWidget(rate_label)
            
            self.rate_labels[code] = rate_label
            rate_layout.addWidget(rate_frame)
        
        rate_layout.addStretch()
        layout.addWidget(rate_group)
    
    def _load_transfers(self):
        """加载转账记录"""
        # 模拟数据
        # 实际项目中从数据库加载
        transfers = [
            {
                'id': 1,
                'date': '2026-04-28 10:30:00',
                'from_account': '现金账户',
                'to_account': '工商银行',
                'from_amount': 5000.0,
                'to_amount': 5000.0,
                'from_currency': 'CNY',
                'to_currency': 'CNY',
                'exchange_rate': 1.0,
                'fee': 0.0,
                'status': 'completed',
                'description': '转入工资卡'
            },
            {
                'id': 2,
                'date': '2026-04-27 14:15:00',
                'from_account': '工商银行',
                'to_account': '美元账户',
                'from_amount': 7000.0,
                'to_amount': 972.22,
                'from_currency': 'CNY',
                'to_currency': 'USD',
                'exchange_rate': 7.20,
                'fee': 10.0,
                'status': 'completed',
                'description': '购汇美元'
            },
            {
                'id': 3,
                'date': '2026-04-26 09:00:00',
                'from_account': '工商银行',
                'to_account': '股票投资',
                'from_amount': 10000.0,
                'to_amount': 10000.0,
                'from_currency': 'CNY',
                'to_currency': 'CNY',
                'exchange_rate': 1.0,
                'fee': 5.0,
                'status': 'completed',
                'description': '转入投资账户购买股票'
            }
        ]
        
        self.transfer_table.setRowCount(len(transfers))
        
        status_colors = {
            'completed': ('已完成', '#4CAF50'),
            'pending': ('处理中', '#FF9800'),
            'failed': ('失败', '#F44336'),
            'cancelled': ('已取消', '#9E9E9E')
        }
        
        for row, transfer in enumerate(transfers):
            # ID
            id_item = QTableWidgetItem(str(transfer['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.transfer_table.setItem(row, 0, id_item)
            
            # 日期
            date_item = QTableWidgetItem(transfer['date'])
            self.transfer_table.setItem(row, 1, date_item)
            
            # 转出账户
            from_item = QTableWidgetItem(f"{transfer['from_account']} ({transfer['from_currency']})")
            self.transfer_table.setItem(row, 2, from_item)
            
            # 转入账户
            to_item = QTableWidgetItem(f"{transfer['to_account']} ({transfer['to_currency']})")
            self.transfer_table.setItem(row, 3, to_item)
            
            # 转出金额
            from_amount_item = QTableWidgetItem(f"{transfer['from_currency']} {transfer['from_amount']:,.2f}")
            from_amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.transfer_table.setItem(row, 4, from_amount_item)
            
            # 转入金额
            to_amount_item = QTableWidgetItem(f"{transfer['to_currency']} {transfer['to_amount']:,.2f}")
            to_amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            to_amount_item.setForeground(QBrush(QColor('#4CAF50')))
            self.transfer_table.setItem(row, 5, to_amount_item)
            
            # 汇率
            rate_item = QTableWidgetItem(f"{transfer['exchange_rate']:.4f}")
            rate_item.setTextAlignment(Qt.AlignCenter)
            self.transfer_table.setItem(row, 6, rate_item)
            
            # 手续费
            fee_item = QTableWidgetItem(f"¥{transfer['fee']:.2f}" if transfer['fee'] > 0 else "-")
            fee_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if transfer['fee'] > 0:
                fee_item.setForeground(QBrush(QColor('#F44336')))
            self.transfer_table.setItem(row, 7, fee_item)
            
            # 状态
            status_text, status_color = status_colors.get(transfer['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.transfer_table.setItem(row, 8, status_item)
            
            # 描述
            desc_item = QTableWidgetItem(transfer['description'] or "")
            self.transfer_table.setItem(row, 9, desc_item)
        
        # 更新汇率显示
        self._update_rate_display()
    
    def _update_rate_display(self):
        """更新汇率显示"""
        # 模拟汇率数据
        rates = {
            'USD': 7.20,
            'EUR': 7.80,
            'GBP': 9.10,
            'JPY': 0.048
        }
        
        for code, rate in rates.items():
            if code in self.rate_labels:
                cny_amount = 1.0 / rate
                self.rate_labels[code].setText(f"{cny_amount:.4f}")
    
    def _new_transfer(self):
        """新建转账"""
        dialog = TransferDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_transfers()
            QMessageBox.information(self, "成功", "转账已完成")
    
    def _manage_exchange_rates(self):
        """管理汇率"""
        dialog = ExchangeRateDialog(self.db_manager, self)
        dialog.exec_()
        self._update_rate_display()


class TransferDialog(QDialog):
    """转账对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("新建转账")
        self.setMinimumSize(500, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 转账信息
        info_group = QGroupBox("转账信息")
        form_layout = QFormLayout(info_group)
        
        # 转出账户
        from_account_label = QLabel("转出账户:")
        from_account_label.setStyleSheet("font-weight: bold;")
        
        self.from_account_combo = QComboBox()
        self.from_account_combo.setMinimumWidth(200)
        
        # 模拟账户数据
        accounts = [
            (1, '现金账户', 'CNY', 'cash'),
            (2, '工商银行', 'CNY', 'bank'),
            (3, '招商银行信用卡', 'CNY', 'credit_card'),
            (4, '美元账户', 'USD', 'bank'),
            (5, '股票投资', 'CNY', 'investment'),
            (6, '基金投资', 'CNY', 'investment')
        ]
        
        for acc_id, name, currency, acc_type in accounts:
            self.from_account_combo.addItem(f"{name} ({currency})", (acc_id, currency))
        
        form_layout.addRow(from_account_label, self.from_account_combo)
        
        # 转入账户
        to_account_label = QLabel("转入账户:")
        to_account_label.setStyleSheet("font-weight: bold;")
        
        self.to_account_combo = QComboBox()
        self.to_account_combo.setMinimumWidth(200)
        
        for acc_id, name, currency, acc_type in accounts:
            self.to_account_combo.addItem(f"{name} ({currency})", (acc_id, currency))
        
        # 默认选择不同的账户
        if self.to_account_combo.count() > 1:
            self.to_account_combo.setCurrentIndex(1)
        
        form_layout.addRow(to_account_label, self.to_account_combo)
        
        # 转出金额
        amount_label = QLabel("转出金额:")
        amount_label.setStyleSheet("font-weight: bold;")
        
        amount_layout = QHBoxLayout()
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setMinimumWidth(150)
        
        amount_layout.addWidget(self.amount_spin)
        amount_layout.addStretch()
        
        form_layout.addRow(amount_label, amount_layout)
        
        # 汇率信息（仅当币种不同时显示）
        rate_group = QGroupBox("汇率信息")
        rate_form = QFormLayout(rate_group)
        
        self.rate_label = QLabel("1 CNY = 1.0000 CNY")
        self.rate_label.setStyleSheet("color: #2196F3; font-weight: bold;")
        rate_form.addRow("汇率:", self.rate_label)
        
        # 预计到账金额
        self.expected_label = QLabel("预计到账金额: 0.00")
        self.expected_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        rate_form.addRow("预计到账:", self.expected_label)
        
        # 手续费
        self.fee_label = QLabel("手续费: ¥0.00")
        self.fee_label.setStyleSheet("color: #F44336;")
        rate_form.addRow("手续费:", self.fee_label)
        
        form_layout.addRow(rate_group)
        
        # 日期时间
        datetime_label = QLabel("转账时间:")
        datetime_label.setStyleSheet("font-weight: bold;")
        
        datetime_layout = QHBoxLayout()
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime.currentTime())
        
        datetime_layout.addWidget(self.date_edit)
        datetime_layout.addWidget(self.time_edit)
        datetime_layout.addStretch()
        
        form_layout.addRow(datetime_label, datetime_layout)
        
        # 描述
        desc_label = QLabel("描述:")
        desc_label.setStyleSheet("font-weight: bold;")
        
        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("请输入转账描述（可选）")
        form_layout.addRow(desc_label, self.desc_edit)
        
        layout.addWidget(info_group)
        
        # 投资联动选项
        investment_group = QGroupBox("投资账户选项")
        investment_layout = QVBoxLayout(investment_group)
        
        self.investment_check = QCheckBox("自动创建投资交易（转入投资账户时）")
        self.investment_check.setChecked(True)
        investment_layout.addWidget(self.investment_check)
        
        investment_desc = QLabel("当转入账户为投资账户时，自动记录投资买入交易")
        investment_desc.setStyleSheet("color: #666666; font-size: 12px;")
        investment_layout.addWidget(investment_desc)
        
        layout.addWidget(investment_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认转账")
        self.confirm_btn.setMinimumWidth(100)
        self.confirm_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_transfer)
        
        self.preview_btn = QPushButton("预览")
        self.preview_btn.setMinimumWidth(80)
        self.preview_btn.clicked.connect(self._preview_transfer)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.preview_btn)
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        # 连接信号
        self.from_account_combo.currentIndexChanged.connect(self._update_rate_info)
        self.to_account_combo.currentIndexChanged.connect(self._update_rate_info)
        self.amount_spin.valueChanged.connect(self._update_rate_info)
        
        # 初始更新
        self._update_rate_info()
    
    def _update_rate_info(self):
        """更新汇率信息"""
        from_data = self.from_account_combo.currentData()
        to_data = self.to_account_combo.currentData()
        
        if not from_data or not to_data:
            return
        
        from_id, from_currency = from_data
        to_id, to_currency = to_data
        
        # 模拟汇率
        rates = {
            'CNY': {'USD': 7.20, 'EUR': 7.80, 'GBP': 9.10, 'JPY': 0.048, 'CNY': 1.0},
            'USD': {'CNY': 0.1389, 'EUR': 1.08, 'CNY': 0.1389, 'USD': 1.0},
            'EUR': {'CNY': 0.1282, 'USD': 0.926, 'EUR': 1.0},
            'GBP': {'CNY': 0.1099, 'GBP': 1.0},
            'JPY': {'CNY': 20.83, 'JPY': 1.0}
        }
        
        # 获取汇率
        if from_currency == to_currency:
            exchange_rate = 1.0
            fee = 0.0
        else:
            # 查找汇率
            if from_currency in rates and to_currency in rates[from_currency]:
                exchange_rate = rates[from_currency][to_currency]
            else:
                # 反向查找
                if to_currency in rates and from_currency in rates[to_currency]:
                    exchange_rate = 1.0 / rates[to_currency][from_currency]
                else:
                    exchange_rate = 1.0
            
            # 手续费
            amount = self.amount_spin.value()
            fee = max(amount * 0.001, 2.0)  # 0.1%手续费，最低2元
        
        # 更新显示
        if from_currency == to_currency:
            self.rate_label.setText(f"1 {from_currency} = 1.0000 {to_currency} (同币种)")
        else:
            self.rate_label.setText(f"1 {from_currency} = {exchange_rate:.4f} {to_currency}")
        
        # 计算到账金额
        amount = self.amount_spin.value()
        if from_currency == to_currency:
            to_amount = amount
        else:
            # 转换金额
            to_amount = amount / exchange_rate
        
        self.expected_label.setText(f"预计到账金额: {to_amount:,.2f} {to_currency}")
        
        # 手续费
        self.fee_label.setText(f"手续费: ¥{fee:,.2f}")
    
    def _preview_transfer(self):
        """预览转账"""
        from_data = self.from_account_combo.currentData()
        to_data = self.to_account_combo.currentData()
        
        if not from_data or not to_data:
            QMessageBox.warning(self, "提示", "请选择转出和转入账户")
            return
        
        from_id, from_currency = from_data
        to_id, to_currency = to_data
        
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的转账金额")
            return
        
        # 构建预览信息
        preview_text = f"""
转账预览
━━━━━━━━━━━━━━━━━━━━━━━━

转出账户: {self.from_account_combo.currentText()}
转入账户: {self.to_account_combo.currentText()}
转出金额: {from_currency} {amount:,.2f}

汇率信息:
{self.rate_label.text()}

预计到账: {self.expected_label.text().replace('预计到账金额: ', '')}
{self.fee_label.text()}

转账时间: {self.date_edit.date().toString(Qt.ISODate)} {self.time_edit.time().toString("HH:mm")}
描述: {self.desc_edit.text() or '无'}
━━━━━━━━━━━━━━━━━━━━━━━━
        """
        
        QMessageBox.information(self, "转账预览", preview_text)
    
    def _confirm_transfer(self):
        """确认转账"""
        from_data = self.from_account_combo.currentData()
        to_data = self.to_account_combo.currentData()
        
        if not from_data or not to_data:
            QMessageBox.warning(self, "提示", "请选择转出和转入账户")
            return
        
        from_id, from_currency = from_data
        to_id, to_currency = to_data
        
        # 不能转账给自己
        if from_id == to_id:
            QMessageBox.warning(self, "提示", "转出账户和转入账户不能相同")
            return
        
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的转账金额")
            return
        
        # 确认对话框
        reply = QMessageBox.question(
            self,
            "确认转账",
            f"确认执行以下转账？\n\n"
            f"转出: {self.from_account_combo.currentText()} - {from_currency} {amount:,.2f}\n"
            f"转入: {self.to_account_combo.currentText()}\n"
            f"{self.fee_label.text()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 执行转账
            # 实际项目中这里会更新数据库
            self.accept()
            QMessageBox.information(self, "成功", "转账已完成")


class ExchangeRateDialog(QDialog):
    """汇率管理对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("汇率管理")
        self.setMinimumSize(600, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("管理货币汇率，用于多币种转账和账户余额换算")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 汇率列表
        rate_group = QGroupBox("汇率列表 (1 CNY = ?)")
        rate_layout = QVBoxLayout(rate_group)
        
        self.rate_table = QTableWidget()
        self.rate_table.setColumnCount(5)
        self.rate_table.setHorizontalHeaderLabels([
            "货币代码", "货币名称", "当前汇率", "更新时间", "操作"
        ])
        self.rate_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rate_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rate_table.setAlternatingRowColors(True)
        self.rate_table.verticalHeader().setVisible(False)
        
        rate_layout.addWidget(self.rate_table)
        
        layout.addWidget(rate_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.add_rate_btn = QPushButton("添加汇率")
        self.add_rate_btn.setMinimumWidth(100)
        self.add_rate_btn.clicked.connect(self._add_rate)
        
        self.edit_rate_btn = QPushButton("编辑汇率")
        self.edit_rate_btn.setMinimumWidth(100)
        self.edit_rate_btn.clicked.connect(self._edit_rate)
        
        self.refresh_btn = QPushButton("从网络更新")
        self.refresh_btn.setMinimumWidth(120)
        self.refresh_btn.clicked.connect(self._update_from_network)
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.setMinimumWidth(80)
        self.close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(self.add_rate_btn)
        button_layout.addWidget(self.edit_rate_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
        
        # 加载数据
        self._load_rates()
    
    def _load_rates(self):
        """加载汇率数据"""
        # 模拟汇率数据
        rates = [
            {
                'code': 'USD',
                'name': '美元',
                'rate': 7.20,
                'reverse_rate': 0.1389,
                'updated': '2026-04-28 09:00:00'
            },
            {
                'code': 'EUR',
                'name': '欧元',
                'rate': 7.80,
                'reverse_rate': 0.1282,
                'updated': '2026-04-28 09:00:00'
            },
            {
                'code': 'GBP',
                'name': '英镑',
                'rate': 9.10,
                'reverse_rate': 0.1099,
                'updated': '2026-04-28 09:00:00'
            },
            {
                'code': 'JPY',
                'name': '日元',
                'rate': 0.048,
                'reverse_rate': 20.8333,
                'updated': '2026-04-28 09:00:00'
            },
            {
                'code': 'HKD',
                'name': '港币',
                'rate': 0.92,
                'reverse_rate': 1.0870,
                'updated': '2026-04-28 09:00:00'
            }
        ]
        
        self.rate_table.setRowCount(len(rates))
        
        for row, rate in enumerate(rates):
            # 货币代码
            code_item = QTableWidgetItem(rate['code'])
            code_item.setTextAlignment(Qt.AlignCenter)
            code_item.setForeground(QBrush(QColor('#2196F3')))
            self.rate_table.setItem(row, 0, code_item)
            
            # 货币名称
            name_item = QTableWidgetItem(rate['name'])
            self.rate_table.setItem(row, 1, name_item)
            
            # 当前汇率（显示1 CNY = ? 外币）
            rate_item = QTableWidgetItem(f"1 CNY = {rate['reverse_rate']:.4f} {rate['code']}")
            rate_item.setTextAlignment(Qt.AlignCenter)
            rate_item.setForeground(QBrush(QColor('#4CAF50')))
            self.rate_table.setItem(row, 2, rate_item)
            
            # 更新时间
            updated_item = QTableWidgetItem(rate['updated'])
            self.rate_table.setItem(row, 3, updated_item)
            
            # 操作
            action_item = QTableWidgetItem("编辑")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QBrush(QColor('#2196F3')))
            self.rate_table.setItem(row, 4, action_item)
    
    def _add_rate(self):
        """添加汇率"""
        dialog = RateEditDialog(self, "添加汇率")
        if dialog.exec_() == QDialog.Accepted:
            self._load_rates()
    
    def _edit_rate(self):
        """编辑汇率"""
        selected_rows = self.rate_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个汇率")
            return
        
        row = selected_rows[0].row()
        code_item = self.rate_table.item(row, 0)
        code = code_item.text() if code_item else ""
        
        dialog = RateEditDialog(self, f"编辑汇率 - {code}")
        if dialog.exec_() == QDialog.Accepted:
            self._load_rates()
    
    def _update_from_network(self):
        """从网络更新汇率"""
        reply = QMessageBox.question(
            self,
            "确认更新",
            "确定要从网络获取最新汇率吗？\n\n此功能需要网络连接。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            # 模拟从网络更新
            QMessageBox.information(self, "成功", "汇率已更新为最新数据")
            self._load_rates()


class RateEditDialog(QDialog):
    """汇率编辑对话框"""
    
    def __init__(self, parent=None, title="编辑汇率"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setMinimumSize(400, 300)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        form_layout = QFormLayout()
        
        # 货币代码
        currency_label = QLabel("货币代码:")
        currency_label.setStyleSheet("font-weight: bold;")
        
        self.currency_combo = QComboBox()
        currencies = [
            ('USD', '美元'),
            ('EUR', '欧元'),
            ('GBP', '英镑'),
            ('JPY', '日元'),
            ('HKD', '港币'),
            ('AUD', '澳元'),
            ('CAD', '加元')
        ]
        
        for code, name in currencies:
            self.currency_combo.addItem(f"{code} - {name}", code)
        
        form_layout.addRow(currency_label, self.currency_combo)
        
        # 汇率（1 CNY = ? 外币）
        rate_label = QLabel("汇率 (1 CNY = ?):")
        rate_label.setStyleSheet("font-weight: bold;")
        
        rate_layout = QHBoxLayout()
        
        self.rate_spin = QDoubleSpinBox()
        self.rate_spin.setRange(0.0001, 10000)
        self.rate_spin.setDecimals(4)
        self.rate_spin.setSingleStep(0.0001)
        
        rate_layout.addWidget(self.rate_spin)
        rate_layout.addStretch()
        
        form_layout.addRow(rate_label, rate_layout)
        
        # 反向汇率（自动计算）
        reverse_label = QLabel("反向汇率 (1 外币 = ? CNY):")
        reverse_label.setStyleSheet("font-weight: bold;")
        
        self.reverse_label = QLabel("自动计算")
        self.reverse_label.setStyleSheet("color: #666666;")
        form_layout.addRow(reverse_label, self.reverse_label)
        
        # 备注
        note_label = QLabel("备注:")
        note_label.setStyleSheet("font-weight: bold;")
        
        self.note_edit = QLineEdit()
        self.note_edit.setPlaceholderText("可选")
        form_layout.addRow(note_label, self.note_edit)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        # 连接信号
        self.rate_spin.valueChanged.connect(self._update_reverse_rate)
        self.currency_combo.currentIndexChanged.connect(self._update_reverse_rate)
        
        # 初始更新
        self._update_reverse_rate()
    
    def _update_reverse_rate(self):
        """更新反向汇率"""
        rate = self.rate_spin.value()
        if rate > 0:
            reverse_rate = 1.0 / rate
            currency = self.currency_combo.currentData() or "外币"
            self.reverse_label.setText(f"1 {currency} = {reverse_rate:.4f} CNY")
        else:
            self.reverse_label.setText("无效汇率")
