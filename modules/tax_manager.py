#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
税务合规管理模块
实现税务记录管理、可抵扣项跟踪、报税提醒等功能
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

from models import TaxRecord, TaxCategory


class TaxManagerWidget(QWidget):
    """税务合规管理部件"""
    
    tax_record_added = pyqtSignal(object)
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title_label = QLabel("税务合规管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        desc_label = QLabel("管理税务记录、可抵扣项跟踪、报税提醒和税务分析")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        tabs = QTabWidget()
        
        overview_widget = self._create_overview_tab()
        tabs.addTab(overview_widget, "税务概览")
        
        records_widget = self._create_records_tab()
        tabs.addTab(records_widget, "税务记录")
        
        deductions_widget = self._create_deductions_tab()
        tabs.addTab(deductions_widget, "可抵扣项")
        
        filing_widget = self._create_filing_tab()
        tabs.addTab(filing_widget, "报税管理")
        
        layout.addWidget(tabs)
    
    def _create_overview_tab(self):
        """创建税务概览标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        stats_group = QGroupBox("税务统计概览")
        stats_layout = QHBoxLayout(stats_group)
        
        total_tax_frame = QGroupBox("总税额")
        total_tax_frame.setMaximumWidth(150)
        total_layout = QVBoxLayout(total_tax_frame)
        
        self.total_tax_label = QLabel("¥12,500.00")
        self.total_tax_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        self.total_tax_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(self.total_tax_label)
        
        stats_layout.addWidget(total_tax_frame)
        
        deductible_frame = QGroupBox("可抵扣额")
        deductible_frame.setMaximumWidth(150)
        ded_layout = QVBoxLayout(deductible_frame)
        
        self.deductible_label = QLabel("¥3,200.00")
        self.deductible_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        self.deductible_label.setAlignment(Qt.AlignCenter)
        ded_layout.addWidget(self.deductible_label)
        
        stats_layout.addWidget(deductible_frame)
        
        effective_frame = QGroupBox("有效税率")
        effective_frame.setMaximumWidth(150)
        eff_layout = QVBoxLayout(effective_frame)
        
        self.effective_label = QLabel("12.5%")
        self.effective_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #FF9800;")
        self.effective_label.setAlignment(Qt.AlignCenter)
        eff_layout.addWidget(self.effective_label)
        
        stats_layout.addWidget(effective_frame)
        
        filing_frame = QGroupBox("报税状态")
        filing_frame.setMaximumWidth(150)
        filing_layout = QVBoxLayout(filing_frame)
        
        self.filing_status_label = QLabel("已申报")
        self.filing_status_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        self.filing_status_label.setAlignment(Qt.AlignCenter)
        filing_layout.addWidget(self.filing_status_label)
        
        stats_layout.addWidget(filing_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        reminder_group = QGroupBox("报税提醒")
        reminder_layout = QVBoxLayout(reminder_group)
        
        reminders = [
            {
                'title': '年度个人所得税申报',
                'deadline': '2026-03-31',
                'days_remaining': 337,
                'status': 'pending'
            },
            {
                'title': '季度增值税申报',
                'deadline': '2026-04-15',
                'days_remaining': 15,
                'status': 'urgent'
            }
        ]
        
        for reminder in reminders:
            reminder_frame = QFrame()
            reminder_frame.setFrameStyle(QFrame.StyledPanel)
            reminder_frame.setMinimumHeight(60)
            
            reminder_layout = QHBoxLayout(reminder_frame)
            
            title_label = QLabel(reminder['title'])
            title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
            reminder_layout.addWidget(title_label)
            
            reminder_layout.addStretch()
            
            deadline_label = QLabel(f"截止: {reminder['deadline']}")
            reminder_layout.addWidget(deadline_label)
            
            days_label = QLabel(f"剩余 {reminder['days_remaining']} 天")
            if reminder['status'] == 'urgent':
                days_label.setStyleSheet("color: #F44336; font-weight: bold;")
            else:
                days_label.setStyleSheet("color: #FF9800;")
            reminder_layout.addWidget(days_label)
            
            reminder_layout.addSpacing(20)
            
            layout.addWidget(reminder_frame)
        
        layout.addWidget(reminder_group)
        
        tax_by_category_group = QGroupBox("按分类税额统计")
        tax_category_layout = QVBoxLayout(tax_by_category_group)
        
        self.tax_category_table = QTableWidget()
        self.tax_category_table.setColumnCount(4)
        self.tax_category_table.setHorizontalHeaderLabels([
            "税务分类", "税额", "可抵扣额", "占比"
        ])
        self.tax_category_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tax_category_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.tax_category_table.setAlternatingRowColors(True)
        self.tax_category_table.verticalHeader().setVisible(False)
        
        tax_category_layout.addWidget(self.tax_category_table)
        
        layout.addWidget(tax_by_category_group)
        
        self._load_overview_data()
        
        return widget
    
    def _create_records_tab(self):
        """创建税务记录标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        category_label = QLabel("税务分类:")
        filter_layout.addWidget(category_label)
        
        self.tax_category_filter = QComboBox()
        self.tax_category_filter.addItem("全部", None)
        self.tax_category_filter.addItem("个人所得税", "personal_tax")
        self.tax_category_filter.addItem("增值税", "vat")
        self.tax_category_filter.addItem("消费税", "consumption_tax")
        self.tax_category_filter.addItem("其他", "other")
        filter_layout.addWidget(self.tax_category_filter)
        
        status_label = QLabel("状态:")
        filter_layout.addWidget(status_label)
        
        self.tax_status_filter = QComboBox()
        self.tax_status_filter.addItem("全部", None)
        self.tax_status_filter.addItem("待处理", "pending")
        self.tax_status_filter.addItem("已申报", "filed")
        self.tax_status_filter.addItem("已缴纳", "paid")
        self.tax_status_filter.addItem("已退税", "refunded")
        filter_layout.addWidget(self.tax_status_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_tax_records)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        button_layout = QHBoxLayout()
        
        self.add_record_btn = QPushButton("添加税务记录")
        self.add_record_btn.setMinimumWidth(120)
        self.add_record_btn.clicked.connect(self._add_tax_record)
        
        self.edit_record_btn = QPushButton("编辑记录")
        self.edit_record_btn.setMinimumWidth(100)
        self.edit_record_btn.clicked.connect(self._edit_tax_record)
        
        self.generate_report_btn = QPushButton("生成税务报告")
        self.generate_report_btn.setMinimumWidth(120)
        self.generate_report_btn.clicked.connect(self._generate_tax_report)
        
        button_layout.addWidget(self.add_record_btn)
        button_layout.addWidget(self.edit_record_btn)
        button_layout.addWidget(self.generate_report_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.records_table = QTableWidget()
        self.records_table.setColumnCount(9)
        self.records_table.setHorizontalHeaderLabels([
            "ID", "税务分类", "税额", "税率", "应税金额",
            "可抵扣", "状态", "税务日期", "备注"
        ])
        self.records_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.records_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.records_table.setAlternatingRowColors(True)
        self.records_table.verticalHeader().setVisible(False)
        self.records_table.doubleClicked.connect(self._view_record_detail)
        
        layout.addWidget(self.records_table)
        
        self._load_tax_records()
        
        return widget
    
    def _create_deductions_tab(self):
        """创建可抵扣项标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("管理可抵扣税务项目，跟踪各项扣除限额和使用情况")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        button_layout = QHBoxLayout()
        
        self.add_deduction_btn = QPushButton("添加可抵扣项")
        self.add_deduction_btn.setMinimumWidth(120)
        self.add_deduction_btn.clicked.connect(self._add_deduction)
        
        self.claim_deduction_btn = QPushButton("申报抵扣")
        self.claim_deduction_btn.setMinimumWidth(100)
        self.claim_deduction_btn.clicked.connect(self._claim_deduction)
        
        button_layout.addWidget(self.add_deduction_btn)
        button_layout.addWidget(self.claim_deduction_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        summary_group = QGroupBox("可抵扣项汇总")
        summary_layout = QVBoxLayout(summary_group)
        
        self.deduction_summary_table = QTableWidget()
        self.deduction_summary_table.setColumnCount(6)
        self.deduction_summary_table.setHorizontalHeaderLabels([
            "扣除项目", "年度限额", "已使用", "剩余", "使用比例", "状态"
        ])
        self.deduction_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.deduction_summary_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.deduction_summary_table.setAlternatingRowColors(True)
        self.deduction_summary_table.verticalHeader().setVisible(False)
        
        summary_layout.addWidget(self.deduction_summary_table)
        
        layout.addWidget(summary_group)
        
        details_group = QGroupBox("抵扣明细记录")
        details_layout = QVBoxLayout(details_group)
        
        self.deduction_details_table = QTableWidget()
        self.deduction_details_table.setColumnCount(6)
        self.deduction_details_table.setHorizontalHeaderLabels([
            "ID", "扣除项目", "金额", "日期", "凭证号", "状态"
        ])
        self.deduction_details_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.deduction_details_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.deduction_details_table.setAlternatingRowColors(True)
        self.deduction_details_table.verticalHeader().setVisible(False)
        
        details_layout.addWidget(self.deduction_details_table)
        
        layout.addWidget(details_group)
        
        self._load_deduction_data()
        
        return widget
    
    def _create_filing_tab(self):
        """创建报税管理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("管理报税流程，记录申报状态和缴纳情况")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        filing_schedule_group = QGroupBox("报税时间表")
        schedule_layout = QVBoxLayout(filing_schedule_group)
        
        self.filing_schedule_table = QTableWidget()
        self.filing_schedule_table.setColumnCount(6)
        self.filing_schedule_table.setHorizontalHeaderLabels([
            "税种", "申报周期", "开始日期", "截止日期", "状态", "操作"
        ])
        self.filing_schedule_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.filing_schedule_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.filing_schedule_table.setAlternatingRowColors(True)
        self.filing_schedule_table.verticalHeader().setVisible(False)
        
        schedule_layout.addWidget(self.filing_schedule_table)
        
        layout.addWidget(filing_schedule_group)
        
        history_group = QGroupBox("报税历史")
        history_layout = QVBoxLayout(history_group)
        
        self.filing_history_table = QTableWidget()
        self.filing_history_table.setColumnCount(7)
        self.filing_history_table.setHorizontalHeaderLabels([
            "ID", "税种", "所属期", "申报日期", "应纳税额", "已缴税额", "状态"
        ])
        self.filing_history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.filing_history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.filing_history_table.setAlternatingRowColors(True)
        self.filing_history_table.verticalHeader().setVisible(False)
        
        history_layout.addWidget(self.filing_history_table)
        
        layout.addWidget(history_group)
        
        self._load_filing_data()
        
        return widget
    
    def _load_overview_data(self):
        """加载概览数据"""
        tax_categories = [
            {
                'category': '个人所得税',
                'tax_amount': 8000.0,
                'deductible': 2000.0,
                'percentage': 64.0
            },
            {
                'category': '增值税',
                'tax_amount': 3500.0,
                'deductible': 800.0,
                'percentage': 28.0
            },
            {
                'category': '消费税',
                'tax_amount': 500.0,
                'deductible': 200.0,
                'percentage': 4.0
            },
            {
                'category': '其他',
                'tax_amount': 500.0,
                'deductible': 200.0,
                'percentage': 4.0
            }
        ]
        
        self.tax_category_table.setRowCount(len(tax_categories))
        
        for row, cat in enumerate(tax_categories):
            category_item = QTableWidgetItem(cat['category'])
            self.tax_category_table.setItem(row, 0, category_item)
            
            tax_item = QTableWidgetItem(f"¥{cat['tax_amount']:,.2f}")
            tax_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            tax_item.setForeground(QBrush(QColor('#F44336')))
            self.tax_category_table.setItem(row, 1, tax_item)
            
            ded_item = QTableWidgetItem(f"¥{cat['deductible']:,.2f}")
            ded_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            ded_item.setForeground(QBrush(QColor('#4CAF50')))
            self.tax_category_table.setItem(row, 2, ded_item)
            
            pct_item = QTableWidgetItem(f"{cat['percentage']}%")
            pct_item.setTextAlignment(Qt.AlignCenter)
            self.tax_category_table.setItem(row, 3, pct_item)
    
    def _load_tax_records(self):
        """加载税务记录"""
        records = [
            {
                'id': 1,
                'category': '个人所得税',
                'category_code': 'personal_tax',
                'tax_amount': 2500.0,
                'tax_rate': 0.10,
                'taxable_amount': 25000.0,
                'deductible': 500.0,
                'is_deductible': True,
                'status': 'paid',
                'tax_date': '2026-04-15',
                'notes': '2026年4月工资个税'
            },
            {
                'id': 2,
                'category': '增值税',
                'category_code': 'vat',
                'tax_amount': 1200.0,
                'tax_rate': 0.13,
                'taxable_amount': 9230.77,
                'deductible': 300.0,
                'is_deductible': True,
                'status': 'filed',
                'tax_date': '2026-04-10',
                'notes': '一季度增值税申报'
            },
            {
                'id': 3,
                'category': '个人所得税',
                'category_code': 'personal_tax',
                'tax_amount': 1800.0,
                'tax_rate': 0.10,
                'taxable_amount': 18000.0,
                'deductible': 400.0,
                'is_deductible': True,
                'status': 'pending',
                'tax_date': '2026-03-15',
                'notes': '2026年3月工资个税'
            }
        ]
        
        self.records_table.setRowCount(len(records))
        
        status_colors = {
            'pending': ('待处理', '#FF9800'),
            'filed': ('已申报', '#2196F3'),
            'paid': ('已缴纳', '#4CAF50'),
            'refunded': ('已退税', '#9C27B0')
        }
        
        for row, record in enumerate(records):
            id_item = QTableWidgetItem(str(record['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.records_table.setItem(row, 0, id_item)
            
            category_item = QTableWidgetItem(record['category'])
            self.records_table.setItem(row, 1, category_item)
            
            tax_item = QTableWidgetItem(f"¥{record['tax_amount']:,.2f}")
            tax_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            tax_item.setForeground(QBrush(QColor('#F44336')))
            self.records_table.setItem(row, 2, tax_item)
            
            rate_item = QTableWidgetItem(f"{record['tax_rate']*100}%")
            rate_item.setTextAlignment(Qt.AlignCenter)
            self.records_table.setItem(row, 3, rate_item)
            
            taxable_item = QTableWidgetItem(f"¥{record['taxable_amount']:,.2f}")
            taxable_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.records_table.setItem(row, 4, taxable_item)
            
            ded_item = QTableWidgetItem(f"¥{record['deductible']:,.2f}" if record['is_deductible'] else "-")
            ded_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if record['is_deductible']:
                ded_item.setForeground(QBrush(QColor('#4CAF50')))
            self.records_table.setItem(row, 5, ded_item)
            
            status_text, status_color = status_colors.get(record['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.records_table.setItem(row, 6, status_item)
            
            date_item = QTableWidgetItem(record['tax_date'])
            self.records_table.setItem(row, 7, date_item)
            
            notes_item = QTableWidgetItem(record['notes'] or "")
            self.records_table.setItem(row, 8, notes_item)
    
    def _load_deduction_data(self):
        """加载可抵扣数据"""
        deduction_summary = [
            {
                'item': '子女教育',
                'annual_limit': 12000.0,
                'used': 8000.0,
                'status': 'active'
            },
            {
                'item': '继续教育',
                'annual_limit': 4800.0,
                'used': 3600.0,
                'status': 'active'
            },
            {
                'item': '住房贷款利息',
                'annual_limit': 12000.0,
                'used': 12000.0,
                'status': 'full'
            },
            {
                'item': '住房租金',
                'annual_limit': 18000.0,
                'used': 0.0,
                'status': 'available'
            },
            {
                'item': '赡养老人',
                'annual_limit': 24000.0,
                'used': 12000.0,
                'status': 'active'
            }
        ]
        
        self.deduction_summary_table.setRowCount(len(deduction_summary))
        
        for row, item in enumerate(deduction_summary):
            name_item = QTableWidgetItem(item['item'])
            self.deduction_summary_table.setItem(row, 0, name_item)
            
            limit_item = QTableWidgetItem(f"¥{item['annual_limit']:,.2f}")
            limit_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.deduction_summary_table.setItem(row, 1, limit_item)
            
            used_item = QTableWidgetItem(f"¥{item['used']:,.2f}")
            used_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.deduction_summary_table.setItem(row, 2, used_item)
            
            remaining = item['annual_limit'] - item['used']
            remain_item = QTableWidgetItem(f"¥{remaining:,.2f}")
            remain_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if remaining > 0:
                remain_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                remain_item.setForeground(QBrush(QColor('#F44336')))
            self.deduction_summary_table.setItem(row, 3, remain_item)
            
            percentage = (item['used'] / item['annual_limit'] * 100) if item['annual_limit'] > 0 else 0
            pct_item = QTableWidgetItem(f"{percentage:.1f}%")
            pct_item.setTextAlignment(Qt.AlignCenter)
            self.deduction_summary_table.setItem(row, 4, pct_item)
            
            status_map = {
                'active': ('进行中', '#2196F3'),
                'full': ('已用完', '#F44336'),
                'available': ('可用', '#4CAF50')
            }
            status_text, status_color = status_map.get(item['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.deduction_summary_table.setItem(row, 5, status_item)
        
        deduction_details = [
            {
                'id': 1,
                'item': '子女教育',
                'amount': 1000.0,
                'date': '2026-04-01',
                'reference': 'EDU202604001',
                'status': '已确认'
            },
            {
                'id': 2,
                'item': '继续教育',
                'amount': 400.0,
                'date': '2026-04-05',
                'reference': 'CONT202604001',
                'status': '已确认'
            }
        ]
        
        self.deduction_details_table.setRowCount(len(deduction_details))
        
        for row, detail in enumerate(deduction_details):
            id_item = QTableWidgetItem(str(detail['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.deduction_details_table.setItem(row, 0, id_item)
            
            item_name = QTableWidgetItem(detail['item'])
            self.deduction_details_table.setItem(row, 1, item_name)
            
            amount_item = QTableWidgetItem(f"¥{detail['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amount_item.setForeground(QBrush(QColor('#4CAF50')))
            self.deduction_details_table.setItem(row, 2, amount_item)
            
            date_item = QTableWidgetItem(detail['date'])
            self.deduction_details_table.setItem(row, 3, date_item)
            
            ref_item = QTableWidgetItem(detail['reference'])
            self.deduction_details_table.setItem(row, 4, ref_item)
            
            status_item = QTableWidgetItem(detail['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor('#4CAF50')))
            self.deduction_details_table.setItem(row, 5, status_item)
    
    def _load_filing_data(self):
        """加载报税数据"""
        schedule = [
            {
                'tax_type': '个人所得税',
                'period': '月度',
                'start_date': '2026-04-01',
                'end_date': '2026-04-15',
                'status': '进行中'
            },
            {
                'tax_type': '增值税',
                'period': '季度',
                'start_date': '2026-04-01',
                'end_date': '2026-04-20',
                'status': '待开始'
            }
        ]
        
        self.filing_schedule_table.setRowCount(len(schedule))
        
        for row, item in enumerate(schedule):
            type_item = QTableWidgetItem(item['tax_type'])
            self.filing_schedule_table.setItem(row, 0, type_item)
            
            period_item = QTableWidgetItem(item['period'])
            period_item.setTextAlignment(Qt.AlignCenter)
            self.filing_schedule_table.setItem(row, 1, period_item)
            
            start_item = QTableWidgetItem(item['start_date'])
            self.filing_schedule_table.setItem(row, 2, start_item)
            
            end_item = QTableWidgetItem(item['end_date'])
            self.filing_schedule_table.setItem(row, 3, end_item)
            
            status_item = QTableWidgetItem(item['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            if item['status'] == '进行中':
                status_item.setForeground(QBrush(QColor('#2196F3')))
            elif item['status'] == '待开始':
                status_item.setForeground(QBrush(QColor('#FF9800')))
            self.filing_schedule_table.setItem(row, 4, status_item)
            
            action_item = QTableWidgetItem("申报")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QBrush(QColor('#4CAF50')))
            self.filing_schedule_table.setItem(row, 5, action_item)
        
        history = [
            {
                'id': 1,
                'tax_type': '个人所得税',
                'period': '2026年3月',
                'filing_date': '2026-04-05',
                'payable': 2500.0,
                'paid': 2500.0,
                'status': '已完成'
            },
            {
                'id': 2,
                'tax_type': '增值税',
                'period': '2026年一季度',
                'filing_date': '2026-04-10',
                'payable': 1200.0,
                'paid': 1200.0,
                'status': '已完成'
            }
        ]
        
        self.filing_history_table.setRowCount(len(history))
        
        for row, item in enumerate(history):
            id_item = QTableWidgetItem(str(item['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.filing_history_table.setItem(row, 0, id_item)
            
            type_item = QTableWidgetItem(item['tax_type'])
            self.filing_history_table.setItem(row, 1, type_item)
            
            period_item = QTableWidgetItem(item['period'])
            self.filing_history_table.setItem(row, 2, period_item)
            
            filing_item = QTableWidgetItem(item['filing_date'])
            self.filing_history_table.setItem(row, 3, filing_item)
            
            payable_item = QTableWidgetItem(f"¥{item['payable']:,.2f}")
            payable_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.filing_history_table.setItem(row, 4, payable_item)
            
            paid_item = QTableWidgetItem(f"¥{item['paid']:,.2f}")
            paid_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.filing_history_table.setItem(row, 5, paid_item)
            
            status_item = QTableWidgetItem(item['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor('#4CAF50')))
            self.filing_history_table.setItem(row, 6, status_item)
    
    def _add_tax_record(self):
        """添加税务记录"""
        dialog = TaxRecordDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_tax_records()
            QMessageBox.information(self, "成功", "税务记录已添加")
    
    def _edit_tax_record(self):
        """编辑税务记录"""
        selected_rows = self.records_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个税务记录")
            return
        
        dialog = TaxRecordDialog(self.db_manager, self, is_edit=True)
        if dialog.exec_() == QDialog.Accepted:
            self._load_tax_records()
            QMessageBox.information(self, "成功", "税务记录已更新")
    
    def _view_record_detail(self):
        """查看记录详情"""
        selected_rows = self.records_table.selectedItems()
        if not selected_rows:
            return
        
        QMessageBox.information(self, "记录详情", "显示税务记录详情")
    
    def _generate_tax_report(self):
        """生成税务报告"""
        reply = QMessageBox.question(
            self,
            "确认生成",
            "确定要生成税务报告吗？\n\n将根据当前税务记录生成汇总报告。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "成功", "税务报告已生成\n\n报告包含：\n• 税额汇总\n• 可抵扣项分析\n• 报税状态汇总")
    
    def _add_deduction(self):
        """添加可抵扣项"""
        dialog = DeductionDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_deduction_data()
            QMessageBox.information(self, "成功", "可抵扣项已添加")
    
    def _claim_deduction(self):
        """申报抵扣"""
        selected_rows = self.deduction_details_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个可抵扣项")
            return
        
        QMessageBox.information(self, "提示", "抵扣申报功能")


class TaxRecordDialog(QDialog):
    """税务记录对话框"""
    
    def __init__(self, db_manager, parent=None, is_edit=False):
        super().__init__(parent)
        self.db_manager = db_manager
        self.is_edit = is_edit
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑税务记录" if self.is_edit else "添加税务记录")
        self.setMinimumSize(500, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("税务记录信息")
        form_layout = QFormLayout(info_group)
        
        category_label = QLabel("税务分类:")
        category_label.setStyleSheet("font-weight: bold;")
        
        self.category_combo = QComboBox()
        categories = [
            ('personal_tax', '个人所得税'),
            ('vat', '增值税'),
            ('consumption_tax', '消费税'),
            ('income_tax', '企业所得税'),
            ('other', '其他')
        ]
        
        for code, name in categories:
            self.category_combo.addItem(name, code)
        
        form_layout.addRow(category_label, self.category_combo)
        
        taxable_label = QLabel("应税金额:")
        taxable_label.setStyleSheet("font-weight: bold;")
        
        taxable_layout = QHBoxLayout()
        
        self.taxable_spin = QDoubleSpinBox()
        self.taxable_spin.setRange(0.01, 100000000)
        self.taxable_spin.setDecimals(2)
        self.taxable_spin.setPrefix("¥")
        self.taxable_spin.setMinimumWidth(150)
        
        taxable_layout.addWidget(self.taxable_spin)
        taxable_layout.addStretch()
        
        form_layout.addRow(taxable_label, taxable_layout)
        
        tax_rate_label = QLabel("税率:")
        tax_rate_label.setStyleSheet("font-weight: bold;")
        
        rate_layout = QHBoxLayout()
        
        self.tax_rate_spin = QDoubleSpinBox()
        self.tax_rate_spin.setRange(0, 100)
        self.tax_rate_spin.setDecimals(2)
        self.tax_rate_spin.setSuffix("%")
        self.tax_rate_spin.setMinimumWidth(100)
        self.tax_rate_spin.setValue(10.0)
        
        rate_layout.addWidget(self.tax_rate_spin)
        rate_layout.addStretch()
        
        form_layout.addRow(tax_rate_label, rate_layout)
        
        tax_amount_label = QLabel("应纳税额:")
        tax_amount_label.setStyleSheet("font-weight: bold;")
        
        tax_amount_layout = QHBoxLayout()
        
        self.tax_amount_label = QLabel("¥0.00")
        self.tax_amount_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        
        auto_calc_btn = QPushButton("自动计算")
        auto_calc_btn.setMaximumWidth(100)
        auto_calc_btn.clicked.connect(self._auto_calculate_tax)
        
        tax_amount_layout.addWidget(self.tax_amount_label)
        tax_amount_layout.addWidget(auto_calc_btn)
        tax_amount_layout.addStretch()
        
        form_layout.addRow(tax_amount_label, tax_amount_layout)
        
        deductible_label = QLabel("可抵扣额:")
        deductible_label.setStyleSheet("font-weight: bold;")
        
        deductible_layout = QHBoxLayout()
        
        self.deductible_check = QCheckBox("可抵扣")
        self.deductible_check.setChecked(True)
        
        self.deductible_spin = QDoubleSpinBox()
        self.deductible_spin.setRange(0, 100000000)
        self.deductible_spin.setDecimals(2)
        self.deductible_spin.setPrefix("¥")
        self.deductible_spin.setMinimumWidth(120)
        
        deductible_layout.addWidget(self.deductible_check)
        deductible_layout.addWidget(self.deductible_spin)
        deductible_layout.addStretch()
        
        form_layout.addRow(deductible_label, deductible_layout)
        
        date_label = QLabel("税务日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        status_label = QLabel("状态:")
        status_label.setStyleSheet("font-weight: bold;")
        
        self.status_combo = QComboBox()
        statuses = [
            ('pending', '待处理'),
            ('filed', '已申报'),
            ('paid', '已缴纳'),
            ('refunded', '已退税')
        ]
        
        for code, name in statuses:
            self.status_combo.addItem(name, code)
        
        form_layout.addRow(status_label, self.status_combo)
        
        reference_label = QLabel("税务凭证号:")
        reference_label.setStyleSheet("font-weight: bold;")
        
        self.reference_edit = QLineEdit()
        self.reference_edit.setPlaceholderText("可选")
        
        form_layout.addRow(reference_label, self.reference_edit)
        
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
        self.confirm_btn.clicked.connect(self._confirm_record)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _auto_calculate_tax(self):
        """自动计算税额"""
        taxable = self.taxable_spin.value()
        rate = self.tax_rate_spin.value() / 100
        tax_amount = taxable * rate
        
        self.tax_amount_label.setText(f"¥{tax_amount:,.2f}")
    
    def _confirm_record(self):
        """确认记录"""
        taxable = self.taxable_spin.value()
        tax_rate = self.tax_rate_spin.value()
        
        if taxable <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的应税金额")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            f"确认保存此税务记录？\n\n"
            f"应税金额: ¥{taxable:,.2f}\n"
            f"税率: {tax_rate}%\n"
            f"应纳税额: {self.tax_amount_label.text()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()


class DeductionDialog(QDialog):
    """可抵扣项对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("添加可抵扣项")
        self.setMinimumSize(450, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("可抵扣项信息")
        form_layout = QFormLayout(info_group)
        
        item_label = QLabel("扣除项目:")
        item_label.setStyleSheet("font-weight: bold;")
        
        self.item_combo = QComboBox()
        items = [
            ('children_education', '子女教育'),
            ('continuing_education', '继续教育'),
            ('housing_loan', '住房贷款利息'),
            ('housing_rent', '住房租金'),
            ('elderly_care', '赡养老人'),
            ('medical', '大病医疗'),
            ('other', '其他')
        ]
        
        for code, name in items:
            self.item_combo.addItem(name, code)
        
        form_layout.addRow(item_label, self.item_combo)
        
        amount_label = QLabel("抵扣金额:")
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
        
        date_label = QLabel("发生日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        reference_label = QLabel("凭证号:")
        reference_label.setStyleSheet("font-weight: bold;")
        
        self.reference_edit = QLineEdit()
        self.reference_edit.setPlaceholderText("可选，用于关联相关凭证")
        
        form_layout.addRow(reference_label, self.reference_edit)
        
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
        self.confirm_btn.clicked.connect(self._confirm_deduction)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _confirm_deduction(self):
        """确认抵扣"""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的抵扣金额")
            return
        
        self.accept()
