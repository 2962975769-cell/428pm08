#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预算管理模块
实现动态预算控制与超支预警功能
"""

from datetime import datetime, timedelta
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QSplitter, QFrame, QGridLayout, QHeaderView,
    QDateEdit, QProgressBar, QScrollArea, QSlider, QSpinBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QColor, QFont, QBrush, QLinearGradient, QPainter

from models import Budget, BudgetPeriod, BudgetProgress


class BudgetManagerWidget(QWidget):
    """预算管理部件"""
    
    budget_updated = pyqtSignal()
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_budgets()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("预算管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.add_btn = QPushButton("添加预算")
        self.add_btn.setMinimumWidth(100)
        self.add_btn.clicked.connect(self._add_budget)
        
        self.edit_btn = QPushButton("编辑预算")
        self.edit_btn.setMinimumWidth(100)
        self.edit_btn.clicked.connect(self._edit_budget)
        
        self.delete_btn = QPushButton("删除预算")
        self.delete_btn.setMinimumWidth(100)
        self.delete_btn.clicked.connect(self._delete_budget)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.setMinimumWidth(100)
        self.refresh_btn.clicked.connect(self._load_budgets)
        
        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 预算概览
        overview_group = QGroupBox("预算概览")
        overview_layout = QVBoxLayout(overview_group)
        
        # 预算进度条区域
        self.progress_scroll = QScrollArea()
        self.progress_scroll.setWidgetResizable(True)
        self.progress_scroll.setMaximumHeight(300)
        
        self.progress_widget = QWidget()
        self.progress_layout = QVBoxLayout(self.progress_widget)
        self.progress_layout.setSpacing(10)
        self.progress_layout.setAlignment(Qt.AlignTop)
        
        self.progress_scroll.setWidget(self.progress_widget)
        overview_layout.addWidget(self.progress_scroll)
        
        layout.addWidget(overview_group)
        
        # 预算列表
        budget_group = QGroupBox("预算列表")
        budget_layout = QVBoxLayout(budget_group)
        
        self.budget_table = QTableWidget()
        self.budget_table.setColumnCount(9)
        self.budget_table.setHorizontalHeaderLabels([
            "ID", "预算名称", "分类", "预算金额", "已花费", "剩余", "进度", "周期", "状态"
        ])
        self.budget_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.budget_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.budget_table.setSelectionMode(QTableWidget.SingleSelection)
        self.budget_table.setAlternatingRowColors(True)
        self.budget_table.verticalHeader().setVisible(False)
        
        budget_layout.addWidget(self.budget_table)
        
        layout.addWidget(budget_group)
        
        # 统计信息
        stats_group = QGroupBox("预算统计")
        stats_layout = QGridLayout(stats_group)
        
        # 总预算
        total_budget_label = QLabel("总预算:")
        total_budget_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(total_budget_label, 0, 0)
        
        self.total_budget_value = QLabel("¥0.00")
        self.total_budget_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        stats_layout.addWidget(self.total_budget_value, 0, 1)
        
        # 已花费
        spent_label = QLabel("已花费:")
        spent_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(spent_label, 0, 2)
        
        self.spent_value = QLabel("¥0.00")
        self.spent_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.spent_value, 0, 3)
        
        # 剩余
        remaining_label = QLabel("剩余:")
        remaining_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(remaining_label, 0, 4)
        
        self.remaining_value = QLabel("¥0.00")
        self.remaining_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.remaining_value, 0, 5)
        
        # 超支预算
        over_label = QLabel("超支预算:")
        over_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(over_label, 1, 0)
        
        self.over_value = QLabel("0")
        self.over_value.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.over_value, 1, 1)
        
        # 预警预算
        warning_label = QLabel("预警预算:")
        warning_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(warning_label, 1, 2)
        
        self.warning_value = QLabel("0")
        self.warning_value.setStyleSheet("font-size: 14px; font-weight: bold; color: #FF9800;")
        stats_layout.addWidget(self.warning_value, 1, 3)
        
        # 正常预算
        normal_label = QLabel("正常预算:")
        normal_label.setStyleSheet("font-weight: bold;")
        stats_layout.addWidget(normal_label, 1, 4)
        
        self.normal_value = QLabel("0")
        self.normal_value.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.normal_value, 1, 5)
        
        layout.addWidget(stats_group)
    
    def _load_budgets(self):
        """加载预算列表"""
        budgets = self.db_manager.get_budgets(active_only=False)
        
        self.budget_table.setRowCount(len(budgets))
        
        # 统计数据
        total_budget = 0.0
        total_spent = 0.0
        over_count = 0
        warning_count = 0
        normal_count = 0
        
        # 清除进度条
        while self.progress_layout.count():
            item = self.progress_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        period_mapping = {
            'daily': '每日',
            'weekly': '每周',
            'monthly': '每月',
            'yearly': '每年'
        }
        
        for row, budget in enumerate(budgets):
            # 获取预算进度
            progress = self.db_manager.get_budget_progress(budget['id'])
            
            if not progress:
                continue
            
            # 更新统计
            total_budget += progress['budget_amount']
            total_spent += progress['spent']
            
            if progress['is_over_budget']:
                over_count += 1
            elif progress['is_near_budget']:
                warning_count += 1
            else:
                normal_count += 1
            
            # ID
            id_item = QTableWidgetItem(str(budget['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.budget_table.setItem(row, 0, id_item)
            
            # 预算名称
            name_item = QTableWidgetItem(budget['name'])
            self.budget_table.setItem(row, 1, name_item)
            
            # 分类
            category_name = budget.get('category_name') or "全部"
            category_item = QTableWidgetItem(category_name)
            
            # 设置分类颜色
            category_color = budget.get('category_color')
            if category_color:
                category_item.setForeground(QBrush(QColor(category_color)))
            
            self.budget_table.setItem(row, 2, category_item)
            
            # 预算金额
            budget_amount = progress['budget_amount']
            budget_item = QTableWidgetItem("¥{:,.2f}".format(budget_amount))
            budget_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.budget_table.setItem(row, 3, budget_item)
            
            # 已花费
            spent = progress['spent']
            spent_item = QTableWidgetItem("¥{:,.2f}".format(spent))
            spent_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            if progress['is_over_budget']:
                spent_item.setForeground(QBrush(QColor('#F44336')))
            
            self.budget_table.setItem(row, 4, spent_item)
            
            # 剩余
            remaining = progress['remaining']
            remaining_item = QTableWidgetItem("¥{:,.2f}".format(remaining))
            remaining_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            if remaining >= 0:
                remaining_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                remaining_item.setForeground(QBrush(QColor('#F44336')))
            
            self.budget_table.setItem(row, 5, remaining_item)
            
            # 进度
            percentage = progress['percentage']
            progress_item = QTableWidgetItem("{:.1f}%".format(percentage))
            progress_item.setTextAlignment(Qt.AlignCenter)
            
            if progress['is_over_budget']:
                progress_item.setForeground(QBrush(QColor('#F44336')))
            elif progress['is_near_budget']:
                progress_item.setForeground(QBrush(QColor('#FF9800')))
            else:
                progress_item.setForeground(QBrush(QColor('#4CAF50')))
            
            self.budget_table.setItem(row, 6, progress_item)
            
            # 周期
            period = budget['period']
            period_text = period_mapping.get(period, period)
            period_item = QTableWidgetItem(period_text)
            period_item.setTextAlignment(Qt.AlignCenter)
            self.budget_table.setItem(row, 7, period_item)
            
            # 状态
            is_active = bool(budget['is_active'])
            status_text = "活跃" if is_active else "停用"
            
            # 添加预警状态
            if is_active:
                if progress['is_over_budget']:
                    status_text += " (超支!)"
                elif progress['is_near_budget']:
                    status_text += " (预警)"
            
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if not is_active:
                status_item.setForeground(QBrush(QColor('#9E9E9E')))
            elif progress['is_over_budget']:
                status_item.setForeground(QBrush(QColor('#F44336')))
            elif progress['is_near_budget']:
                status_item.setForeground(QBrush(QColor('#FF9800')))
            
            self.budget_table.setItem(row, 8, status_item)
            
            # 创建进度条
            self._create_progress_bar(progress, budget)
        
        # 更新统计
        total_remaining = total_budget - total_spent
        
        self.total_budget_value.setText("¥{:,.2f}".format(total_budget))
        self.spent_value.setText("¥{:,.2f}".format(total_spent))
        self.remaining_value.setText("¥{:,.2f}".format(total_remaining))
        
        if total_remaining >= 0:
            self.remaining_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        else:
            self.remaining_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        
        self.over_value.setText(str(over_count))
        self.warning_value.setText(str(warning_count))
        self.normal_value.setText(str(normal_count))
    
    def _create_progress_bar(self, progress, budget):
        """创建进度条"""
        progress_widget = QWidget()
        layout = QVBoxLayout(progress_widget)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(5)
        
        # 标题行
        header_layout = QHBoxLayout()
        
        name_label = QLabel(budget['name'])
        name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        header_layout.addWidget(name_label)
        
        category_name = budget.get('category_name') or "全部"
        category_label = QLabel("({})".format(category_name))
        category_label.setStyleSheet("color: #666666;")
        header_layout.addWidget(category_label)
        
        header_layout.addStretch()
        
        # 金额信息
        amount_label = QLabel("¥{:,.2f} / ¥{:,.2f}".format(
            progress['spent'], progress['budget_amount']
        ))
        amount_label.setStyleSheet("font-weight: bold;")
        header_layout.addWidget(amount_label)
        
        layout.addLayout(header_layout)
        
        # 进度条
        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(int(min(progress['percentage'], 100)))
        progress_bar.setTextVisible(True)
        progress_bar.setFormat("%.1f%%" % progress['percentage'])
        progress_bar.setMinimumHeight(25)
        
        # 设置颜色
        if progress['is_over_budget']:
            # 超支 - 红色
            progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    text-align: center;
                    background-color: #f0f0f0;
                }
                QProgressBar::chunk {
                    background-color: #F44336;
                    border-radius: 4px;
                }
            """)
        elif progress['is_near_budget']:
            # 预警 - 橙色
            progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    text-align: center;
                    background-color: #f0f0f0;
                }
                QProgressBar::chunk {
                    background-color: #FF9800;
                    border-radius: 4px;
                }
            """)
        else:
            # 正常 - 绿色
            progress_bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #ddd;
                    border-radius: 5px;
                    text-align: center;
                    background-color: #f0f0f0;
                }
                QProgressBar::chunk {
                    background-color: #4CAF50;
                    border-radius: 4px;
                }
            """)
        
        layout.addWidget(progress_bar)
        
        # 剩余信息
        footer_layout = QHBoxLayout()
        
        remaining = progress['remaining']
        if remaining >= 0:
            remaining_text = "剩余: ¥{:,.2f}".format(remaining)
            remaining_color = "#4CAF50"
        else:
            remaining_text = "超支: ¥{:,.2f}".format(abs(remaining))
            remaining_color = "#F44336"
        
        remaining_label = QLabel(remaining_text)
        remaining_label.setStyleSheet("color: {}; font-weight: bold;".format(remaining_color))
        footer_layout.addWidget(remaining_label)
        
        # 预警阈值
        threshold_text = "预警阈值: {:.0f}%".format(progress['alert_threshold'])
        threshold_label = QLabel(threshold_text)
        threshold_label.setStyleSheet("color: #666666;")
        footer_layout.addWidget(threshold_label)
        
        footer_layout.addStretch()
        
        layout.addLayout(footer_layout)
        
        # 添加分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        layout.addWidget(line)
        
        self.progress_layout.addWidget(progress_widget)
    
    def _get_selected_budget_id(self):
        """获取选中的预算ID"""
        selected_rows = self.budget_table.selectedItems()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        id_item = self.budget_table.item(row, 0)
        if id_item:
            return int(id_item.text())
        
        return None
    
    def _add_budget(self):
        """添加预算"""
        dialog = BudgetDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_budgets()
            self.budget_updated.emit()
    
    def _edit_budget(self):
        """编辑预算"""
        budget_id = self._get_selected_budget_id()
        if not budget_id:
            QMessageBox.warning(self, "提示", "请先选择一个预算")
            return
        
        budget = self.db_manager.get_budget_by_id(budget_id)
        if not budget:
            QMessageBox.warning(self, "提示", "预算不存在")
            return
        
        dialog = BudgetDialog(self.db_manager, self, budget)
        if dialog.exec_() == QDialog.Accepted:
            self._load_budgets()
            self.budget_updated.emit()
    
    def _delete_budget(self):
        """删除预算"""
        budget_id = self._get_selected_budget_id()
        if not budget_id:
            QMessageBox.warning(self, "提示", "请先选择一个预算")
            return
        
        budget = self.db_manager.get_budget_by_id(budget_id)
        if not budget:
            QMessageBox.warning(self, "提示", "预算不存在")
            return
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除预算 \"{}\" 吗？".format(budget['name']),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.update_budget(budget_id, is_active=False)
            self._load_budgets()
            self.budget_updated.emit()
            QMessageBox.information(self, "成功", "预算已删除")
    
    def check_budget_alerts(self, transaction):
        """检查预算预警（添加交易后调用）"""
        if transaction['type'] != 'expense':
            return
        
        # 获取所有活跃预算
        budgets = self.db_manager.get_budgets(active_only=True)
        
        for budget in budgets:
            # 检查是否是相关分类
            budget_category_id = budget.get('category_id')
            transaction_category_id = transaction.get('category_id')
            
            # 如果预算没有指定分类，或者分类匹配
            if budget_category_id is None or budget_category_id == transaction_category_id:
                progress = self.db_manager.get_budget_progress(budget['id'])
                
                if progress:
                    # 检查是否超支或达到预警阈值
                    if progress['is_over_budget']:
                        QMessageBox.warning(
                            self,
                            "预算超支预警!",
                            "预算 \"{}\" 已超支!\n\n预算金额: ¥{:,.2f}\n已花费: ¥{:,.2f}\n超支: ¥{:,.2f}".format(
                                budget['name'],
                                progress['budget_amount'],
                                progress['spent'],
                                abs(progress['remaining'])
                            )
                        )
                    elif progress['is_near_budget']:
                        QMessageBox.warning(
                            self,
                            "预算预警",
                            "预算 \"{}\" 已达到预警阈值 ({:.0f}%)!\n\n当前进度: {:.1f}%\n剩余: ¥{:,.2f}".format(
                                budget['name'],
                                progress['alert_threshold'],
                                progress['percentage'],
                                progress['remaining']
                            )
                        )


