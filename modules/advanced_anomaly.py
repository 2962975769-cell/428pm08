#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级异常检测模块
实现动态阈值、场景适配、消费预测与个性化建议
"""

import math
from datetime import datetime, timedelta
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Tuple
from enum import Enum

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QDateEdit, QCheckBox, QSpinBox,
    QRadioButton, QButtonGroup, QProgressBar, QTabWidget, QFrame,
    QScrollArea, QGridLayout, QSplitter
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QColor, QFont, QBrush

from models import AnomalyDetectionRule, AnomalyIncident, ConsumptionPrediction, PersonalizedSuggestion


class AnomalySeverity(Enum):
    """异常严重程度"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AnomalyType(Enum):
    """异常类型"""
    LARGE_AMOUNT = "large_amount"
    UNUSUAL_TIME = "unusual_time"
    UNUSUAL_CATEGORY = "unusual_category"
    FREQUENT_TRANSACTIONS = "frequent_transactions"
    DEVIATION_FROM_PATTERN = "deviation_from_pattern"
    UNCLASSIFIED_LOCATION = "unclassified_location"
    USER_FLAGGED = "user_flagged"


class AdvancedAnomalyWidget(QWidget):
    """高级异常检测部件"""
    
    anomaly_detected = pyqtSignal(object)
    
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
        title_label = QLabel("智能分析与异常检测")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 说明
        desc_label = QLabel("基于动态阈值和用户行为模式的智能异常检测，以及消费预测与个性化建议")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 标签页
        tabs = QTabWidget()
        
        # 1. 异常检测仪表盘
        dashboard_widget = self._create_dashboard_tab()
        tabs.addTab(dashboard_widget, "检测仪表盘")
        
        # 2. 异常事件
        incidents_widget = self._create_incidents_tab()
        tabs.addTab(incidents_widget, "异常事件")
        
        # 3. 检测规则
        rules_widget = self._create_rules_tab()
        tabs.addTab(rules_widget, "检测规则")
        
        # 4. 消费预测
        prediction_widget = self._create_prediction_tab()
        tabs.addTab(prediction_widget, "消费预测")
        
        # 5. 个性化建议
        suggestions_widget = self._create_suggestions_tab()
        tabs.addTab(suggestions_widget, "个性化建议")
        
        layout.addWidget(tabs)
    
    def _create_dashboard_tab(self):
        """创建检测仪表盘标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 统计概览
        stats_group = QGroupBox("异常统计概览")
        stats_layout = QHBoxLayout(stats_group)
        
        # 总异常数
        total_frame = QGroupBox("总异常数")
        total_frame.setMaximumWidth(150)
        total_layout = QVBoxLayout(total_frame)
        
        total_label = QLabel("23")
        total_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #F44336;")
        total_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(total_label)
        
        stats_layout.addWidget(total_frame)
        
        # 高优先级
        high_frame = QGroupBox("高/严重级")
        high_frame.setMaximumWidth(150)
        high_layout = QVBoxLayout(high_frame)
        
        high_label = QLabel("5")
        high_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #D32F2F;")
        high_label.setAlignment(Qt.AlignCenter)
        high_layout.addWidget(high_label)
        
        stats_layout.addWidget(high_frame)
        
        # 待处理
        pending_frame = QGroupBox("待处理")
        pending_frame.setMaximumWidth(150)
        pending_layout = QVBoxLayout(pending_frame)
        
        pending_label = QLabel("12")
        pending_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #FF9800;")
        pending_label.setAlignment(Qt.AlignCenter)
        pending_layout.addWidget(pending_label)
        
        stats_layout.addWidget(pending_frame)
        
        # 误报率
        false_frame = QGroupBox("误报率")
        false_frame.setMaximumWidth(150)
        false_layout = QVBoxLayout(false_frame)
        
        false_label = QLabel("15%")
        false_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #4CAF50;")
        false_label.setAlignment(Qt.AlignCenter)
        false_layout.addWidget(false_label)
        
        stats_layout.addWidget(false_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.run_detection_btn = QPushButton("运行实时检测")
        self.run_detection_btn.setMinimumWidth(120)
        self.run_detection_btn.setStyleSheet("background-color: #2196F3;")
        self.run_detection_btn.clicked.connect(self._run_detection)
        
        self.auto_detect_check = QCheckBox("启用自动检测")
        self.auto_detect_check.setChecked(True)
        
        button_layout.addWidget(self.run_detection_btn)
        button_layout.addWidget(self.auto_detect_check)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 最近异常
        recent_group = QGroupBox("最近异常事件")
        recent_layout = QVBoxLayout(recent_group)
        
        self.recent_table = QTableWidget()
        self.recent_table.setColumnCount(7)
        self.recent_table.setHorizontalHeaderLabels([
            "ID", "检测时间", "异常类型", "严重程度", "交易金额", "状态", "操作"
        ])
        self.recent_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.recent_table.setAlternatingRowColors(True)
        self.recent_table.verticalHeader().setVisible(False)
        
        recent_layout.addWidget(self.recent_table)
        
        layout.addWidget(recent_group)
        
        # 加载数据
        self._load_dashboard_data()
        
        return widget
    
    def _create_incidents_tab(self):
        """创建异常事件标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 筛选
        filter_layout = QHBoxLayout()
        
        severity_label = QLabel("严重程度:")
        filter_layout.addWidget(severity_label)
        
        self.severity_filter = QComboBox()
        self.severity_filter.addItem("全部", None)
        self.severity_filter.addItem("低", "low")
        self.severity_filter.addItem("中", "medium")
        self.severity_filter.addItem("高", "high")
        self.severity_filter.addItem("严重", "critical")
        filter_layout.addWidget(self.severity_filter)
        
        status_label = QLabel("状态:")
        filter_layout.addWidget(status_label)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("全部", None)
        self.status_filter.addItem("待处理", "pending")
        self.status_filter.addItem("已确认", "confirmed")
        self.status_filter.addItem("误报", "false_positive")
        filter_layout.addWidget(self.status_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_incidents)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # 事件列表
        self.incidents_table = QTableWidget()
        self.incidents_table.setColumnCount(9)
        self.incidents_table.setHorizontalHeaderLabels([
            "ID", "检测时间", "异常类型", "严重程度", "交易金额",
            "置信度", "状态", "是否误报", "备注"
        ])
        self.incidents_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.incidents_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.incidents_table.setAlternatingRowColors(True)
        self.incidents_table.verticalHeader().setVisible(False)
        self.incidents_table.doubleClicked.connect(self._review_incident)
        
        layout.addWidget(self.incidents_table)
        
        # 操作按钮
        action_layout = QHBoxLayout()
        
        self.review_btn = QPushButton("审核")
        self.review_btn.setMinimumWidth(80)
        self.review_btn.clicked.connect(self._review_incident)
        
        self.mark_false_btn = QPushButton("标记为误报")
        self.mark_false_btn.setMinimumWidth(100)
        self.mark_false_btn.clicked.connect(self._mark_false_positive)
        
        self.confirm_btn = QPushButton("确认异常")
        self.confirm_btn.setMinimumWidth(100)
        self.confirm_btn.setStyleSheet("background-color: #F44336;")
        self.confirm_btn.clicked.connect(self._confirm_anomaly)
        
        action_layout.addWidget(self.review_btn)
        action_layout.addWidget(self.mark_false_btn)
        action_layout.addWidget(self.confirm_btn)
        action_layout.addStretch()
        
        layout.addLayout(action_layout)
        
        # 加载数据
        self._load_incidents()
        
        return widget
    
    def _create_rules_tab(self):
        """创建检测规则标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("配置异常检测规则，支持静态阈值和动态阈值（基于统计）")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 操作按钮
        rule_btn_layout = QHBoxLayout()
        
        self.add_rule_btn = QPushButton("添加规则")
        self.add_rule_btn.setMinimumWidth(100)
        self.add_rule_btn.clicked.connect(self._add_detection_rule)
        
        self.edit_rule_btn = QPushButton("编辑规则")
        self.edit_rule_btn.setMinimumWidth(100)
        self.edit_rule_btn.clicked.connect(self._edit_detection_rule)
        
        self.toggle_rule_btn = QPushButton("启用/禁用")
        self.toggle_rule_btn.setMinimumWidth(100)
        self.toggle_rule_btn.clicked.connect(self._toggle_rule)
        
        rule_btn_layout.addWidget(self.add_rule_btn)
        rule_btn_layout.addWidget(self.edit_rule_btn)
        rule_btn_layout.addWidget(self.toggle_rule_btn)
        rule_btn_layout.addStretch()
        
        layout.addLayout(rule_btn_layout)
        
        # 规则列表
        self.rules_table = QTableWidget()
        self.rules_table.setColumnCount(8)
        self.rules_table.setHorizontalHeaderLabels([
            "ID", "规则名称", "规则类型", "阈值类型", "严重程度", "优先级", "状态", "描述"
        ])
        self.rules_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.rules_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.rules_table.setAlternatingRowColors(True)
        self.rules_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.rules_table)
        
        # 加载数据
        self._load_rules()
        
        return widget
    
    def _create_prediction_tab(self):
        """创建消费预测标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("基于历史消费数据的AI预测，帮助您规划未来支出")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 预测设置
        settings_group = QGroupBox("预测设置")
        settings_layout = QFormLayout(settings_group)
        
        # 预测周期
        period_label = QLabel("预测周期:")
        period_label.setStyleSheet("font-weight: bold;")
        
        self.prediction_period = QComboBox()
        self.prediction_period.addItem("下一个月", 1)
        self.prediction_period.addItem("下3个月", 3)
        self.prediction_period.addItem("下6个月", 6)
        settings_layout.addRow(period_label, self.prediction_period)
        
        # 分类
        category_label = QLabel("预测分类:")
        category_label.setStyleSheet("font-weight: bold;")
        
        self.prediction_category = QComboBox()
        self.prediction_category.addItem("全部分类", None)
        self.prediction_category.addItem("餐饮", "food")
        self.prediction_category.addItem("交通", "transport")
        self.prediction_category.addItem("购物", "shopping")
        self.prediction_category.addItem("娱乐", "entertainment")
        settings_layout.addRow(category_label, self.prediction_category)
        
        # 运行预测
        run_prediction_btn = QPushButton("运行预测")
        run_prediction_btn.setMaximumWidth(100)
        run_prediction_btn.clicked.connect(self._run_prediction)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(run_prediction_btn)
        
        settings_layout.addRow(btn_layout)
        
        layout.addWidget(settings_group)
        
        # 预测结果
        result_group = QGroupBox("预测结果")
        result_layout = QVBoxLayout(result_group)
        
        self.prediction_table = QTableWidget()
        self.prediction_table.setColumnCount(7)
        self.prediction_table.setHorizontalHeaderLabels([
            "分类", "预测月份", "预测金额", "下限", "上限",
            "置信度", "历史趋势"
        ])
        self.prediction_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.prediction_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.prediction_table.setAlternatingRowColors(True)
        self.prediction_table.verticalHeader().setVisible(False)
        
        result_layout.addWidget(self.prediction_table)
        
        layout.addWidget(result_group)
        
        # 预测摘要
        summary_group = QGroupBox("预测摘要")
        summary_layout = QGridLayout(summary_group)
        
        # 总预测支出
        total_label = QLabel("预测总支出:")
        total_label.setStyleSheet("font-weight: bold;")
        summary_layout.addWidget(total_label, 0, 0)
        
        self.total_prediction_label = QLabel("¥15,200.00")
        self.total_prediction_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        summary_layout.addWidget(self.total_prediction_label, 0, 1)
        
        # 最大支出分类
        max_label = QLabel("最大支出分类:")
        max_label.setStyleSheet("font-weight: bold;")
        summary_layout.addWidget(max_label, 1, 0)
        
        self.max_category_label = QLabel("餐饮 (¥4,500.00)")
        self.max_category_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #FF9800;")
        summary_layout.addWidget(self.max_category_label, 1, 1)
        
        # 增长趋势
        trend_label = QLabel("预期增长:")
        trend_label.setStyleSheet("font-weight: bold;")
        summary_layout.addWidget(trend_label, 2, 0)
        
        self.trend_label = QLabel("+5.2% (相比上月)")
        self.trend_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        summary_layout.addWidget(self.trend_label, 2, 1)
        
        layout.addWidget(summary_group)
        
        # 加载数据
        self._load_predictions()
        
        return widget
    
    def _create_suggestions_tab(self):
        """创建个性化建议标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("基于您的消费模式和理财目标的个性化建议")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 操作按钮
        sugg_btn_layout = QHBoxLayout()
        
        self.generate_suggestions_btn = QPushButton("生成新建议")
        self.generate_suggestions_btn.setMinimumWidth(120)
        self.generate_suggestions_btn.clicked.connect(self._generate_suggestions)
        
        self.mark_read_btn = QPushButton("全部标记已读")
        self.mark_read_btn.setMinimumWidth(120)
        self.mark_read_btn.clicked.connect(self._mark_all_read)
        
        sugg_btn_layout.addWidget(self.generate_suggestions_btn)
        sugg_btn_layout.addWidget(self.mark_read_btn)
        sugg_btn_layout.addStretch()
        
        layout.addLayout(sugg_btn_layout)
        
        # 建议列表
        self.suggestions_table = QTableWidget()
        self.suggestions_table.setColumnCount(7)
        self.suggestions_table.setHorizontalHeaderLabels([
            "ID", "类型", "标题", "优先级", "置信度", "状态", "预估影响"
        ])
        self.suggestions_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.suggestions_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.suggestions_table.setAlternatingRowColors(True)
        self.suggestions_table.verticalHeader().setVisible(False)
        self.suggestions_table.doubleClicked.connect(self._view_suggestion_detail)
        
        layout.addWidget(self.suggestions_table)
        
        # 操作按钮
        sugg_action_layout = QHBoxLayout()
        
        self.view_detail_btn = QPushButton("查看详情")
        self.view_detail_btn.setMinimumWidth(100)
        self.view_detail_btn.clicked.connect(self._view_suggestion_detail)
        
        self.apply_suggestion_btn = QPushButton("应用建议")
        self.apply_suggestion_btn.setMinimumWidth(100)
        self.apply_suggestion_btn.setStyleSheet("background-color: #4CAF50;")
        self.apply_suggestion_btn.clicked.connect(self._apply_suggestion)
        
        self.dismiss_suggestion_btn = QPushButton("忽略")
        self.dismiss_suggestion_btn.setMinimumWidth(80)
        self.dismiss_suggestion_btn.clicked.connect(self._dismiss_suggestion)
        
        sugg_action_layout.addWidget(self.view_detail_btn)
        sugg_action_layout.addWidget(self.apply_suggestion_btn)
        sugg_action_layout.addWidget(self.dismiss_suggestion_btn)
        sugg_action_layout.addStretch()
        
        layout.addLayout(sugg_action_layout)
        
        # 加载数据
        self._load_suggestions()
        
        return widget
    
    def _load_dashboard_data(self):
        """加载仪表盘数据"""
        # 模拟最近异常数据
        incidents = [
            {
                'id': 1,
                'detected_time': '2026-04-28 14:30:00',
                'type': '大额交易',
                'severity': 'high',
                'amount': 5000.0,
                'status': 'pending'
            },
            {
                'id': 2,
                'detected_time': '2026-04-28 02:15:00',
                'type': '异常时间',
                'severity': 'medium',
                'amount': 200.0,
                'status': 'pending'
            },
            {
                'id': 3,
                'detected_time': '2026-04-27 18:45:00',
                'type': '偏离模式',
                'severity': 'low',
                'amount': 150.0,
                'status': 'confirmed'
            },
            {
                'id': 4,
                'detected_time': '2026-04-27 10:20:00',
                'type': '大额交易',
                'severity': 'critical',
                'amount': 15000.0,
                'status': 'pending'
            }
        ]
        
        self.recent_table.setRowCount(len(incidents))
        
        severity_colors = {
            'low': ('低', '#607D8B'),
            'medium': ('中', '#FF9800'),
            'high': ('高', '#F44336'),
            'critical': ('严重', '#D32F2F')
        }
        
        status_colors = {
            'pending': ('待处理', '#FF9800'),
            'confirmed': ('已确认', '#F44336'),
            'false_positive': ('误报', '#4CAF50')
        }
        
        for row, incident in enumerate(incidents):
            # ID
            id_item = QTableWidgetItem(str(incident['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.recent_table.setItem(row, 0, id_item)
            
            # 检测时间
            time_item = QTableWidgetItem(incident['detected_time'])
            self.recent_table.setItem(row, 1, time_item)
            
            # 异常类型
            type_item = QTableWidgetItem(incident['type'])
            self.recent_table.setItem(row, 2, type_item)
            
            # 严重程度
            severity_text, severity_color = severity_colors.get(incident['severity'], ('未知', '#607D8B'))
            severity_item = QTableWidgetItem(severity_text)
            severity_item.setTextAlignment(Qt.AlignCenter)
            severity_item.setForeground(QBrush(QColor(severity_color)))
            self.recent_table.setItem(row, 3, severity_item)
            
            # 金额
            amount_item = QTableWidgetItem(f"¥{incident['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amount_item.setForeground(QBrush(QColor('#F44336')))
            self.recent_table.setItem(row, 4, amount_item)
            
            # 状态
            status_text, status_color = status_colors.get(incident['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.recent_table.setItem(row, 5, status_item)
            
            # 操作
            action_item = QTableWidgetItem("审核")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QBrush(QColor('#2196F3')))
            self.recent_table.setItem(row, 6, action_item)
    
    def _load_incidents(self):
        """加载异常事件数据"""
        # 模拟数据
        incidents = [
            {
                'id': 1,
                'detected_time': '2026-04-28 14:30:00',
                'type': '大额交易',
                'severity': 'high',
                'amount': 5000.0,
                'confidence': 0.95,
                'status': 'pending',
                'false_positive': False,
                'notes': ''
            },
            {
                'id': 2,
                'detected_time': '2026-04-28 02:15:00',
                'type': '异常时间',
                'severity': 'medium',
                'amount': 200.0,
                'confidence': 0.75,
                'status': 'pending',
                'false_positive': False,
                'notes': ''
            },
            {
                'id': 3,
                'detected_time': '2026-04-27 18:45:00',
                'type': '偏离模式',
                'severity': 'low',
                'amount': 150.0,
                'confidence': 0.60,
                'status': 'confirmed',
                'false_positive': False,
                'notes': '确认为异常支出'
            },
            {
                'id': 4,
                'detected_time': '2026-04-27 10:20:00',
                'type': '大额交易',
                'severity': 'critical',
                'amount': 15000.0,
                'confidence': 0.99,
                'status': 'pending',
                'false_positive': False,
                'notes': ''
            },
            {
                'id': 5,
                'detected_time': '2026-04-26 16:30:00',
                'type': '频繁交易',
                'severity': 'medium',
                'amount': 500.0,
                'confidence': 0.70,
                'status': 'false_positive',
                'false_positive': True,
                'notes': '正常网购，确认为误报'
            }
        ]
        
        self.incidents_table.setRowCount(len(incidents))
        
        severity_colors = {
            'low': ('低', '#607D8B'),
            'medium': ('中', '#FF9800'),
            'high': ('高', '#F44336'),
            'critical': ('严重', '#D32F2F')
        }
        
        status_colors = {
            'pending': ('待处理', '#FF9800'),
            'confirmed': ('已确认', '#F44336'),
            'false_positive': ('误报', '#4CAF50')
        }
        
        for row, incident in enumerate(incidents):
            # ID
            id_item = QTableWidgetItem(str(incident['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.incidents_table.setItem(row, 0, id_item)
            
            # 检测时间
            time_item = QTableWidgetItem(incident['detected_time'])
            self.incidents_table.setItem(row, 1, time_item)
            
            # 异常类型
            type_item = QTableWidgetItem(incident['type'])
            self.incidents_table.setItem(row, 2, type_item)
            
            # 严重程度
            severity_text, severity_color = severity_colors.get(incident['severity'], ('未知', '#607D8B'))
            severity_item = QTableWidgetItem(severity_text)
            severity_item.setTextAlignment(Qt.AlignCenter)
            severity_item.setForeground(QBrush(QColor(severity_color)))
            self.incidents_table.setItem(row, 3, severity_item)
            
            # 金额
            amount_item = QTableWidgetItem(f"¥{incident['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amount_item.setForeground(QBrush(QColor('#F44336')))
            self.incidents_table.setItem(row, 4, amount_item)
            
            # 置信度
            confidence_item = QTableWidgetItem(f"{incident['confidence']*100:.0f}%")
            confidence_item.setTextAlignment(Qt.AlignCenter)
            
            if incident['confidence'] >= 0.9:
                confidence_item.setForeground(QBrush(QColor('#F44336')))
            elif incident['confidence'] >= 0.7:
                confidence_item.setForeground(QBrush(QColor('#FF9800')))
            else:
                confidence_item.setForeground(QBrush(QColor('#607D8B')))
            
            self.incidents_table.setItem(row, 5, confidence_item)
            
            # 状态
            status_text, status_color = status_colors.get(incident['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.incidents_table.setItem(row, 6, status_item)
            
            # 是否误报
            fp_item = QTableWidgetItem("是" if incident['false_positive'] else "否")
            fp_item.setTextAlignment(Qt.AlignCenter)
            self.incidents_table.setItem(row, 7, fp_item)
            
            # 备注
            notes_item = QTableWidgetItem(incident['notes'] or "")
            self.incidents_table.setItem(row, 8, notes_item)
    
    def _load_rules(self):
        """加载检测规则数据"""
        # 模拟数据
        rules = [
            {
                'id': 1,
                'name': '大额交易检测',
                'rule_type': '大额交易',
                'threshold_type': '动态阈值',
                'severity': 'high',
                'priority': 1,
                'status': '启用',
                'description': '超过平均支出3倍的交易'
            },
            {
                'id': 2,
                'name': '异常时间检测',
                'rule_type': '异常时间',
                'threshold_type': '静态阈值',
                'severity': 'medium',
                'priority': 2,
                'status': '启用',
                'description': '凌晨0:00-6:00的交易'
            },
            {
                'id': 3,
                'name': '偏离模式检测',
                'rule_type': '偏离模式',
                'threshold_type': '动态阈值',
                'severity': 'low',
                'priority': 3,
                'status': '启用',
                'description': '偏离历史消费模式的交易'
            },
            {
                'id': 4,
                'name': '频繁交易检测',
                'rule_type': '频繁交易',
                'threshold_type': '静态阈值',
                'severity': 'medium',
                'priority': 2,
                'status': '禁用',
                'description': '1小时内超过5笔同类交易'
            }
        ]
        
        self.rules_table.setRowCount(len(rules))
        
        for row, rule in enumerate(rules):
            # ID
            id_item = QTableWidgetItem(str(rule['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.rules_table.setItem(row, 0, id_item)
            
            # 规则名称
            name_item = QTableWidgetItem(rule['name'])
            self.rules_table.setItem(row, 1, name_item)
            
            # 规则类型
            type_item = QTableWidgetItem(rule['rule_type'])
            self.rules_table.setItem(row, 2, type_item)
            
            # 阈值类型
            threshold_item = QTableWidgetItem(rule['threshold_type'])
            self.rules_table.setItem(row, 3, threshold_item)
            
            # 严重程度
            severity_item = QTableWidgetItem(rule['severity'])
            severity_item.setTextAlignment(Qt.AlignCenter)
            self.rules_table.setItem(row, 4, severity_item)
            
            # 优先级
            priority_item = QTableWidgetItem(str(rule['priority']))
            priority_item.setTextAlignment(Qt.AlignCenter)
            self.rules_table.setItem(row, 5, priority_item)
            
            # 状态
            status_item = QTableWidgetItem(rule['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if rule['status'] == '启用':
                status_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                status_item.setForeground(QBrush(QColor('#9E9E9E')))
            
            self.rules_table.setItem(row, 6, status_item)
            
            # 描述
            desc_item = QTableWidgetItem(rule['description'])
            self.rules_table.setItem(row, 7, desc_item)
    
    def _load_predictions(self):
        """加载预测数据"""
        # 模拟预测数据
        predictions = [
            {
                'category': '餐饮',
                'month': '2026-05',
                'predicted': 4500.0,
                'lower': 4000.0,
                'upper': 5000.0,
                'confidence': 0.85,
                'trend': '+5.2%'
            },
            {
                'category': '交通',
                'month': '2026-05',
                'predicted': 800.0,
                'lower': 700.0,
                'upper': 900.0,
                'confidence': 0.90,
                'trend': '+2.1%'
            },
            {
                'category': '购物',
                'month': '2026-05',
                'predicted': 2500.0,
                'lower': 1800.0,
                'upper': 3200.0,
                'confidence': 0.70,
                'trend': '+8.5%'
            },
            {
                'category': '娱乐',
                'month': '2026-05',
                'predicted': 1200.0,
                'lower': 800.0,
                'upper': 1600.0,
                'confidence': 0.65,
                'trend': '-3.2%'
            },
            {
                'category': '住房',
                'month': '2026-05',
                'predicted': 5000.0,
                'lower': 5000.0,
                'upper': 5000.0,
                'confidence': 0.99,
                'trend': '0% (固定)'
            }
        ]
        
        self.prediction_table.setRowCount(len(predictions))
        
        for row, pred in enumerate(predictions):
            # 分类
            category_item = QTableWidgetItem(pred['category'])
            self.prediction_table.setItem(row, 0, category_item)
            
            # 预测月份
            month_item = QTableWidgetItem(pred['month'])
            month_item.setTextAlignment(Qt.AlignCenter)
            self.prediction_table.setItem(row, 1, month_item)
            
            # 预测金额
            predicted_item = QTableWidgetItem(f"¥{pred['predicted']:,.2f}")
            predicted_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            predicted_item.setForeground(QBrush(QColor('#F44336')))
            self.prediction_table.setItem(row, 2, predicted_item)
            
            # 下限
            lower_item = QTableWidgetItem(f"¥{pred['lower']:,.2f}")
            lower_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.prediction_table.setItem(row, 3, lower_item)
            
            # 上限
            upper_item = QTableWidgetItem(f"¥{pred['upper']:,.2f}")
            upper_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.prediction_table.setItem(row, 4, upper_item)
            
            # 置信度
            confidence_item = QTableWidgetItem(f"{pred['confidence']*100:.0f}%")
            confidence_item.setTextAlignment(Qt.AlignCenter)
            self.prediction_table.setItem(row, 5, confidence_item)
            
            # 历史趋势
            trend_item = QTableWidgetItem(pred['trend'])
            trend_item.setTextAlignment(Qt.AlignCenter)
            
            if pred['trend'].startswith('+'):
                trend_item.setForeground(QBrush(QColor('#F44336')))
            elif pred['trend'].startswith('-'):
                trend_item.setForeground(QBrush(QColor('#4CAF50')))
            
            self.prediction_table.setItem(row, 6, trend_item)
    
    def _load_suggestions(self):
        """加载个性化建议数据"""
        # 模拟建议数据
        suggestions = [
            {
                'id': 1,
                'type': '预算优化',
                'title': '餐饮预算可能超支',
                'priority': 1,
                'confidence': 0.92,
                'status': '未读',
                'impact': '预计节省 ¥300-500/月'
            },
            {
                'id': 2,
                'type': '消费建议',
                'title': '发现更优惠的支付方式',
                'priority': 2,
                'confidence': 0.85,
                'status': '未读',
                'impact': '预计节省 ¥100-200/月'
            },
            {
                'id': 3,
                'type': '理财建议',
                'title': '建议增加紧急储备金',
                'priority': 1,
                'confidence': 0.78,
                'status': '已读',
                'impact': '提高财务安全性'
            },
            {
                'id': 4,
                'type': '预算优化',
                'title': '娱乐预算利用率低',
                'priority': 3,
                'confidence': 0.88,
                'status': '已应用',
                'impact': '已调整预算分配'
            }
        ]
        
        self.suggestions_table.setRowCount(len(suggestions))
        
        priority_colors = {
            1: ('高', '#F44336'),
            2: ('中', '#FF9800'),
            3: ('低', '#4CAF50')
        }
        
        for row, sugg in enumerate(suggestions):
            # ID
            id_item = QTableWidgetItem(str(sugg['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.suggestions_table.setItem(row, 0, id_item)
            
            # 类型
            type_item = QTableWidgetItem(sugg['type'])
            self.suggestions_table.setItem(row, 1, type_item)
            
            # 标题
            title_item = QTableWidgetItem(sugg['title'])
            self.suggestions_table.setItem(row, 2, title_item)
            
            # 优先级
            priority_text, priority_color = priority_colors.get(sugg['priority'], ('未知', '#607D8B'))
            priority_item = QTableWidgetItem(priority_text)
            priority_item.setTextAlignment(Qt.AlignCenter)
            priority_item.setForeground(QBrush(QColor(priority_color)))
            self.suggestions_table.setItem(row, 3, priority_item)
            
            # 置信度
            confidence_item = QTableWidgetItem(f"{sugg['confidence']*100:.0f}%")
            confidence_item.setTextAlignment(Qt.AlignCenter)
            self.suggestions_table.setItem(row, 4, confidence_item)
            
            # 状态
            status_item = QTableWidgetItem(sugg['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if sugg['status'] == '未读':
                status_item.setForeground(QBrush(QColor('#2196F3')))
            elif sugg['status'] == '已应用':
                status_item.setForeground(QBrush(QColor('#4CAF50')))
            
            self.suggestions_table.setItem(row, 5, status_item)
            
            # 预估影响
            impact_item = QTableWidgetItem(sugg['impact'])
            self.suggestions_table.setItem(row, 6, impact_item)
    
    def _run_detection(self):
        """运行实时检测"""
        QMessageBox.information(self, "检测完成", "实时异常检测已完成\n\n检测到 2 个新的异常事件")
        self._load_dashboard_data()
        self._load_incidents()
    
    def _review_incident(self):
        """审核异常事件"""
        selected_rows = self.incidents_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个异常事件")
            return
        
        dialog = IncidentReviewDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_incidents()
            QMessageBox.information(self, "成功", "审核已记录")
    
    def _mark_false_positive(self):
        """标记为误报"""
        selected_rows = self.incidents_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个异常事件")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要将此事件标记为误报吗？\n\n这将有助于优化未来的检测结果。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_incidents()
            QMessageBox.information(self, "成功", "已标记为误报")
    
    def _confirm_anomaly(self):
        """确认异常"""
        selected_rows = self.incidents_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个异常事件")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要确认此为异常交易吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_incidents()
            QMessageBox.information(self, "成功", "已确认为异常交易")
    
    def _add_detection_rule(self):
        """添加检测规则"""
        dialog = DetectionRuleDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_rules()
            QMessageBox.information(self, "成功", "规则已添加")
    
    def _edit_detection_rule(self):
        """编辑检测规则"""
        selected_rows = self.rules_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个规则")
            return
        
        dialog = DetectionRuleDialog(self, is_edit=True)
        if dialog.exec_() == QDialog.Accepted:
            self._load_rules()
            QMessageBox.information(self, "成功", "规则已更新")
    
    def _toggle_rule(self):
        """启用/禁用规则"""
        selected_rows = self.rules_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个规则")
            return
        
        self._load_rules()
    
    def _run_prediction(self):
        """运行预测"""
        QMessageBox.information(self, "预测完成", "消费预测已完成\n\n请查看预测结果")
        self._load_predictions()
    
    def _generate_suggestions(self):
        """生成新建议"""
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要生成新的个性化建议吗？\n\n这将分析您的最新消费数据。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "完成", "已生成 3 条新的个性化建议")
            self._load_suggestions()
    
    def _mark_all_read(self):
        """全部标记已读"""
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要将所有建议标记为已读吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_suggestions()
            QMessageBox.information(self, "成功", "已全部标记为已读")
    
    def _view_suggestion_detail(self):
        """查看建议详情"""
        selected_rows = self.suggestions_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个建议")
            return
        
        dialog = SuggestionDetailDialog(self)
        dialog.exec_()
    
    def _apply_suggestion(self):
        """应用建议"""
        selected_rows = self.suggestions_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个建议")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要应用此建议吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_suggestions()
            QMessageBox.information(self, "成功", "建议已应用")
    
    def _dismiss_suggestion(self):
        """忽略建议"""
        selected_rows = self.suggestions_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个建议")
            return
        
        self._load_suggestions()


class AnomalyDetector:
    """异常检测器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self._rules = []
        self._historical_data = None
    
    def detect(self, transaction, historical_transactions=None) -> List[dict]:
        """检测异常"""
        anomalies = []
        
        # 检查用户标记
        if transaction.get('is_flagged'):
            anomalies.append({
                'type': 'user_flagged',
                'severity': 'medium',
                'confidence': 1.0,
                'description': '用户标记为异常'
            })
        
        # 检查大额交易
        amount = transaction.get('amount', 0)
        if historical_transactions:
            stats = self._calculate_statistics(historical_transactions)
            
            # 动态阈值：超过平均值3倍
            if stats['average'] > 0 and amount > stats['average'] * 3:
                anomalies.append({
                    'type': 'large_amount',
                    'severity': 'high',
                    'confidence': min(0.9, amount / (stats['average'] * 3)),
                    'description': f'金额超过平均值3倍 (平均: ¥{stats["average"]:,.2f})'
                })
            
            # 标准差检测
            if stats['std_dev'] > 0:
                z_score = (amount - stats['average']) / stats['std_dev']
                if abs(z_score) > 3:
                    anomalies.append({
                        'type': 'deviation_from_pattern',
                        'severity': 'high' if abs(z_score) > 4 else 'medium',
                        'confidence': min(0.95, abs(z_score) / 5),
                        'description': f'偏离历史模式 (Z-score: {z_score:.2f})'
                    })
        
        # 检查异常时间
        transaction_date = transaction.get('transaction_date')
        if transaction_date:
            if isinstance(transaction_date, str):
                try:
                    hour = int(transaction_date[11:13])
                    if 0 <= hour < 6:
                        anomalies.append({
                            'type': 'unusual_time',
                            'severity': 'medium',
                            'confidence': 0.75,
                            'description': f'凌晨交易 (时间: {hour}:00)'
                        })
                except:
                    pass
        
        return anomalies
    
    def _calculate_statistics(self, transactions) -> dict:
        """计算统计数据"""
        if not transactions:
            return {'average': 0, 'std_dev': 0, 'median': 0}
        
        amounts = [float(t.get('amount', 0)) for t in transactions]
        
        n = len(amounts)
        average = sum(amounts) / n
        
        # 标准差
        variance = sum((x - average) ** 2 for x in amounts) / n
        std_dev = math.sqrt(variance)
        
        # 中位数
        sorted_amounts = sorted(amounts)
        median = sorted_amounts[n // 2] if n % 2 == 1 else (sorted_amounts[n//2 - 1] + sorted_amounts[n//2]) / 2
        
        return {
            'average': average,
            'std_dev': std_dev,
            'median': median,
            'count': n,
            'min': min(amounts),
            'max': max(amounts)
        }


class ConsumptionPredictor:
    """消费预测器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def predict(self, months: int = 1, category: str = None) -> List[dict]:
        """预测消费"""
        # 这是一个简化的预测实现
        # 实际项目中应该使用更复杂的时间序列模型（如ARIMA、LSTM等）
        
        predictions = []
        
        # 模拟预测结果
        base_categories = {
            '餐饮': {'base': 4000, 'trend': 0.05, 'seasonal': 1.1},
            '交通': {'base': 750, 'trend': 0.02, 'seasonal': 1.0},
            '购物': {'base': 2300, 'trend': 0.08, 'seasonal': 1.2},
            '娱乐': {'base': 1100, 'trend': -0.03, 'seasonal': 1.15},
            '住房': {'base': 5000, 'trend': 0.0, 'seasonal': 1.0}
        }
        
        for cat_name, cat_data in base_categories.items():
            if category and category != 'all' and cat_name not in category:
                continue
            
            base = cat_data['base']
            trend = cat_data['trend']
            seasonal = cat_data['seasonal']
            
            for month_offset in range(months):
                # 简单的趋势预测
                predicted = base * (1 + trend * (month_offset + 1)) * seasonal
                
                # 添加波动
                lower = predicted * 0.85
                upper = predicted * 1.15
                
                # 置信度
                confidence = max(0.5, 0.95 - month_offset * 0.05)
                
                # 趋势描述
                if trend > 0:
                    trend_text = f"+{trend*100:.1f}%"
                elif trend < 0:
                    trend_text = f"{trend*100:.1f}%"
                else:
                    trend_text = "0% (固定)"
                
                predictions.append({
                    'category': cat_name,
                    'month_offset': month_offset,
                    'predicted': predicted,
                    'lower_bound': lower,
                    'upper_bound': upper,
                    'confidence': confidence,
                    'trend': trend_text
                })
        
        return predictions


class SuggestionGenerator:
    """个性化建议生成器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def generate(self, transactions, budgets, predictions) -> List[dict]:
        """生成个性化建议"""
        suggestions = []
        
        # 分析消费模式
        expense_by_category = defaultdict(float)
        for t in transactions:
            if t.get('type') == 'expense':
                cat = t.get('category_name', '其他')
                expense_by_category[cat] += float(t.get('amount', 0))
        
        # 分析预算使用情况
        for budget in budgets:
            progress = budget.get('progress', {})
            percentage = progress.get('percentage', 0)
            budget_name = budget.get('name', '')
            
            # 超支建议
            if percentage > 100:
                suggestions.append({
                    'id': len(suggestions) + 1,
                    'type': '预算优化',
                    'title': f'{budget_name} 预算已超支',
                    'priority': 1,
                    'confidence': 0.95,
                    'status': '未读',
                    'impact': f'建议控制 {budget_name} 支出',
                    'description': f'{budget_name} 已超支 {percentage - 100:.0f}%，建议采取措施控制支出。'
                })
            
            # 利用率低建议
            elif percentage < 30:
                suggestions.append({
                    'id': len(suggestions) + 1,
                    'type': '预算优化',
                    'title': f'{budget_name} 预算利用率低',
                    'priority': 3,
                    'confidence': 0.85,
                    'status': '未读',
                    'impact': '可以调整预算分配',
                    'description': f'{budget_name} 仅使用了 {percentage:.0f}% 的预算，建议考虑重新分配预算。'
                })
        
        # 基于预测的建议
        for pred in predictions:
            category = pred.get('category', '')
            trend = pred.get('trend', '')
            
            if '+' in trend:
                suggestions.append({
                    'id': len(suggestions) + 1,
                    'type': '消费建议',
                    'title': f'{category} 支出预计增长',
                    'priority': 2,
                    'confidence': pred.get('confidence', 0.7),
                    'status': '未读',
                    'impact': f'预计增长 {trend}',
                    'description': f'根据预测，{category} 支出预计将增长 {trend}，建议提前规划。'
                })
        
        return suggestions


class IncidentReviewDialog(QDialog):
    """异常事件审核对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("审核异常事件")
        self.setMinimumSize(500, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 事件信息
        info_group = QGroupBox("事件信息")
        info_layout = QFormLayout(info_group)
        
        info_layout.addRow("检测时间:", QLabel("2026-04-28 14:30:00"))
        info_layout.addRow("异常类型:", QLabel("大额交易"))
        info_layout.addRow("严重程度:", QLabel("高"))
        info_layout.addRow("交易金额:", QLabel("¥5,000.00"))
        info_layout.addRow("置信度:", QLabel("95%"))
        
        layout.addWidget(info_group)
        
        # 交易详情
        detail_group = QGroupBox("交易详情")
        detail_layout = QVBoxLayout(detail_group)
        
        detail_text = QTextEdit()
        detail_text.setReadOnly(True)
        detail_text.setPlainText(
            "交易ID: 12345\n"
            "账户: 工商银行\n"
            "分类: 购物\n"
            "金额: ¥5,000.00\n"
            "描述: 电子产品购买\n"
            "时间: 2026-04-28 14:30:00\n"
            "\n"
            "检测原因:\n"
            "• 金额超过最近30天平均支出的3.2倍\n"
            "• 属于异常大额支出"
        )
        detail_text.setMinimumHeight(150)
        
        detail_layout.addWidget(detail_text)
        
        layout.addWidget(detail_group)
        
        # 审核结果
        result_group = QGroupBox("审核结果")
        result_layout = QVBoxLayout(result_group)
        
        self.result_group = QButtonGroup(self)
        
        self.confirm_radio = QRadioButton("确认为异常交易")
        self.confirm_radio.setChecked(True)
        self.result_group.addButton(self.confirm_radio)
        
        self.false_positive_radio = QRadioButton("标记为误报")
        self.result_group.addButton(self.false_positive_radio)
        
        result_layout.addWidget(self.confirm_radio)
        result_layout.addWidget(self.false_positive_radio)
        
        # 备注
        notes_label = QLabel("备注（可选）:")
        result_layout.addWidget(notes_label)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("输入审核备注...")
        result_layout.addWidget(self.notes_edit)
        
        layout.addWidget(result_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("确认")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)


class DetectionRuleDialog(QDialog):
    """检测规则对话框"""
    
    def __init__(self, parent=None, is_edit=False):
        super().__init__(parent)
        self.is_edit = is_edit
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑检测规则" if self.is_edit else "添加检测规则")
        self.setMinimumSize(500, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 基本信息
        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout(basic_group)
        
        # 规则名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入规则名称")
        basic_layout.addRow("规则名称:", self.name_edit)
        
        # 规则类型
        self.type_combo = QComboBox()
        rule_types = [
            ('large_amount', '大额交易'),
            ('unusual_time', '异常时间'),
            ('deviation_from_pattern', '偏离模式'),
            ('frequent_transactions', '频繁交易')
        ]
        
        for value, label in rule_types:
            self.type_combo.addItem(label, value)
        
        basic_layout.addRow("规则类型:", self.type_combo)
        
        # 严重程度
        self.severity_combo = QComboBox()
        severities = [
            ('low', '低'),
            ('medium', '中'),
            ('high', '高'),
            ('critical', '严重')
        ]
        
        for value, label in severities:
            self.severity_combo.addItem(label, value)
        
        basic_layout.addRow("严重程度:", self.severity_combo)
        
        # 优先级
        self.priority_spin = QSpinBox()
        self.priority_spin.setRange(1, 10)
        self.priority_spin.setValue(1)
        basic_layout.addRow("优先级:", self.priority_spin)
        
        layout.addWidget(basic_group)
        
        # 阈值设置
        threshold_group = QGroupBox("阈值设置")
        threshold_layout = QFormLayout(threshold_group)
        
        # 阈值类型
        self.threshold_type_combo = QComboBox()
        threshold_types = [
            ('dynamic', '动态阈值 (基于统计)'),
            ('static', '静态阈值 (固定值)')
        ]
        
        for value, label in threshold_types:
            self.threshold_type_combo.addItem(label, value)
        
        threshold_layout.addRow("阈值类型:", self.threshold_type_combo)
        
        # 静态阈值
        self.static_threshold_spin = QDoubleSpinBox()
        self.static_threshold_spin.setRange(0, 1000000)
        self.static_threshold_spin.setDecimals(2)
        self.static_threshold_spin.setPrefix("¥")
        threshold_layout.addRow("静态阈值:", self.static_threshold_spin)
        
        # 动态阈值参数
        dynamic_label = QLabel("动态阈值参数:")
        dynamic_label.setStyleSheet("font-weight: bold;")
        threshold_layout.addRow(dynamic_label)
        
        # 标准差倍数
        std_layout = QHBoxLayout()
        
        std_label = QLabel("标准差倍数:")
        self.std_spin = QDoubleSpinBox()
        self.std_spin.setRange(1, 10)
        self.std_spin.setDecimals(1)
        self.std_spin.setValue(3.0)
        
        std_layout.addWidget(std_label)
        std_layout.addWidget(self.std_spin)
        std_layout.addStretch()
        
        threshold_layout.addRow(std_layout)
        
        # 时间窗口
        window_layout = QHBoxLayout()
        
        window_label = QLabel("统计时间窗口:")
        self.window_spin = QSpinBox()
        self.window_spin.setRange(7, 365)
        self.window_spin.setValue(30)
        window_unit = QLabel("天")
        
        window_layout.addWidget(window_label)
        window_layout.addWidget(self.window_spin)
        window_layout.addWidget(window_unit)
        window_layout.addStretch()
        
        threshold_layout.addRow(window_layout)
        
        layout.addWidget(threshold_group)
        
        # 启用状态
        self.enabled_check = QCheckBox("启用此规则")
        self.enabled_check.setChecked(True)
        layout.addWidget(self.enabled_check)
        
        # 描述
        desc_label = QLabel("规则描述:")
        layout.addWidget(desc_label)
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(60)
        self.desc_edit.setPlaceholderText("输入规则描述...")
        layout.addWidget(self.desc_edit)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("保存")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)


class SuggestionDetailDialog(QDialog):
    """建议详情对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("建议详情")
        self.setMinimumSize(500, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 建议信息
        info_group = QGroupBox("建议信息")
        info_layout = QFormLayout(info_group)
        
        info_layout.addRow("类型:", QLabel("预算优化"))
        info_layout.addRow("标题:", QLabel("餐饮预算可能超支"))
        info_layout.addRow("优先级:", QLabel("高"))
        info_layout.addRow("置信度:", QLabel("92%"))
        info_layout.addRow("预估影响:", QLabel("预计节省 ¥300-500/月"))
        
        layout.addWidget(info_group)
        
        # 详细说明
        detail_group = QGroupBox("详细说明")
        detail_layout = QVBoxLayout(detail_group)
        
        detail_text = QTextEdit()
        detail_text.setReadOnly(True)
        detail_text.setPlainText(
            "根据您的消费数据分析：\n\n"
            "• 餐饮支出已连续3个月呈上升趋势\n"
            "• 本月餐饮支出已达到预算的75%\n"
            "• 按照当前趋势，预计月底将超支20-30%\n\n"
            "建议：\n"
            "1. 控制外出就餐频率\n"
            "2. 考虑更经济的用餐选择\n"
            "3. 可以适当增加餐饮预算或从其他预算转移"
        )
        detail_text.setMinimumHeight(150)
        
        detail_layout.addWidget(detail_text)
        
        layout.addWidget(detail_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.apply_btn = QPushButton("应用建议")
        self.apply_btn.setMinimumWidth(100)
        self.apply_btn.setStyleSheet("background-color: #4CAF50;")
        self.apply_btn.clicked.connect(self._on_apply)
        
        self.dismiss_btn = QPushButton("忽略")
        self.dismiss_btn.setMinimumWidth(80)
        self.dismiss_btn.clicked.connect(self.reject)
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.setMinimumWidth(80)
        self.close_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.apply_btn)
        button_layout.addWidget(self.dismiss_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
    
    def _on_apply(self):
        """应用建议"""
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要应用此建议吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
