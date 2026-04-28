#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
差旅整合管理模块
实现差旅记录管理、费用跟踪、报销管理等功能
"""

from datetime import datetime, timedelta
from collections import defaultdict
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

from models import TripRecord


class TravelManagerWidget(QWidget):
    """差旅整合管理部件"""
    
    trip_added = pyqtSignal(object)
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title_label = QLabel("差旅整合管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        desc_label = QLabel("管理差旅行程、费用记录、报销管理和差旅分析")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        tabs = QTabWidget()
        
        overview_widget = self._create_overview_tab()
        tabs.addTab(overview_widget, "差旅概览")
        
        trips_widget = self._create_trips_tab()
        tabs.addTab(trips_widget, "差旅行程")
        
        expenses_widget = self._create_expenses_tab()
        tabs.addTab(expenses_widget, "差旅费用")
        
        reimbursement_widget = self._create_reimbursement_tab()
        tabs.addTab(reimbursement_widget, "报销管理")
        
        layout.addWidget(tabs)
    
    def _create_overview_tab(self):
        """创建差旅概览标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        stats_group = QGroupBox("差旅统计概览")
        stats_layout = QHBoxLayout(stats_group)
        
        total_trips_frame = QGroupBox("总差旅次数")
        total_trips_frame.setMaximumWidth(150)
        total_layout = QVBoxLayout(total_trips_frame)
        
        self.total_trips_label = QLabel("12")
        self.total_trips_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        self.total_trips_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(self.total_trips_label)
        
        stats_layout.addWidget(total_trips_frame)
        
        total_expense_frame = QGroupBox("总差旅费用")
        total_expense_frame.setMaximumWidth(150)
        expense_layout = QVBoxLayout(total_expense_frame)
        
        self.total_expense_label = QLabel("¥45,800.00")
        self.total_expense_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        self.total_expense_label.setAlignment(Qt.AlignCenter)
        expense_layout.addWidget(self.total_expense_label)
        
        stats_layout.addWidget(total_expense_frame)
        
        reimbursement_frame = QGroupBox("已报销金额")
        reimbursement_frame.setMaximumWidth(150)
        reimb_layout = QVBoxLayout(reimbursement_frame)
        
        self.reimbursed_label = QLabel("¥38,500.00")
        self.reimbursed_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        self.reimbursed_label.setAlignment(Qt.AlignCenter)
        reimb_layout.addWidget(self.reimbursed_label)
        
        stats_layout.addWidget(reimbursement_frame)
        
        pending_frame = QGroupBox("待报销金额")
        pending_frame.setMaximumWidth(150)
        pending_layout = QVBoxLayout(pending_frame)
        
        self.pending_label = QLabel("¥7,300.00")
        self.pending_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #FF9800;")
        self.pending_label.setAlignment(Qt.AlignCenter)
        pending_layout.addWidget(self.pending_label)
        
        stats_layout.addWidget(pending_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        ongoing_group = QGroupBox("进行中差旅")
        ongoing_layout = QVBoxLayout(ongoing_group)
        
        ongoing_trips = [
            {
                'name': '上海商务会议',
                'destination': '上海',
                'start_date': '2026-04-20',
                'end_date': '2026-04-25',
                'days': 6,
                'budget': 8000.0,
                'spent': 3200.0
            }
        ]
        
        if not ongoing_trips:
            no_trip_label = QLabel("当前没有进行中的差旅")
            no_trip_label.setStyleSheet("color: #666666;")
            ongoing_layout.addWidget(no_trip_label)
        else:
            for trip in ongoing_trips:
                trip_frame = QFrame()
                trip_frame.setFrameStyle(QFrame.StyledPanel)
                trip_frame.setMinimumHeight(80)
                
                trip_layout = QVBoxLayout(trip_frame)
                
                header_layout = QHBoxLayout()
                
                name_label = QLabel(trip['name'])
                name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
                header_layout.addWidget(name_label)
                
                destination_label = QLabel(f"目的地: {trip['destination']}")
                destination_label.setStyleSheet("color: #666666;")
                header_layout.addWidget(destination_label)
                
                header_layout.addStretch()
                
                date_label = QLabel(f"{trip['start_date']} 至 {trip['end_date']}")
                header_layout.addWidget(date_label)
                
                trip_layout.addLayout(header_layout)
                
                progress_layout = QHBoxLayout()
                
                progress_label = QLabel("预算使用:")
                progress_layout.addWidget(progress_label)
                
                progress_bar = QProgressBar()
                progress_bar.setRange(0, 100)
                progress_percentage = int((trip['spent'] / trip['budget']) * 100)
                progress_bar.setValue(progress_percentage)
                progress_bar.setFormat(f"%p% (¥{trip['spent']:,.0f}/¥{trip['budget']:,.0f})")
                progress_bar.setMinimumWidth(300)
                progress_layout.addWidget(progress_bar)
                
                progress_layout.addStretch()
                
                trip_layout.addLayout(progress_layout)
                
                ongoing_layout.addWidget(trip_frame)
        
        layout.addWidget(ongoing_group)
        
        recent_group = QGroupBox("近期差旅统计")
        recent_layout = QVBoxLayout(recent_group)
        
        self.recent_trips_table = QTableWidget()
        self.recent_trips_table.setColumnCount(6)
        self.recent_trips_table.setHorizontalHeaderLabels([
            "差旅名称", "目的地", "日期", "天数", "总费用", "状态"
        ])
        self.recent_trips_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_trips_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.recent_trips_table.setAlternatingRowColors(True)
        self.recent_trips_table.verticalHeader().setVisible(False)
        
        recent_layout.addWidget(self.recent_trips_table)
        
        layout.addWidget(recent_group)
        
        self._load_overview_data()
        
        return widget
    
    def _create_trips_tab(self):
        """创建差旅行程标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        status_label = QLabel("状态:")
        filter_layout.addWidget(status_label)
        
        self.trip_status_filter = QComboBox()
        self.trip_status_filter.addItem("全部", None)
        self.trip_status_filter.addItem("计划中", "planned")
        self.trip_status_filter.addItem("进行中", "active")
        self.trip_status_filter.addItem("已完成", "completed")
        self.trip_status_filter.addItem("已取消", "cancelled")
        filter_layout.addWidget(self.trip_status_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_trips)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        button_layout = QHBoxLayout()
        
        self.add_trip_btn = QPushButton("新建差旅")
        self.add_trip_btn.setMinimumWidth(100)
        self.add_trip_btn.clicked.connect(self._add_trip)
        
        self.edit_trip_btn = QPushButton("编辑行程")
        self.edit_trip_btn.setMinimumWidth(100)
        self.edit_trip_btn.clicked.connect(self._edit_trip)
        
        self.duplicate_btn = QPushButton("复制行程")
        self.duplicate_btn.setMinimumWidth(100)
        self.duplicate_btn.clicked.connect(self._duplicate_trip)
        
        button_layout.addWidget(self.add_trip_btn)
        button_layout.addWidget(self.edit_trip_btn)
        button_layout.addWidget(self.duplicate_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.trips_table = QTableWidget()
        self.trips_table.setColumnCount(9)
        self.trips_table.setHorizontalHeaderLabels([
            "ID", "差旅名称", "目的地", "开始日期", "结束日期",
            "天数", "预算", "已花费", "状态"
        ])
        self.trips_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.trips_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.trips_table.setAlternatingRowColors(True)
        self.trips_table.verticalHeader().setVisible(False)
        self.trips_table.doubleClicked.connect(self._view_trip_detail)
        
        layout.addWidget(self.trips_table)
        
        self._load_trips()
        
        return widget
    
    def _create_expenses_tab(self):
        """创建差旅费用标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("管理差旅期间的各类费用记录，包括交通、住宿、餐饮等")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        filter_layout = QHBoxLayout()
        
        trip_label = QLabel("差旅:")
        filter_layout.addWidget(trip_label)
        
        self.trip_filter = QComboBox()
        self.trip_filter.addItem("全部", None)
        self.trip_filter.addItem("上海商务会议", 1)
        self.trip_filter.addItem("北京客户拜访", 2)
        filter_layout.addWidget(self.trip_filter)
        
        category_label = QLabel("分类:")
        filter_layout.addWidget(category_label)
        
        self.expense_category_filter = QComboBox()
        self.expense_category_filter.addItem("全部", None)
        self.expense_category_filter.addItem("交通", "transport")
        self.expense_category_filter.addItem("住宿", "accommodation")
        self.expense_category_filter.addItem("餐饮", "meal")
        self.expense_category_filter.addItem("其他", "other")
        filter_layout.addWidget(self.expense_category_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_expenses)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        button_layout = QHBoxLayout()
        
        self.add_expense_btn = QPushButton("添加费用")
        self.add_expense_btn.setMinimumWidth(100)
        self.add_expense_btn.clicked.connect(self._add_expense)
        
        self.edit_expense_btn = QPushButton("编辑费用")
        self.edit_expense_btn.setMinimumWidth(100)
        self.edit_expense_btn.clicked.connect(self._edit_expense)
        
        self.export_btn = QPushButton("导出费用明细")
        self.export_btn.setMinimumWidth(120)
        self.export_btn.clicked.connect(self._export_expenses)
        
        button_layout.addWidget(self.add_expense_btn)
        button_layout.addWidget(self.edit_expense_btn)
        button_layout.addWidget(self.export_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.expenses_table = QTableWidget()
        self.expenses_table.setColumnCount(9)
        self.expenses_table.setHorizontalHeaderLabels([
            "ID", "费用分类", "金额", "差旅", "日期", "发票号",
            "是否报销", "支付方式", "备注"
        ])
        self.expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.expenses_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.expenses_table.setAlternatingRowColors(True)
        self.expenses_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.expenses_table)
        
        summary_group = QGroupBox("费用分类统计")
        summary_layout = QVBoxLayout(summary_group)
        
        self.expense_summary_table = QTableWidget()
        self.expense_summary_table.setColumnCount(4)
        self.expense_summary_table.setHorizontalHeaderLabels([
            "费用分类", "金额", "占比", "已报销"
        ])
        self.expense_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.expense_summary_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.expense_summary_table.setAlternatingRowColors(True)
        self.expense_summary_table.verticalHeader().setVisible(False)
        
        summary_layout.addWidget(self.expense_summary_table)
        
        layout.addWidget(summary_group)
        
        self._load_expenses()
        
        return widget
    
    def _create_reimbursement_tab(self):
        """创建报销管理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("管理差旅报销申请、审批进度和到账记录")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        stats_group = QGroupBox("报销统计")
        stats_layout = QHBoxLayout(stats_group)
        
        pending_reimb_frame = QGroupBox("待审批")
        pending_reimb_frame.setMaximumWidth(140)
        pending_layout = QVBoxLayout(pending_reimb_frame)
        
        self.pending_reimb_label = QLabel("¥2,500.00")
        self.pending_reimb_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #FF9800;")
        self.pending_reimb_label.setAlignment(Qt.AlignCenter)
        pending_layout.addWidget(self.pending_reimb_label)
        
        stats_layout.addWidget(pending_reimb_frame)
        
        approved_frame = QGroupBox("已审批")
        approved_frame.setMaximumWidth(140)
        approved_layout = QVBoxLayout(approved_frame)
        
        self.approved_label = QLabel("¥38,500.00")
        self.approved_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        self.approved_label.setAlignment(Qt.AlignCenter)
        approved_layout.addWidget(self.approved_label)
        
        stats_layout.addWidget(approved_frame)
        
        total_reimb_frame = QGroupBox("总报销")
        total_reimb_frame.setMaximumWidth(140)
        total_reimb_layout = QVBoxLayout(total_reimb_frame)
        
        self.total_reimb_label = QLabel("¥41,000.00")
        self.total_reimb_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        self.total_reimb_label.setAlignment(Qt.AlignCenter)
        total_reimb_layout.addWidget(self.total_reimb_label)
        
        stats_layout.addWidget(total_reimb_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        button_layout = QHBoxLayout()
        
        self.new_reimb_btn = QPushButton("新建报销申请")
        self.new_reimb_btn.setMinimumWidth(120)
        self.new_reimb_btn.clicked.connect(self._new_reimbursement)
        
        self.submit_btn = QPushButton("提交审批")
        self.submit_btn.setMinimumWidth(100)
        self.submit_btn.clicked.connect(self._submit_reimbursement)
        
        button_layout.addWidget(self.new_reimb_btn)
        button_layout.addWidget(self.submit_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        reimbursement_group = QGroupBox("报销申请记录")
        reimb_layout = QVBoxLayout(reimbursement_group)
        
        self.reimbursement_table = QTableWidget()
        self.reimbursement_table.setColumnCount(8)
        self.reimbursement_table.setHorizontalHeaderLabels([
            "ID", "申请日期", "差旅", "申请金额", "审批金额",
            "状态", "审批人", "备注"
        ])
        self.reimbursement_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.reimbursement_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.reimbursement_table.setAlternatingRowColors(True)
        self.reimbursement_table.verticalHeader().setVisible(False)
        self.reimbursement_table.doubleClicked.connect(self._view_reimbursement_detail)
        
        reimb_layout.addWidget(self.reimbursement_table)
        
        layout.addWidget(reimbursement_group)
        
        self._load_reimbursement_data()
        
        return widget
    
    def _load_overview_data(self):
        """加载概览数据"""
        recent_trips = [
            {
                'name': '北京客户拜访',
                'destination': '北京',
                'date': '2026-04-10 至 2026-04-15',
                'days': 6,
                'total': 5200.0,
                'status': '已完成'
            },
            {
                'name': '广州产品培训',
                'destination': '广州',
                'date': '2026-04-01 至 2026-04-05',
                'days': 5,
                'total': 4500.0,
                'status': '已完成'
            },
            {
                'name': '深圳供应商考察',
                'destination': '深圳',
                'date': '2026-03-15 至 2026-03-20',
                'days': 6,
                'total': 6800.0,
                'status': '已完成'
            }
        ]
        
        self.recent_trips_table.setRowCount(len(recent_trips))
        
        for row, trip in enumerate(recent_trips):
            name_item = QTableWidgetItem(trip['name'])
            self.recent_trips_table.setItem(row, 0, name_item)
            
            dest_item = QTableWidgetItem(trip['destination'])
            self.recent_trips_table.setItem(row, 1, dest_item)
            
            date_item = QTableWidgetItem(trip['date'])
            self.recent_trips_table.setItem(row, 2, date_item)
            
            days_item = QTableWidgetItem(str(trip['days']))
            days_item.setTextAlignment(Qt.AlignCenter)
            self.recent_trips_table.setItem(row, 3, days_item)
            
            total_item = QTableWidgetItem(f"¥{trip['total']:,.2f}")
            total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.recent_trips_table.setItem(row, 4, total_item)
            
            status_item = QTableWidgetItem(trip['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor('#4CAF50')))
            self.recent_trips_table.setItem(row, 5, status_item)
    
    def _load_trips(self):
        """加载差旅行程"""
        trips = [
            {
                'id': 1,
                'name': '上海商务会议',
                'destination': '上海',
                'start_date': '2026-04-20',
                'end_date': '2026-04-25',
                'days': 6,
                'budget': 8000.0,
                'spent': 3200.0,
                'status': 'active'
            },
            {
                'id': 2,
                'name': '北京客户拜访',
                'destination': '北京',
                'start_date': '2026-04-10',
                'end_date': '2026-04-15',
                'days': 6,
                'budget': 6000.0,
                'spent': 5200.0,
                'status': 'completed'
            },
            {
                'id': 3,
                'name': '广州产品培训',
                'destination': '广州',
                'start_date': '2026-04-01',
                'end_date': '2026-04-05',
                'days': 5,
                'budget': 5000.0,
                'spent': 4500.0,
                'status': 'completed'
            },
            {
                'id': 4,
                'name': '成都技术研讨会',
                'destination': '成都',
                'start_date': '2026-05-10',
                'end_date': '2026-05-13',
                'days': 4,
                'budget': 4000.0,
                'spent': 0.0,
                'status': 'planned'
            }
        ]
        
        self.trips_table.setRowCount(len(trips))
        
        status_map = {
            'planned': ('计划中', '#2196F3'),
            'active': ('进行中', '#FF9800'),
            'completed': ('已完成', '#4CAF50'),
            'cancelled': ('已取消', '#F44336')
        }
        
        for row, trip in enumerate(trips):
            id_item = QTableWidgetItem(str(trip['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.trips_table.setItem(row, 0, id_item)
            
            name_item = QTableWidgetItem(trip['name'])
            self.trips_table.setItem(row, 1, name_item)
            
            dest_item = QTableWidgetItem(trip['destination'])
            self.trips_table.setItem(row, 2, dest_item)
            
            start_item = QTableWidgetItem(trip['start_date'])
            self.trips_table.setItem(row, 3, start_item)
            
            end_item = QTableWidgetItem(trip['end_date'])
            self.trips_table.setItem(row, 4, end_item)
            
            days_item = QTableWidgetItem(str(trip['days']))
            days_item.setTextAlignment(Qt.AlignCenter)
            self.trips_table.setItem(row, 5, days_item)
            
            budget_item = QTableWidgetItem(f"¥{trip['budget']:,.2f}")
            budget_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.trips_table.setItem(row, 6, budget_item)
            
            spent_item = QTableWidgetItem(f"¥{trip['spent']:,.2f}")
            spent_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if trip['spent'] > trip['budget'] * 0.9:
                spent_item.setForeground(QBrush(QColor('#F44336')))
            elif trip['spent'] > trip['budget'] * 0.7:
                spent_item.setForeground(QBrush(QColor('#FF9800')))
            else:
                spent_item.setForeground(QBrush(QColor('#4CAF50')))
            self.trips_table.setItem(row, 7, spent_item)
            
            status_text, status_color = status_map.get(trip['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.trips_table.setItem(row, 8, status_item)
    
    def _load_expenses(self):
        """加载差旅费用"""
        expenses = [
            {
                'id': 1,
                'category': '交通',
                'category_code': 'transport',
                'amount': 1280.0,
                'trip': '上海商务会议',
                'date': '2026-04-20',
                'invoice_no': 'INV20260420001',
                'is_reimbursed': True,
                'payment_method': '公司卡',
                'notes': '机票'
            },
            {
                'id': 2,
                'category': '住宿',
                'category_code': 'accommodation',
                'amount': 1800.0,
                'trip': '上海商务会议',
                'date': '2026-04-21',
                'invoice_no': 'INV20260421001',
                'is_reimbursed': False,
                'payment_method': '个人支付',
                'notes': '酒店住宿4晚'
            },
            {
                'id': 3,
                'category': '餐饮',
                'category_code': 'meal',
                'amount': 120.0,
                'trip': '上海商务会议',
                'date': '2026-04-20',
                'invoice_no': '',
                'is_reimbursed': False,
                'payment_method': '个人支付',
                'notes': '商务晚餐'
            },
            {
                'id': 4,
                'category': '交通',
                'category_code': 'transport',
                'amount': 950.0,
                'trip': '北京客户拜访',
                'date': '2026-04-10',
                'invoice_no': 'INV20260410001',
                'is_reimbursed': True,
                'payment_method': '公司卡',
                'notes': '高铁票'
            }
        ]
        
        self.expenses_table.setRowCount(len(expenses))
        
        for row, expense in enumerate(expenses):
            id_item = QTableWidgetItem(str(expense['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.expenses_table.setItem(row, 0, id_item)
            
            category_item = QTableWidgetItem(expense['category'])
            self.expenses_table.setItem(row, 1, category_item)
            
            amount_item = QTableWidgetItem(f"¥{expense['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.expenses_table.setItem(row, 2, amount_item)
            
            trip_item = QTableWidgetItem(expense['trip'])
            self.expenses_table.setItem(row, 3, trip_item)
            
            date_item = QTableWidgetItem(expense['date'])
            self.expenses_table.setItem(row, 4, date_item)
            
            invoice_item = QTableWidgetItem(expense['invoice_no'] or "-")
            self.expenses_table.setItem(row, 5, invoice_item)
            
            reimb_item = QTableWidgetItem("是" if expense['is_reimbursed'] else "否")
            reimb_item.setTextAlignment(Qt.AlignCenter)
            if expense['is_reimbursed']:
                reimb_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                reimb_item.setForeground(QBrush(QColor('#FF9800')))
            self.expenses_table.setItem(row, 6, reimb_item)
            
            payment_item = QTableWidgetItem(expense['payment_method'])
            self.expenses_table.setItem(row, 7, payment_item)
            
            notes_item = QTableWidgetItem(expense['notes'] or "")
            self.expenses_table.setItem(row, 8, notes_item)
        
        summary_data = [
            {'category': '交通', 'amount': 2230.0, 'percentage': 45.0, 'reimbursed': 2230.0},
            {'category': '住宿', 'amount': 1800.0, 'percentage': 36.0, 'reimbursed': 0.0},
            {'category': '餐饮', 'amount': 120.0, 'percentage': 2.0, 'reimbursed': 0.0},
            {'category': '其他', 'amount': 1050.0, 'percentage': 21.0, 'reimbursed': 1050.0}
        ]
        
        self.expense_summary_table.setRowCount(len(summary_data))
        
        for row, data in enumerate(summary_data):
            cat_item = QTableWidgetItem(data['category'])
            self.expense_summary_table.setItem(row, 0, cat_item)
            
            amount_item = QTableWidgetItem(f"¥{data['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.expense_summary_table.setItem(row, 1, amount_item)
            
            pct_item = QTableWidgetItem(f"{data['percentage']}%")
            pct_item.setTextAlignment(Qt.AlignCenter)
            self.expense_summary_table.setItem(row, 2, pct_item)
            
            reimb_item = QTableWidgetItem(f"¥{data['reimbursed']:,.2f}")
            reimb_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if data['reimbursed'] > 0:
                reimb_item.setForeground(QBrush(QColor('#4CAF50')))
            self.expense_summary_table.setItem(row, 3, reimb_item)
    
    def _load_reimbursement_data(self):
        """加载报销数据"""
        reimbursements = [
            {
                'id': 'RB20260415001',
                'apply_date': '2026-04-15',
                'trip': '北京客户拜访',
                'apply_amount': 5200.0,
                'approved_amount': 5200.0,
                'status': '已到账',
                'approver': '王经理',
                'notes': '正常审批通过'
            },
            {
                'id': 'RB20260410001',
                'apply_date': '2026-04-10',
                'trip': '广州产品培训',
                'apply_amount': 4500.0,
                'approved_amount': 4500.0,
                'status': '已审批',
                'approver': '王经理',
                'notes': '待付款'
            },
            {
                'id': 'RB20260421001',
                'apply_date': '2026-04-21',
                'trip': '上海商务会议',
                'apply_amount': 2500.0,
                'approved_amount': 0.0,
                'status': '待审批',
                'approver': '-',
                'notes': '已提交申请'
            }
        ]
        
        self.reimbursement_table.setRowCount(len(reimbursements))
        
        status_colors = {
            '待审批': '#FF9800',
            '已审批': '#2196F3',
            '已到账': '#4CAF50',
            '已拒绝': '#F44336'
        }
        
        for row, reimb in enumerate(reimbursements):
            id_item = QTableWidgetItem(reimb['id'])
            self.reimbursement_table.setItem(row, 0, id_item)
            
            date_item = QTableWidgetItem(reimb['apply_date'])
            self.reimbursement_table.setItem(row, 1, date_item)
            
            trip_item = QTableWidgetItem(reimb['trip'])
            self.reimbursement_table.setItem(row, 2, trip_item)
            
            apply_item = QTableWidgetItem(f"¥{reimb['apply_amount']:,.2f}")
            apply_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.reimbursement_table.setItem(row, 3, apply_item)
            
            approved_item = QTableWidgetItem(f"¥{reimb['approved_amount']:,.2f}" if reimb['approved_amount'] > 0 else "-")
            approved_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if reimb['approved_amount'] > 0:
                approved_item.setForeground(QBrush(QColor('#4CAF50')))
            self.reimbursement_table.setItem(row, 4, approved_item)
            
            status_item = QTableWidgetItem(reimb['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_color = status_colors.get(reimb['status'], '#607D8B')
            status_item.setForeground(QBrush(QColor(status_color)))
            self.reimbursement_table.setItem(row, 5, status_item)
            
            approver_item = QTableWidgetItem(reimb['approver'])
            self.reimbursement_table.setItem(row, 6, approver_item)
            
            notes_item = QTableWidgetItem(reimb['notes'] or "")
            self.reimbursement_table.setItem(row, 7, notes_item)
    
    def _add_trip(self):
        """添加差旅行程"""
        dialog = TripDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_trips()
            QMessageBox.information(self, "成功", "差旅行程已创建")
    
    def _edit_trip(self):
        """编辑差旅行程"""
        selected_rows = self.trips_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个差旅行程")
            return
        
        dialog = TripDialog(self.db_manager, self, is_edit=True)
        if dialog.exec_() == QDialog.Accepted:
            self._load_trips()
            QMessageBox.information(self, "成功", "差旅行程已更新")
    
    def _view_trip_detail(self):
        """查看差旅行程详情"""
        selected_rows = self.trips_table.selectedItems()
        if not selected_rows:
            return
        
        QMessageBox.information(self, "行程详情", "显示差旅行程详情")
    
    def _duplicate_trip(self):
        """复制差旅行程"""
        selected_rows = self.trips_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个差旅行程")
            return
        
        reply = QMessageBox.question(
            self,
            "确认复制",
            "确定要复制选中的差旅行程吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_trips()
            QMessageBox.information(self, "成功", "差旅行程已复制")
    
    def _add_expense(self):
        """添加差旅费用"""
        dialog = TripExpenseDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_expenses()
            QMessageBox.information(self, "成功", "费用记录已添加")
    
    def _edit_expense(self):
        """编辑差旅费用"""
        selected_rows = self.expenses_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个费用记录")
            return
        
        dialog = TripExpenseDialog(self.db_manager, self, is_edit=True)
        if dialog.exec_() == QDialog.Accepted:
            self._load_expenses()
            QMessageBox.information(self, "成功", "费用记录已更新")
    
    def _export_expenses(self):
        """导出费用明细"""
        reply = QMessageBox.question(
            self,
            "确认导出",
            "确定要导出费用明细吗？\n\n将导出为Excel格式文件。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "成功", "费用明细已导出")
    
    def _new_reimbursement(self):
        """新建报销申请"""
        dialog = ReimbursementDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_reimbursement_data()
            QMessageBox.information(self, "成功", "报销申请已创建")
    
    def _submit_reimbursement(self):
        """提交报销申请"""
        selected_rows = self.reimbursement_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个报销申请")
            return
        
        reply = QMessageBox.question(
            self,
            "确认提交",
            "确定要提交此报销申请吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_reimbursement_data()
            QMessageBox.information(self, "成功", "报销申请已提交")
    
    def _view_reimbursement_detail(self):
        """查看报销详情"""
        selected_rows = self.reimbursement_table.selectedItems()
        if not selected_rows:
            return
        
        QMessageBox.information(self, "报销详情", "显示报销申请详情")


class TripDialog(QDialog):
    """差旅行程对话框"""
    
    def __init__(self, db_manager, parent=None, is_edit=False):
        super().__init__(parent)
        self.db_manager = db_manager
        self.is_edit = is_edit
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑差旅行程" if self.is_edit else "新建差旅行程")
        self.setMinimumSize(500, 550)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("差旅行程信息")
        form_layout = QFormLayout(info_group)
        
        name_label = QLabel("差旅名称:")
        name_label.setStyleSheet("font-weight: bold;")
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如：上海商务会议")
        
        form_layout.addRow(name_label, self.name_edit)
        
        purpose_label = QLabel("差旅目的:")
        purpose_label.setStyleSheet("font-weight: bold;")
        
        self.purpose_combo = QComboBox()
        purposes = [
            ('business_meeting', '商务会议'),
            ('client_visit', '客户拜访'),
            ('training', '培训学习'),
            ('supplier_visit', '供应商考察'),
            ('conference', '参加会议'),
            ('other', '其他')
        ]
        
        for code, name in purposes:
            self.purpose_combo.addItem(name, code)
        
        form_layout.addRow(purpose_label, self.purpose_combo)
        
        destination_label = QLabel("目的地:")
        destination_label.setStyleSheet("font-weight: bold;")
        
        destination_layout = QHBoxLayout()
        
        self.destination_edit = QLineEdit()
        self.destination_edit.setPlaceholderText("例如：上海")
        self.destination_edit.setMinimumWidth(200)
        
        destination_layout.addWidget(self.destination_edit)
        destination_layout.addStretch()
        
        form_layout.addRow(destination_label, destination_layout)
        
        date_label = QLabel("行程日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        date_layout = QHBoxLayout()
        
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(QDate.currentDate())
        self.start_date_edit.setMinimumWidth(120)
        
        to_label = QLabel("至")
        
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(QDate.currentDate().addDays(3))
        self.end_date_edit.setMinimumWidth(120)
        
        date_layout.addWidget(self.start_date_edit)
        date_layout.addWidget(to_label)
        date_layout.addWidget(self.end_date_edit)
        date_layout.addStretch()
        
        form_layout.addRow(date_label, date_layout)
        
        budget_label = QLabel("预算金额:")
        budget_label.setStyleSheet("font-weight: bold;")
        
        budget_layout = QHBoxLayout()
        
        self.budget_spin = QDoubleSpinBox()
        self.budget_spin.setRange(0, 1000000)
        self.budget_spin.setDecimals(2)
        self.budget_spin.setPrefix("¥")
        self.budget_spin.setMinimumWidth(150)
        self.budget_spin.setValue(5000.0)
        
        budget_layout.addWidget(self.budget_spin)
        budget_layout.addStretch()
        
        form_layout.addRow(budget_label, budget_layout)
        
        approver_label = QLabel("审批人:")
        approver_label.setStyleSheet("font-weight: bold;")
        
        self.approver_edit = QLineEdit()
        self.approver_edit.setPlaceholderText("可选，审批人姓名")
        
        form_layout.addRow(approver_label, self.approver_edit)
        
        status_label = QLabel("状态:")
        status_label.setStyleSheet("font-weight: bold;")
        
        self.status_combo = QComboBox()
        statuses = [
            ('planned', '计划中'),
            ('active', '进行中'),
            ('completed', '已完成'),
            ('cancelled', '已取消')
        ]
        
        for code, name in statuses:
            self.status_combo.addItem(name, code)
        
        form_layout.addRow(status_label, self.status_combo)
        
        notes_label = QLabel("备注:")
        notes_label.setStyleSheet("font-weight: bold;")
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(80)
        self.notes_edit.setPlaceholderText("输入备注信息...")
        
        form_layout.addRow(notes_label, self.notes_edit)
        
        layout.addWidget(info_group)
        
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认")
        self.confirm_btn.setMinimumWidth(80)
        self.confirm_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_trip)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _confirm_trip(self):
        """确认差旅行程"""
        name = self.name_edit.text().strip()
        budget = self.budget_spin.value()
        
        if not name:
            QMessageBox.warning(self, "提示", "请输入差旅名称")
            return
        
        if budget <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的预算金额")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            f"确认保存此差旅行程？\n\n"
            f"差旅名称: {name}\n"
            f"预算金额: ¥{budget:,.2f}\n"
            f"目的地: {self.destination_edit.text()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()


class TripExpenseDialog(QDialog):
    """差旅费用对话框"""
    
    def __init__(self, db_manager, parent=None, is_edit=False):
        super().__init__(parent)
        self.db_manager = db_manager
        self.is_edit = is_edit
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑差旅费用" if self.is_edit else "添加差旅费用")
        self.setMinimumSize(500, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("费用信息")
        form_layout = QFormLayout(info_group)
        
        trip_label = QLabel("关联差旅:")
        trip_label.setStyleSheet("font-weight: bold;")
        
        self.trip_combo = QComboBox()
        trips = [
            (1, '上海商务会议'),
            (2, '北京客户拜访'),
            (3, '广州产品培训')
        ]
        
        for trip_id, name in trips:
            self.trip_combo.addItem(name, trip_id)
        
        form_layout.addRow(trip_label, self.trip_combo)
        
        category_label = QLabel("费用分类:")
        category_label.setStyleSheet("font-weight: bold;")
        
        self.category_combo = QComboBox()
        categories = [
            ('transport', '交通（机票/火车/出租车等）'),
            ('accommodation', '住宿（酒店等）'),
            ('meal', '餐饮（工作餐/商务宴请等）'),
            ('entertainment', '招待费'),
            ('communication', '通讯费'),
            ('other', '其他')
        ]
        
        for code, name in categories:
            self.category_combo.addItem(name, code)
        
        form_layout.addRow(category_label, self.category_combo)
        
        amount_label = QLabel("费用金额:")
        amount_label.setStyleSheet("font-weight: bold;")
        
        amount_layout = QHBoxLayout()
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setMinimumWidth(150)
        
        amount_layout.addWidget(self.amount_spin)
        amount_layout.addStretch()
        
        form_layout.addRow(amount_label, amount_layout)
        
        currency_label = QLabel("币种:")
        currency_label.setStyleSheet("font-weight: bold;")
        
        self.currency_combo = QComboBox()
        self.currency_combo.addItem("CNY (人民币)", "CNY")
        self.currency_combo.addItem("USD (美元)", "USD")
        self.currency_combo.addItem("EUR (欧元)", "EUR")
        self.currency_combo.addItem("GBP (英镑)", "GBP")
        self.currency_combo.addItem("JPY (日元)", "JPY")
        
        form_layout.addRow(currency_label, self.currency_combo)
        
        date_label = QLabel("费用日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        payment_label = QLabel("支付方式:")
        payment_label.setStyleSheet("font-weight: bold;")
        
        self.payment_combo = QComboBox()
        payments = [
            ('personal', '个人支付'),
            ('company_card', '公司卡'),
            ('company_account', '公司账户'),
            ('other', '其他')
        ]
        
        for code, name in payments:
            self.payment_combo.addItem(name, code)
        
        form_layout.addRow(payment_label, self.payment_combo)
        
        invoice_label = QLabel("发票信息:")
        invoice_label.setStyleSheet("font-weight: bold;")
        
        invoice_layout = QHBoxLayout()
        
        self.has_invoice_check = QCheckBox("有发票")
        self.has_invoice_check.setChecked(True)
        
        invoice_layout.addWidget(self.has_invoice_check)
        invoice_layout.addStretch()
        
        form_layout.addRow(invoice_label, invoice_layout)
        
        invoice_no_label = QLabel("发票号码:")
        invoice_no_label.setStyleSheet("font-weight: bold;")
        
        self.invoice_no_edit = QLineEdit()
        self.invoice_no_edit.setPlaceholderText("可选")
        
        form_layout.addRow(invoice_no_label, self.invoice_no_edit)
        
        reimb_label = QLabel("报销状态:")
        reimb_label.setStyleSheet("font-weight: bold;")
        
        self.reimb_combo = QComboBox()
        self.reimb_combo.addItem("未报销", False)
        self.reimb_combo.addItem("已报销", True)
        
        form_layout.addRow(reimb_label, self.reimb_combo)
        
        notes_label = QLabel("备注:")
        notes_label.setStyleSheet("font-weight: bold;")
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("输入备注信息...")
        
        form_layout.addRow(notes_label, self.notes_edit)
        
        layout.addWidget(info_group)
        
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认")
        self.confirm_btn.setMinimumWidth(80)
        self.confirm_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_expense)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _confirm_expense(self):
        """确认费用"""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的费用金额")
            return
        
        self.accept()


class ReimbursementDialog(QDialog):
    """报销申请对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("新建报销申请")
        self.setMinimumSize(550, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("报销申请信息")
        form_layout = QFormLayout(info_group)
        
        trip_label = QLabel("关联差旅:")
        trip_label.setStyleSheet("font-weight: bold;")
        
        self.trip_combo = QComboBox()
        trips = [
            (1, '上海商务会议 - 进行中'),
            (2, '北京客户拜访 - 已完成'),
            (3, '广州产品培训 - 已完成')
        ]
        
        for trip_id, name in trips:
            self.trip_combo.addItem(name, trip_id)
        
        form_layout.addRow(trip_label, self.trip_combo)
        
        applicant_label = QLabel("申请人:")
        applicant_label.setStyleSheet("font-weight: bold;")
        
        self.applicant_edit = QLineEdit()
        self.applicant_edit.setPlaceholderText("申请人姓名")
        self.applicant_edit.setText("当前用户")
        
        form_layout.addRow(applicant_label, self.applicant_edit)
        
        date_label = QLabel("申请日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        amount_label = QLabel("申请金额:")
        amount_label.setStyleSheet("font-weight: bold;")
        
        amount_layout = QHBoxLayout()
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setMinimumWidth(150)
        self.amount_spin.setValue(2500.0)
        
        amount_layout.addWidget(self.amount_spin)
        amount_layout.addStretch()
        
        form_layout.addRow(amount_label, amount_layout)
        
        items_label = QLabel("报销项目:")
        items_label.setStyleSheet("font-weight: bold;")
        
        items_group = QGroupBox()
        items_layout = QVBoxLayout(items_group)
        
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(3)
        self.items_table.setHorizontalHeaderLabels([
            "费用分类", "金额", "选择"
        ])
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.items_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setMaximumHeight(120)
        
        items_data = [
            {'category': '交通', 'amount': 1280.0, 'selected': True},
            {'category': '住宿', 'amount': 1200.0, 'selected': True},
            {'category': '餐饮', 'amount': 120.0, 'selected': False}
        ]
        
        self.items_table.setRowCount(len(items_data))
        
        for row, item in enumerate(items_data):
            category_item = QTableWidgetItem(item['category'])
            self.items_table.setItem(row, 0, category_item)
            
            amount_item = QTableWidgetItem(f"¥{item['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.items_table.setItem(row, 1, amount_item)
            
            check_item = QTableWidgetItem()
            check_item.setCheckState(Qt.Checked if item['selected'] else Qt.Unchecked)
            check_item.setTextAlignment(Qt.AlignCenter)
            self.items_table.setItem(row, 2, check_item)
        
        items_layout.addWidget(self.items_table)
        
        form_layout.addRow(items_label, items_group)
        
        notes_label = QLabel("备注:")
        notes_label.setStyleSheet("font-weight: bold;")
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("输入报销申请说明...")
        
        form_layout.addRow(notes_label, self.notes_edit)
        
        layout.addWidget(info_group)
        
        button_layout = QHBoxLayout()
        
        self.save_btn = QPushButton("保存草稿")
        self.save_btn.setMinimumWidth(100)
        self.save_btn.clicked.connect(self._save_draft)
        
        self.submit_btn = QPushButton("提交申请")
        self.submit_btn.setMinimumWidth(100)
        self.submit_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.submit_btn.clicked.connect(self._submit_application)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.submit_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _save_draft(self):
        """保存草稿"""
        QMessageBox.information(self, "成功", "报销申请草稿已保存")
        self.reject()
    
    def _submit_application(self):
        """提交申请"""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的申请金额")
            return
        
        reply = QMessageBox.question(
            self,
            "确认提交",
            f"确认提交此报销申请？\n\n"
            f"申请金额: ¥{amount:,.2f}\n"
            f"关联差旅: {self.trip_combo.currentText()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