class BudgetDialog(QDialog):
    """预算对话框（添加/编辑）"""
    
    def __init__(self, db_manager, parent=None, budget=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.budget = budget
        self._init_ui()
        
        if budget:
            self._load_budget_data()
    
    def _init_ui(self):
        """初始化UI"""
        if self.budget:
            self.setWindowTitle("编辑预算")
        else:
            self.setWindowTitle("添加预算")
        
        self.setMinimumSize(450, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 预算名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入预算名称")
        form_layout.addRow("预算名称:", self.name_edit)
        
        # 分类
        self.category_combo = QComboBox()
        self.category_combo.addItem("全部分类", None)
        self._load_categories()
        form_layout.addRow("分类:", self.category_combo)
        
        # 预算金额
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setSpecialValueText("¥0.00")
        form_layout.addRow("预算金额:", self.amount_spin)
        
        # 周期
        self.period_combo = QComboBox()
        periods = [
            ('daily', '每日'),
            ('weekly', '每周'),
            ('monthly', '每月'),
            ('yearly', '每年')
        ]
        
        for value, label in periods:
            self.period_combo.addItem(label, value)
        
        # 默认选中每月
        index = self.period_combo.findData('monthly')
        if index >= 0:
            self.period_combo.setCurrentIndex(index)
        
        form_layout.addRow("周期:", self.period_combo)
        
        # 日期范围
        date_layout = QHBoxLayout()
        
        start_label = QLabel("开始日期:")
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-QDate.currentDate().day() + 1))
        
        end_label = QLabel("结束日期:")
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        
        # 默认结束日期为当月最后一天
        today = QDate.currentDate()
        if today.month() == 12:
            end_date = QDate(today.year() + 1, 1, 1).addDays(-1)
        else:
            end_date = QDate(today.year(), today.month() + 1, 1).addDays(-1)
        self.end_date.setDate(end_date)
        
        date_layout.addWidget(start_label)
        date_layout.addWidget(self.start_date)
        date_layout.addWidget(end_label)
        date_layout.addWidget(self.end_date)
        date_layout.addStretch()
        
        form_layout.addRow("日期范围:", date_layout)
        
        # 预警阈值
        threshold_layout = QHBoxLayout()
        
        threshold_label = QLabel("预警阈值:")
        self.threshold_spin = QSpinBox()
        self.threshold_spin.setRange(1, 100)
        self.threshold_spin.setValue(80)
        self.threshold_spin.setSuffix("%")
        
        threshold_desc = QLabel("(达到此比例时预警)")
        threshold_desc.setStyleSheet("color: #666666;")
        
        threshold_layout.addWidget(threshold_label)
        threshold_layout.addWidget(self.threshold_spin)
        threshold_layout.addWidget(threshold_desc)
        threshold_layout.addStretch()
        
        form_layout.addRow("", threshold_layout)
        
        # 是否活跃
        self.active_check = QPushButton("启用预算")
        self.active_check.setCheckable(True)
        self.active_check.setChecked(True)
        form_layout.addRow("状态:", self.active_check)
        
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
    
    def _load_categories(self):
        """加载分类"""
        # 加载支出分类
        categories = self.db_manager.get_categories_by_type('expense')
        for category in categories:
            self.category_combo.addItem(category['name'], category['id'])
    
    def _load_budget_data(self):
        """加载预算数据"""
        if not self.budget:
            return
        
        # 名称
        self.name_edit.setText(self.budget['name'])
        
        # 分类
        category_id = self.budget.get('category_id')
        if category_id:
            index = self.category_combo.findData(category_id)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
        
        # 金额
        self.amount_spin.setValue(float(self.budget['amount']))
        
        # 周期
        period = self.budget['period']
        index = self.period_combo.findData(period)
        if index >= 0:
            self.period_combo.setCurrentIndex(index)
        
        # 开始日期
        start_date = self.budget.get('start_date')
        if start_date:
            if isinstance(start_date, str):
                try:
                    dt = datetime.fromisoformat(start_date)
                    self.start_date.setDate(QDate(dt.year, dt.month, dt.day))
                except:
                    pass
        
        # 结束日期
        end_date = self.budget.get('end_date')
        if end_date:
            if isinstance(end_date, str):
                try:
                    dt = datetime.fromisoformat(end_date)
                    self.end_date.setDate(QDate(dt.year, dt.month, dt.day))
                except:
                    pass
        
        # 预警阈值
        alert_threshold = self.budget.get('alert_threshold', 0.8)
        self.threshold_spin.setValue(int(alert_threshold * 100))
        
        # 状态
        is_active = bool(self.budget.get('is_active', True))
        self.active_check.setChecked(is_active)
    
    def _on_ok(self):
        """确定按钮点击"""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "请输入预算名称")
            self.name_edit.setFocus()
            return
        
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的预算金额")
            self.amount_spin.setFocus()
            return
        
        # 获取数据
        category_id = self.category_combo.currentData()
        period = self.period_combo.currentData()
        
        # 日期
        start_date = self.start_date.date().toString(Qt.ISODate)
        end_date = self.end_date.date().toString(Qt.ISODate)
        
        # 预警阈值
        alert_threshold = self.threshold_spin.value() / 100.0
        
        # 状态
        is_active = self.active_check.isChecked()
        
        try:
            if self.budget:
                # 更新预算
                self.db_manager.update_budget(
                    self.budget['id'],
                    name=name,
                    category_id=category_id,
                    amount=amount,
                    period=period,
                    start_date=start_date,
                    end_date=end_date,
                    alert_threshold=alert_threshold,
                    is_active=is_active
                )
                QMessageBox.information(self, "成功", "预算更新成功")
            else:
                # 创建预算
                self.db_manager.create_budget(
                    name=name,
                    amount=amount,
                    category_id=category_id,
                    period=period,
                    start_date=start_date,
                    end_date=end_date,
                    is_active=is_active,
                    alert_threshold=alert_threshold
                )
                QMessageBox.information(self, "成功", "预算添加成功")
            
            self.accept()
        
        except Exception as e:
            QMessageBox.warning(self, "错误", "操作失败: {}".format(str(e)))
