#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级预算管理模块
实现动态预算分配、自动调整、滚动预算等功能
"""

from datetime import datetime, timedelta
from collections import defaultdict
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QDateEdit, QCheckBox, QSpinBox,
    QRadioButton, QButtonGroup, QProgressBar, QTabWidget, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QColor, QFont, QBrush

from models import Budget, BudgetAllocation, BudgetAdjustment, BudgetPeriod


class AdvancedBudgetWidget(QWidget):
    """高级预算管理部件"""
    
    budget_changed = pyqtSignal()
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("高级预算管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 说明
        desc_label = QLabel("支持动态预算分配、自动调整、滚动预算和智能预测")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 标签页
        tabs = QTabWidget()
        
        # 1. 动态预算分配
        allocation_widget = self._create_allocation_tab()
        tabs.addTab(allocation_widget, "预算分配")
        
        # 2. 预算调整历史
        adjustment_widget = self._create_adjustment_tab()
        tabs.addTab(adjustment_widget, "调整历史")
        
        # 3. 滚动预算
        rolling_widget = self._create_rolling_tab()
        tabs.addTab(rolling_widget, "滚动预算")
        
        # 4. 预算策略
        strategy_widget = self._create_strategy_tab()
        tabs.addTab(strategy_widget, "预算策略")
        
        layout.addWidget(tabs)
    
    def _create_allocation_tab(self):
        """创建预算分配标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.new_allocation_btn = QPushButton("新建分配")
        self.new_allocation_btn.setMinimumWidth(120)
        self.new_allocation_btn.clicked.connect(self._new_allocation)
        
        self.auto_allocate_btn = QPushButton("智能分配")
        self.auto_allocate_btn.setMinimumWidth(120)
        self.auto_allocate_btn.setStyleSheet("background-color: #FF9800;")
        self.auto_allocate_btn.clicked.connect(self._auto_allocate)
        
        self.rollover_btn = QPushButton("余额结转")
        self.rollover_btn.setMinimumWidth(120)
        self.rollover_btn.clicked.connect(self._rollover_balances)
        
        button_layout.addWidget(self.new_allocation_btn)
        button_layout.addWidget(self.auto_allocate_btn)
        button_layout.addWidget(self.rollover_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 预算概览
        overview_group = QGroupBox("当前预算概览")
        overview_layout = QHBoxLayout(overview_group)
        
        # 总预算
        total_frame = QGroupBox("总预算")
        total_frame.setMaximumWidth(150)
        total_frame_layout = QVBoxLayout(total_frame)
        
        total_label = QLabel("¥15,000.00")
        total_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3;")
        total_label.setAlignment(Qt.AlignCenter)
        total_frame_layout.addWidget(total_label)
        
        # 已分配
        allocated_frame = QGroupBox("已分配")
        allocated_frame.setMaximumWidth(150)
        allocated_frame_layout = QVBoxLayout(allocated_frame)
        
        allocated_label = QLabel("¥12,500.00")
        allocated_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        allocated_label.setAlignment(Qt.AlignCenter)
        allocated_frame_layout.addWidget(allocated_label)
        
        # 未分配
        unallocated_frame = QGroupBox("未分配")
        unallocated_frame.setMaximumWidth(150)
        unallocated_frame_layout = QVBoxLayout(unallocated_frame)
        
        unallocated_label = QLabel("¥2,500.00")
        unallocated_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #FF9800;")
        unallocated_label.setAlignment(Qt.AlignCenter)
        unallocated_frame_layout.addWidget(unallocated_label)
        
        # 分配进度
        progress_frame = QGroupBox("分配进度")
        progress_frame.setMaximumWidth(200)
        progress_frame_layout = QVBoxLayout(progress_frame)
        
        self.allocation_progress = QProgressBar()
        self.allocation_progress.setRange(0, 100)
        self.allocation_progress.setValue(83)
        self.allocation_progress.setFormat("83% 已分配")
        self.allocation_progress.setMinimumHeight(30)
        
        progress_frame_layout.addWidget(self.allocation_progress)
        
        overview_layout.addWidget(total_frame)
        overview_layout.addWidget(allocated_frame)
        overview_layout.addWidget(unallocated_frame)
        overview_layout.addWidget(progress_frame)
        overview_layout.addStretch()
        
        layout.addWidget(overview_group)
        
        # 预算分配列表
        allocation_group = QGroupBox("预算分配详情")
        allocation_layout = QVBoxLayout(allocation_group)
        
        self.allocation_table = QTableWidget()
        self.allocation_table.setColumnCount(7)
        self.allocation_table.setHorizontalHeaderLabels([
            "ID", "预算名称", "原金额", "分配金额", "来源", "分配时间", "原因"
        ])
        self.allocation_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.allocation_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.allocation_table.setAlternatingRowColors(True)
        self.allocation_table.verticalHeader().setVisible(False)
        
        allocation_layout.addWidget(self.allocation_table)
        
        layout.addWidget(allocation_group)
        
        # 加载模拟数据
        self._load_allocation_data()
        
        return widget
    
    def _create_adjustment_tab(self):
        """创建调整历史标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("预算调整历史记录，包括手动调整和系统自动调整")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 调整类型筛选
        filter_layout = QHBoxLayout()
        
        type_label = QLabel("调整类型:")
        filter_layout.addWidget(type_label)
        
        self.adjustment_type_filter = QComboBox()
        self.adjustment_type_filter.addItem("全部", None)
        self.adjustment_type_filter.addItem("手动调整", "manual")
        self.adjustment_type_filter.addItem("自动调整", "auto")
        self.adjustment_type_filter.addItem("余额结转", "rollover")
        self.adjustment_type_filter.setMinimumWidth(120)
        filter_layout.addWidget(self.adjustment_type_filter)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # 调整历史列表
        self.adjustment_table = QTableWidget()
        self.adjustment_table.setColumnCount(8)
        self.adjustment_table.setHorizontalHeaderLabels([
            "ID", "预算名称", "原金额", "新金额", "调整额", "调整类型", "调整时间", "原因"
        ])
        self.adjustment_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.adjustment_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.adjustment_table.setAlternatingRowColors(True)
        self.adjustment_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.adjustment_table)
        
        # 加载模拟数据
        self._load_adjustment_data()
        
        return widget
    
    def _create_rolling_tab(self):
        """创建滚动预算标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("滚动预算：自动将上月剩余预算结转到下月，或根据历史数据自动调整")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 滚动预算设置
        settings_group = QGroupBox("滚动预算设置")
        settings_layout = QFormLayout(settings_group)
        
        # 启用滚动预算
        self.rolling_enabled = QCheckBox("启用滚动预算")
        self.rolling_enabled.setChecked(True)
        settings_layout.addRow("", self.rolling_enabled)
        
        # 滚动策略
        strategy_label = QLabel("滚动策略:")
        strategy_label.setStyleSheet("font-weight: bold;")
        
        strategy_layout = QHBoxLayout()
        
        self.strategy_group = QButtonGroup(self)
        
        self.rollover_radio = QRadioButton("余额结转")
        self.rollover_radio.setChecked(True)
        self.rollover_radio.setToolTip("将上月剩余预算全部结转到下月")
        self.strategy_group.addButton(self.rollover_radio)
        
        self.proportional_radio = QRadioButton("比例调整")
        self.proportional_radio.setToolTip("根据历史支出比例自动调整各分类预算")
        self.strategy_group.addButton(self.proportional_radio)
        
        self.hybrid_radio = QRadioButton("混合模式")
        self.hybrid_radio.setToolTip("优先余额结转，超过阈值部分按比例分配")
        self.strategy_group.addButton(self.hybrid_radio)
        
        strategy_layout.addWidget(self.rollover_radio)
        strategy_layout.addWidget(self.proportional_radio)
        strategy_layout.addWidget(self.hybrid_radio)
        strategy_layout.addStretch()
        
        settings_layout.addRow(strategy_label, strategy_layout)
        
        # 结转阈值
        threshold_label = QLabel("结转阈值:")
        threshold_label.setStyleSheet("font-weight: bold;")
        
        threshold_layout = QHBoxLayout()
        
        self.threshold_spin = QSpinBox()
        self.threshold_spin.setRange(0, 100)
        self.threshold_spin.setValue(50)
        self.threshold_spin.setSuffix("%")
        self.threshold_spin.setToolTip("剩余比例超过此阈值时触发特殊处理")
        
        threshold_layout.addWidget(self.threshold_spin)
        threshold_layout.addStretch()
        
        settings_layout.addRow(threshold_label, threshold_layout)
        
        # 自动调整阈值
        auto_label = QLabel("自动调整条件:")
        auto_label.setStyleSheet("font-weight: bold;")
        
        auto_layout = QHBoxLayout()
        
        auto_check = QCheckBox("当连续3个月支出低于预算70%时自动下调")
        auto_check.setChecked(True)
        
        auto_layout.addWidget(auto_check)
        auto_layout.addStretch()
        
        settings_layout.addRow(auto_label, auto_layout)
        
        layout.addWidget(settings_group)
        
        # 滚动历史
        history_group = QGroupBox("滚动历史记录")
        history_layout = QVBoxLayout(history_group)
        
        self.rolling_table = QTableWidget()
        self.rolling_table.setColumnCount(7)
        self.rolling_table.setHorizontalHeaderLabels([
            "ID", "月份", "预算名称", "上月余额", "结转金额", "策略", "结转时间"
        ])
        self.rolling_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rolling_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rolling_table.setAlternatingRowColors(True)
        self.rolling_table.verticalHeader().setVisible(False)
        
        history_layout.addWidget(self.rolling_table)
        
        layout.addWidget(history_group)
        
        # 加载模拟数据
        self._load_rolling_data()
        
        return widget
    
    def _create_strategy_tab(self):
        """创建预算策略标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("预算策略：定义不同场景下的预算行为，包括智能预测和动态调整")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 策略列表
        strategy_group = QGroupBox("预算策略列表")
        strategy_layout = QVBoxLayout(strategy_group)
        
        # 策略说明卡片
        strategies = [
            {
                'name': '保守策略',
                'description': '基于历史最低支出设置预算，预留充足缓冲',
                'buffer': '30%',
                'adjustment': '每月固定',
                'color': '#4CAF50'
            },
            {
                'name': '平衡策略',
                'description': '基于历史平均支出设置预算，适度缓冲',
                'buffer': '15%',
                'adjustment': '季度调整',
                'color': '#2196F3'
            },
            {
                'name': '激进策略',
                'description': '基于历史最高支出设置预算，最小缓冲',
                'buffer': '5%',
                'adjustment': '实时调整',
                'color': '#FF9800'
            },
            {
                'name': '智能策略',
                'description': '基于AI预测动态调整，学习消费习惯',
                'buffer': '自适应',
                'adjustment': '智能预测',
                'color': '#9C27B0'
            }
        ]
        
        for strategy in strategies:
            card = QFrame()
            card.setFrameStyle(QFrame.StyledPanel)
            card.setStyleSheet(f"""
                QFrame {{
                    border: 2px solid {strategy['color']};
                    border-radius: 8px;
                    padding: 10px;
                }}
            """)
            
            card_layout = QVBoxLayout(card)
            
            # 标题
            title_layout = QHBoxLayout()
            title_label = QLabel(strategy['name'])
            title_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {strategy['color']};")
            title_layout.addWidget(title_label)
            
            # 选中按钮
            select_btn = QPushButton("选择")
            select_btn.setMaximumWidth(80)
            if strategy['name'] == '平衡策略':
                select_btn.setText("当前")
                select_btn.setStyleSheet("background-color: #2196F3; color: white;")
            
            title_layout.addStretch()
            title_layout.addWidget(select_btn)
            
            card_layout.addLayout(title_layout)
            
            # 描述
            desc_label = QLabel(strategy['description'])
            desc_label.setStyleSheet("color: #666666;")
            card_layout.addWidget(desc_label)
            
            # 参数
            param_layout = QHBoxLayout()
            
            buffer_label = QLabel(f"缓冲比例: {strategy['buffer']}")
            buffer_label.setStyleSheet("font-weight: bold;")
            param_layout.addWidget(buffer_label)
            
            adjustment_label = QLabel(f"调整方式: {strategy['adjustment']}")
            adjustment_label.setStyleSheet("font-weight: bold;")
            param_layout.addWidget(adjustment_label)
            
            param_layout.addStretch()
            
            card_layout.addLayout(param_layout)
            
            strategy_layout.addWidget(card)
        
        layout.addWidget(strategy_group)
        
        # 策略参数
        params_group = QGroupBox("策略参数配置")
        params_layout = QFormLayout(params_group)
        
        # 缓冲比例
        buffer_label = QLabel("默认缓冲比例:")
        buffer_label.setStyleSheet("font-weight: bold;")
        
        buffer_spin = QSpinBox()
        buffer_spin.setRange(0, 100)
        buffer_spin.setValue(15)
        buffer_spin.setSuffix("%")
        
        params_layout.addRow(buffer_label, buffer_spin)
        
        # 预测周期
        predict_label = QLabel("预测数据周期:")
        predict_label.setStyleSheet("font-weight: bold;")
        
        predict_spin = QSpinBox()
        predict_spin.setRange(1, 24)
        predict_spin.setValue(6)
        predict_spin.setSuffix("个月")
        
        params_layout.addRow(predict_label, predict_spin)
        
        # 自动调整触发阈值
        trigger_label = QLabel("自动调整触发阈值:")
        trigger_label.setStyleSheet("font-weight: bold;")
        
        trigger_spin = QSpinBox()
        trigger_spin.setRange(10, 100)
        trigger_spin.setValue(70)
        trigger_spin.setSuffix("%")
        
        params_layout.addRow(trigger_label, trigger_spin)
        
        # 保存按钮
        save_btn = QPushButton("保存策略配置")
        save_btn.setMinimumWidth(150)
        
        save_layout = QHBoxLayout()
        save_layout.addStretch()
        save_layout.addWidget(save_btn)
        
        params_layout.addRow(save_layout)
        
        layout.addWidget(params_group)
        layout.addStretch()
        
        return widget
    
    def _load_allocation_data(self):
        """加载分配数据"""
        # 模拟数据
        allocations = [
            {
                'id': 1,
                'budget_name': '餐饮预算',
                'original_amount': 3000.0,
                'allocated_amount': 500.0,
                'source': '未分配资金',
                'allocation_time': '2026-04-28 10:30:00',
                'reason': '餐饮超支，从结余补充'
            },
            {
                'id': 2,
                'budget_name': '娱乐预算',
                'original_amount': 1500.0,
                'allocated_amount': -300.0,
                'source': '娱乐预算',
                'allocation_time': '2026-04-25 14:00:00',
                'reason': '娱乐预算结余，调整到购物'
            },
            {
                'id': 3,
                'budget_name': '购物预算',
                'original_amount': 2000.0,
                'allocated_amount': 300.0,
                'source': '娱乐预算',
                'allocation_time': '2026-04-25 14:00:00',
                'reason': '从娱乐预算转入'
            },
            {
                'id': 4,
                'budget_name': '交通预算',
                'original_amount': 800.0,
                'allocated_amount': 200.0,
                'source': '未分配资金',
                'allocation_time': '2026-04-20 09:15:00',
                'reason': '油价上涨，增加交通预算'
            }
        ]
        
        self.allocation_table.setRowCount(len(allocations))
        
        for row, alloc in enumerate(allocations):
            # ID
            id_item = QTableWidgetItem(str(alloc['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.allocation_table.setItem(row, 0, id_item)
            
            # 预算名称
            name_item = QTableWidgetItem(alloc['budget_name'])
            self.allocation_table.setItem(row, 1, name_item)
            
            # 原金额
            original_item = QTableWidgetItem(f"¥{alloc['original_amount']:,.2f}")
            original_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.allocation_table.setItem(row, 2, original_item)
            
            # 分配金额
            alloc_amount = alloc['allocated_amount']
            if alloc_amount > 0:
                alloc_text = f"+¥{alloc_amount:,.2f}"
                color = QColor('#4CAF50')
            else:
                alloc_text = f"-¥{abs(alloc_amount):,.2f}"
                color = QColor('#F44336')
            
            alloc_item = QTableWidgetItem(alloc_text)
            alloc_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            alloc_item.setForeground(QBrush(color))
            self.allocation_table.setItem(row, 3, alloc_item)
            
            # 来源
            source_item = QTableWidgetItem(alloc['source'])
            self.allocation_table.setItem(row, 4, source_item)
            
            # 分配时间
            time_item = QTableWidgetItem(alloc['allocation_time'])
            self.allocation_table.setItem(row, 5, time_item)
            
            # 原因
            reason_item = QTableWidgetItem(alloc['reason'])
            self.allocation_table.setItem(row, 6, reason_item)
    
    def _load_adjustment_data(self):
        """加载调整历史数据"""
        adjustments = [
            {
                'id': 1,
                'budget_name': '餐饮预算',
                'original': 2500.0,
                'new': 3000.0,
                'adjustment': 500.0,
                'type': '手动调整',
                'time': '2026-04-28 10:30:00',
                'reason': '发现餐饮超支，增加预算'
            },
            {
                'id': 2,
                'budget_name': '娱乐预算',
                'original': 1800.0,
                'new': 1500.0,
                'adjustment': -300.0,
                'type': '自动调整',
                'time': '2026-04-25 14:00:00',
                'reason': '连续3个月支出低于70%，自动下调'
            },
            {
                'id': 3,
                'budget_name': '交通预算',
                'original': 600.0,
                'new': 800.0,
                'adjustment': 200.0,
                'type': '手动调整',
                'time': '2026-04-20 09:15:00',
                'reason': '油价上涨，通勤成本增加'
            },
            {
                'id': 4,
                'budget_name': '购物预算',
                'original': 2000.0,
                'new': 2300.0,
                'adjustment': 300.0,
                'type': '余额结转',
                'time': '2026-04-01 00:00:00',
                'reason': '上月娱乐预算结余转入'
            }
        ]
        
        self.adjustment_table.setRowCount(len(adjustments))
        
        for row, adj in enumerate(adjustments):
            # ID
            id_item = QTableWidgetItem(str(adj['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.adjustment_table.setItem(row, 0, id_item)
            
            # 预算名称
            name_item = QTableWidgetItem(adj['budget_name'])
            self.adjustment_table.setItem(row, 1, name_item)
            
            # 原金额
            original_item = QTableWidgetItem(f"¥{adj['original']:,.2f}")
            original_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.adjustment_table.setItem(row, 2, original_item)
            
            # 新金额
            new_item = QTableWidgetItem(f"¥{adj['new']:,.2f}")
            new_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.adjustment_table.setItem(row, 3, new_item)
            
            # 调整额
            adj_amount = adj['adjustment']
            if adj_amount > 0:
                adj_text = f"+¥{adj_amount:,.2f}"
                color = QColor('#4CAF50')
            else:
                adj_text = f"-¥{abs(adj_amount):,.2f}"
                color = QColor('#F44336')
            
            adj_item = QTableWidgetItem(adj_text)
            adj_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            adj_item.setForeground(QBrush(color))
            self.adjustment_table.setItem(row, 4, adj_item)
            
            # 调整类型
            type_item = QTableWidgetItem(adj['type'])
            type_item.setTextAlignment(Qt.AlignCenter)
            
            if adj['type'] == '自动调整':
                type_item.setForeground(QBrush(QColor('#FF9800')))
            elif adj['type'] == '余额结转':
                type_item.setForeground(QBrush(QColor('#2196F3')))
            
            self.adjustment_table.setItem(row, 5, type_item)
            
            # 调整时间
            time_item = QTableWidgetItem(adj['time'])
            self.adjustment_table.setItem(row, 6, time_item)
            
            # 原因
            reason_item = QTableWidgetItem(adj['reason'])
            self.adjustment_table.setItem(row, 7, reason_item)
    
    def _load_rolling_data(self):
        """加载滚动历史数据"""
        rollings = [
            {
                'id': 1,
                'month': '2026-04',
                'budget_name': '娱乐预算',
                'prev_balance': 500.0,
                'rollover_amount': 300.0,
                'strategy': '余额结转',
                'time': '2026-04-01 00:00:00'
            },
            {
                'id': 2,
                'month': '2026-04',
                'budget_name': '餐饮预算',
                'prev_balance': -200.0,
                'rollover_amount': -200.0,
                'strategy': '超支结转',
                'time': '2026-04-01 00:00:00'
            },
            {
                'id': 3,
                'month': '2026-03',
                'budget_name': '购物预算',
                'prev_balance': 800.0,
                'rollover_amount': 500.0,
                'strategy': '比例分配',
                'time': '2026-03-01 00:00:00'
            }
        ]
        
        self.rolling_table.setRowCount(len(rollings))
        
        for row, roll in enumerate(rollings):
            # ID
            id_item = QTableWidgetItem(str(roll['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.rolling_table.setItem(row, 0, id_item)
            
            # 月份
            month_item = QTableWidgetItem(roll['month'])
            month_item.setTextAlignment(Qt.AlignCenter)
            self.rolling_table.setItem(row, 1, month_item)
            
            # 预算名称
            name_item = QTableWidgetItem(roll['budget_name'])
            self.rolling_table.setItem(row, 2, name_item)
            
            # 上月余额
            prev_balance = roll['prev_balance']
            if prev_balance >= 0:
                prev_text = f"+¥{prev_balance:,.2f}"
                prev_color = QColor('#4CAF50')
            else:
                prev_text = f"-¥{abs(prev_balance):,.2f}"
                prev_color = QColor('#F44336')
            
            prev_item = QTableWidgetItem(prev_text)
            prev_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            prev_item.setForeground(QBrush(prev_color))
            self.rolling_table.setItem(row, 3, prev_item)
            
            # 结转金额
            rollover_amount = roll['rollover_amount']
            if rollover_amount >= 0:
                roll_text = f"+¥{rollover_amount:,.2f}"
                roll_color = QColor('#4CAF50')
            else:
                roll_text = f"-¥{abs(rollover_amount):,.2f}"
                roll_color = QColor('#F44336')
            
            roll_item = QTableWidgetItem(roll_text)
            roll_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            roll_item.setForeground(QBrush(roll_color))
            self.rolling_table.setItem(row, 4, roll_item)
            
            # 策略
            strategy_item = QTableWidgetItem(roll['strategy'])
            strategy_item.setTextAlignment(Qt.AlignCenter)
            self.rolling_table.setItem(row, 5, strategy_item)
            
            # 结转时间
            time_item = QTableWidgetItem(roll['time'])
            self.rolling_table.setItem(row, 6, time_item)
    
    def _new_allocation(self):
        """新建分配"""
        dialog = BudgetAllocationDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_allocation_data()
            QMessageBox.information(self, "成功", "预算分配已完成")
    
    def _auto_allocate(self):
        """智能分配"""
        reply = QMessageBox.question(
            self,
            "确认智能分配",
            "确定要使用智能分配吗？\n\n系统将根据历史支出比例自动分配未分配资金。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            # 模拟智能分配
            QMessageBox.information(self, "成功", "智能分配已完成\n\n已根据历史支出比例分配 ¥2,500.00 未分配资金")
            self._load_allocation_data()
    
    def _rollover_balances(self):
        """余额结转"""
        reply = QMessageBox.question(
            self,
            "确认余额结转",
            "确定要执行余额结转吗？\n\n将上月各预算的余额结转到本月。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            # 模拟余额结转
            QMessageBox.information(self, "成功", "余额结转已完成\n\n已结转上月余额到本月预算")
            self._load_allocation_data()


class BudgetAllocationDialog(QDialog):
    """预算分配对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("预算分配")
        self.setMinimumSize(500, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 分配信息
        info_group = QGroupBox("分配信息")
        form_layout = QFormLayout(info_group)
        
        # 源预算
        source_label = QLabel("来源:")
        source_label.setStyleSheet("font-weight: bold;")
        
        self.source_combo = QComboBox()
        self.source_combo.setMinimumWidth(200)
        
        # 模拟数据
        sources = [
            (None, '未分配资金 (¥2,500.00)'),
            (1, '娱乐预算 (¥300.00 结余)'),
            (2, '交通预算 (¥100.00 结余)')
        ]
        
        for source_id, name in sources:
            self.source_combo.addItem(name, source_id)
        
        form_layout.addRow(source_label, self.source_combo)
        
        # 目标预算
        target_label = QLabel("目标预算:")
        target_label.setStyleSheet("font-weight: bold;")
        
        self.target_combo = QComboBox()
        self.target_combo.setMinimumWidth(200)
        
        # 模拟数据
        targets = [
            (1, '餐饮预算'),
            (2, '娱乐预算'),
            (3, '购物预算'),
            (4, '交通预算'),
            (5, '教育预算')
        ]
        
        for target_id, name in targets:
            self.target_combo.addItem(name, target_id)
        
        form_layout.addRow(target_label, self.target_combo)
        
        # 分配金额
        amount_label = QLabel("分配金额:")
        amount_label.setStyleSheet("font-weight: bold;")
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setMinimumWidth(200)
        
        form_layout.addRow(amount_label, self.amount_spin)
        
        # 分配原因
        reason_label = QLabel("分配原因:")
        reason_label.setStyleSheet("font-weight: bold;")
        
        self.reason_combo = QComboBox()
        self.reason_combo.setMinimumWidth(200)
        self.reason_combo.setEditable(True)
        
        reasons = [
            '预算调整',
            '超支补充',
            '结余转移',
            '临时需求',
            '其他原因'
        ]
        
        for reason in reasons:
            self.reason_combo.addItem(reason)
        
        form_layout.addRow(reason_label, self.reason_combo)
        
        # 是否为余额结转
        self.rollover_check = QCheckBox("标记为余额结转")
        self.rollover_check.setToolTip("标记为余额结转后，将在滚动预算历史中显示")
        form_layout.addRow("", self.rollover_check)
        
        layout.addWidget(info_group)
        
        # 分配预览
        preview_group = QGroupBox("分配预览")
        preview_layout = QVBoxLayout(preview_group)
        
        self.preview_label = QLabel("请选择来源、目标和金额以查看分配预览")
        self.preview_label.setStyleSheet("color: #666666;")
        self.preview_label.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(self.preview_label)
        
        layout.addWidget(preview_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认分配")
        self.confirm_btn.setMinimumWidth(100)
        self.confirm_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_allocation)
        
        self.preview_btn = QPushButton("预览")
        self.preview_btn.setMinimumWidth(80)
        self.preview_btn.clicked.connect(self._update_preview)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.preview_btn)
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _update_preview(self):
        """更新预览"""
        source_text = self.source_combo.currentText()
        target_text = self.target_combo.currentText()
        amount = self.amount_spin.value()
        
        if amount <= 0:
            self.preview_label.setText("请输入有效的分配金额")
            self.preview_label.setStyleSheet("color: #F44336;")
            return
        
        preview_text = f"""
分配预览
━━━━━━━━━━━━━━━━━━━━

来源: {source_text}
目标: {target_text}
分配金额: ¥{amount:,.2f}
原因: {self.reason_combo.currentText()}
━━━━━━━━━━━━━━━━━━━━
        """
        
        self.preview_label.setText(preview_text)
        self.preview_label.setStyleSheet("color: #2196F3; font-family: monospace;")
    
    def _confirm_allocation(self):
        """确认分配"""
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的分配金额")
            return
        
        reply = QMessageBox.question(
            self,
            "确认分配",
            f"确认执行以下预算分配？\n\n"
            f"来源: {self.source_combo.currentText()}\n"
            f"目标: {self.target_combo.currentText()}\n"
            f"金额: ¥{amount:,.2f}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
