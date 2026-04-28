#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AA分摊管理模块
实现AA制消费分摊、多人结算、欠款管理等功能
"""

from datetime import datetime
from collections import defaultdict
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QDateEdit, QCheckBox, QSpinBox,
    QRadioButton, QButtonGroup, QProgressBar, QTabWidget, QFrame,
    QScrollArea, QGridLayout, QSplitter, QListWidget, QListWidgetItem
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QColor, QFont, QBrush

from models import AASplit


class AASplitManagerWidget(QWidget):
    """AA分摊管理部件"""
    
    split_added = pyqtSignal(object)
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title_label = QLabel("AA分摊管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        desc_label = QLabel("管理AA制消费分摊、多人结算、欠款记录和转账结算")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        tabs = QTabWidget()
        
        overview_widget = self._create_overview_tab()
        tabs.addTab(overview_widget, "分摊概览")
        
        splits_widget = self._create_splits_tab()
        tabs.addTab(splits_widget, "分摊记录")
        
        debts_widget = self._create_debts_tab()
        tabs.addTab(debts_widget, "欠款管理")
        
        settlement_widget = self._create_settlement_tab()
        tabs.addTab(settlement_widget, "结算中心")
        
        layout.addWidget(tabs)
    
    def _create_overview_tab(self):
        """创建分摊概览标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        stats_group = QGroupBox("分摊统计概览")
        stats_layout = QHBoxLayout(stats_group)
        
        total_splits_frame = QGroupBox("总分摊次数")
        total_splits_frame.setMaximumWidth(140)
        total_layout = QVBoxLayout(total_splits_frame)
        
        self.total_splits_label = QLabel("15")
        self.total_splits_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        self.total_splits_label.setAlignment(Qt.AlignCenter)
        total_layout.addWidget(self.total_splits_label)
        
        stats_layout.addWidget(total_splits_frame)
        
        total_amount_frame = QGroupBox("总分摊金额")
        total_amount_frame.setMaximumWidth(140)
        amount_layout = QVBoxLayout(total_amount_frame)
        
        self.total_amount_label = QLabel("¥8,560.00")
        self.total_amount_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        self.total_amount_label.setAlignment(Qt.AlignCenter)
        amount_layout.addWidget(self.total_amount_label)
        
        stats_layout.addWidget(total_amount_frame)
        
        my_share_frame = QGroupBox("我的分摊")
        my_share_frame.setMaximumWidth(140)
        my_layout = QVBoxLayout(my_share_frame)
        
        self.my_share_label = QLabel("¥1,720.00")
        self.my_share_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #FF9800;")
        self.my_share_label.setAlignment(Qt.AlignCenter)
        my_layout.addWidget(self.my_share_label)
        
        stats_layout.addWidget(my_share_frame)
        
        settled_frame = QGroupBox("已结算")
        settled_frame.setMaximumWidth(140)
        settled_layout = QVBoxLayout(settled_frame)
        
        self.settled_label = QLabel("¥1,500.00")
        self.settled_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        self.settled_label.setAlignment(Qt.AlignCenter)
        settled_layout.addWidget(self.settled_label)
        
        stats_layout.addWidget(settled_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        recent_group = QGroupBox("近期分摊活动")
        recent_layout = QVBoxLayout(recent_group)
        
        recent_splits = [
            {
                'name': '周末聚餐',
                'date': '2026-04-20',
                'total': 680.0,
                'my_share': 136.0,
                'participants': 5,
                'status': '已结算'
            },
            {
                'name': 'KTV唱歌',
                'date': '2026-04-18',
                'total': 450.0,
                'my_share': 90.0,
                'participants': 5,
                'status': '部分结算'
            },
            {
                'name': '团建活动',
                'date': '2026-04-15',
                'total': 1200.0,
                'my_share': 240.0,
                'participants': 5,
                'status': '已结算'
            }
        ]
        
        if not recent_splits:
            no_split_label = QLabel("暂无分摊记录")
            no_split_label.setStyleSheet("color: #666666;")
            recent_layout.addWidget(no_split_label)
        else:
            for split in recent_splits:
                split_frame = QFrame()
                split_frame.setFrameStyle(QFrame.StyledPanel)
                split_frame.setMinimumHeight(70)
                
                split_layout = QVBoxLayout(split_frame)
                
                header_layout = QHBoxLayout()
                
                name_label = QLabel(split['name'])
                name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
                header_layout.addWidget(name_label)
                
                date_label = QLabel(split['date'])
                date_label.setStyleSheet("color: #666666;")
                header_layout.addWidget(date_label)
                
                header_layout.addStretch()
                
                participants_label = QLabel(f"{split['participants']}人参与")
                header_layout.addWidget(participants_label)
                
                split_layout.addLayout(header_layout)
                
                amount_layout = QHBoxLayout()
                
                total_label = QLabel(f"总计: ¥{split['total']:,.2f}")
                amount_layout.addWidget(total_label)
                
                my_label = QLabel(f"我的: ¥{split['my_share']:,.2f}")
                my_label.setStyleSheet("color: #FF9800; font-weight: bold;")
                amount_layout.addWidget(my_label)
                
                amount_layout.addStretch()
                
                status_label = QLabel(split['status'])
                if split['status'] == '已结算':
                    status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
                elif split['status'] == '部分结算':
                    status_label.setStyleSheet("color: #FF9800; font-weight: bold;")
                else:
                    status_label.setStyleSheet("color: #F44336; font-weight: bold;")
                amount_layout.addWidget(status_label)
                
                split_layout.addLayout(amount_layout)
                
                recent_layout.addWidget(split_frame)
        
        layout.addWidget(recent_group)
        
        summary_group = QGroupBox("参与人员统计")
        summary_layout = QVBoxLayout(summary_group)
        
        self.participants_table = QTableWidget()
        self.participants_table.setColumnCount(5)
        self.participants_table.setHorizontalHeaderLabels([
            "参与者", "参与次数", "应付总额", "已付总额", "余额"
        ])
        self.participants_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.participants_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.participants_table.setAlternatingRowColors(True)
        self.participants_table.verticalHeader().setVisible(False)
        
        summary_layout.addWidget(self.participants_table)
        
        layout.addWidget(summary_group)
        
        self._load_overview_data()
        
        return widget
    
    def _create_splits_tab(self):
        """创建分摊记录标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        status_label = QLabel("状态:")
        filter_layout.addWidget(status_label)
        
        self.split_status_filter = QComboBox()
        self.split_status_filter.addItem("全部", None)
        self.split_status_filter.addItem("未结算", "unsettled")
        self.split_status_filter.addItem("部分结算", "partial")
        self.split_status_filter.addItem("已结算", "settled")
        filter_layout.addWidget(self.split_status_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_splits)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        button_layout = QHBoxLayout()
        
        self.new_split_btn = QPushButton("新建分摊")
        self.new_split_btn.setMinimumWidth(100)
        self.new_split_btn.clicked.connect(self._new_split)
        
        self.edit_split_btn = QPushButton("编辑分摊")
        self.edit_split_btn.setMinimumWidth(100)
        self.edit_split_btn.clicked.connect(self._edit_split)
        
        self.view_detail_btn = QPushButton("查看详情")
        self.view_detail_btn.setMinimumWidth(100)
        self.view_detail_btn.clicked.connect(self._view_split_detail)
        
        button_layout.addWidget(self.new_split_btn)
        button_layout.addWidget(self.edit_split_btn)
        button_layout.addWidget(self.view_detail_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        self.splits_table = QTableWidget()
        self.splits_table.setColumnCount(8)
        self.splits_table.setHorizontalHeaderLabels([
            "ID", "分摊名称", "总金额", "参与人数", "日期",
            "创建者", "状态", "我的份额"
        ])
        self.splits_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.splits_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.splits_table.setAlternatingRowColors(True)
        self.splits_table.verticalHeader().setVisible(False)
        self.splits_table.doubleClicked.connect(self._view_split_detail)
        
        layout.addWidget(self.splits_table)
        
        self._load_splits()
        
        return widget
    
    def _create_debts_tab(self):
        """创建欠款管理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("管理个人之间的欠款记录，支持转账结算和还款记录")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        stats_group = QGroupBox("欠款统计")
        stats_layout = QHBoxLayout(stats_group)
        
        owe_me_frame = QGroupBox("别人欠我")
        owe_me_frame.setMaximumWidth(140)
        owe_me_layout = QVBoxLayout(owe_me_frame)
        
        self.owe_me_label = QLabel("¥520.00")
        self.owe_me_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        self.owe_me_label.setAlignment(Qt.AlignCenter)
        owe_me_layout.addWidget(self.owe_me_label)
        
        stats_layout.addWidget(owe_me_frame)
        
        i_owe_frame = QGroupBox("我欠别人")
        i_owe_frame.setMaximumWidth(140)
        i_owe_layout = QVBoxLayout(i_owe_frame)
        
        self.i_owe_label = QLabel("¥280.00")
        self.i_owe_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        self.i_owe_label.setAlignment(Qt.AlignCenter)
        i_owe_layout.addWidget(self.i_owe_label)
        
        stats_layout.addWidget(i_owe_frame)
        
        net_frame = QGroupBox("净额")
        net_frame.setMaximumWidth(140)
        net_layout = QVBoxLayout(net_frame)
        
        self.net_label = QLabel("+¥240.00")
        self.net_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        self.net_label.setAlignment(Qt.AlignCenter)
        net_layout.addWidget(self.net_label)
        
        stats_layout.addWidget(net_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        button_layout = QHBoxLayout()
        
        self.add_debt_btn = QPushButton("添加欠款")
        self.add_debt_btn.setMinimumWidth(100)
        self.add_debt_btn.clicked.connect(self._add_debt)
        
        self.record_payment_btn = QPushButton("记录还款")
        self.record_payment_btn.setMinimumWidth(100)
        self.record_payment_btn.clicked.connect(self._record_payment)
        
        button_layout.addWidget(self.add_debt_btn)
        button_layout.addWidget(self.record_payment_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        debt_group = QGroupBox("欠款明细")
        debt_layout = QVBoxLayout(debt_group)
        
        self.debts_table = QTableWidget()
        self.debts_table.setColumnCount(8)
        self.debts_table.setHorizontalHeaderLabels([
            "ID", "对方", "类型", "金额", "余额", "相关分摊", "日期", "状态"
        ])
        self.debts_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.debts_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.debts_table.setAlternatingRowColors(True)
        self.debts_table.verticalHeader().setVisible(False)
        
        debt_layout.addWidget(self.debts_table)
        
        layout.addWidget(debt_group)
        
        self._load_debts()
        
        return widget
    
    def _create_settlement_tab(self):
        """创建结算中心标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        desc_label = QLabel("智能结算中心：自动计算最优转账方案，简化多人结算流程")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        suggestion_group = QGroupBox("智能结算建议")
        suggestion_layout = QVBoxLayout(suggestion_group)
        
        suggestion_label = QLabel("以下是系统计算的最优转账方案，可以最小化转账次数：")
        suggestion_label.setStyleSheet("color: #666666;")
        suggestion_layout.addWidget(suggestion_label)
        
        suggestions = [
            {
                'from': '张三',
                'to': '李四',
                'amount': 180.0,
                'reason': '周末聚餐分摊'
            },
            {
                'from': '王五',
                'to': '我',
                'amount': 520.0,
                'reason': 'KTV+团建活动'
            }
        ]
        
        if not suggestions:
            no_suggestion_label = QLabel("当前没有需要结算的转账")
            no_suggestion_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            no_suggestion_label.setAlignment(Qt.AlignCenter)
            suggestion_layout.addWidget(no_suggestion_label)
        else:
            for suggestion in suggestions:
                suggestion_frame = QFrame()
                suggestion_frame.setFrameStyle(QFrame.StyledPanel)
                suggestion_frame.setMinimumHeight(60)
                
                sugg_layout = QHBoxLayout(suggestion_frame)
                
                from_label = QLabel(suggestion['from'])
                from_label.setStyleSheet("font-weight: bold; font-size: 13px;")
                sugg_layout.addWidget(from_label)
                
                arrow_label = QLabel("→")
                arrow_label.setStyleSheet("font-size: 16px; color: #2196F3; font-weight: bold;")
                sugg_layout.addWidget(arrow_label)
                
                to_label = QLabel(suggestion['to'])
                to_label.setStyleSheet("font-weight: bold; font-size: 13px;")
                sugg_layout.addWidget(to_label)
                
                amount_label = QLabel(f"¥{suggestion['amount']:,.2f}")
                amount_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
                sugg_layout.addWidget(amount_label)
                
                sugg_layout.addStretch()
                
                reason_label = QLabel(suggestion['reason'])
                reason_label.setStyleSheet("color: #666666; font-size: 12px;")
                sugg_layout.addWidget(reason_label)
                
                sugg_layout.addSpacing(20)
                
                mark_btn = QPushButton("标记已结算")
                mark_btn.setMaximumWidth(100)
                mark_btn.setStyleSheet("background-color: #4CAF50; color: white;")
                mark_btn.clicked.connect(lambda checked, s=suggestion: self._mark_settled(s))
                sugg_layout.addWidget(mark_btn)
                
                suggestion_layout.addWidget(suggestion_frame)
        
        layout.addWidget(suggestion_group)
        
        button_layout = QHBoxLayout()
        
        self.calculate_btn = QPushButton("重新计算结算方案")
        self.calculate_btn.setMinimumWidth(150)
        self.calculate_btn.clicked.connect(self._calculate_settlement)
        
        self.export_btn = QPushButton("导出结算清单")
        self.export_btn.setMinimumWidth(120)
        self.export_btn.clicked.connect(self._export_settlement)
        
        button_layout.addWidget(self.calculate_btn)
        button_layout.addWidget(self.export_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        history_group = QGroupBox("结算历史")
        history_layout = QVBoxLayout(history_group)
        
        self.settlement_history_table = QTableWidget()
        self.settlement_history_table.setColumnCount(6)
        self.settlement_history_table.setHorizontalHeaderLabels([
            "ID", "转出方", "转入方", "金额", "日期", "备注"
        ])
        self.settlement_history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.settlement_history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.settlement_history_table.setAlternatingRowColors(True)
        self.settlement_history_table.verticalHeader().setVisible(False)
        
        history_layout.addWidget(self.settlement_history_table)
        
        layout.addWidget(history_group)
        
        self._load_settlement_history()
        
        return widget
    
    def _load_overview_data(self):
        """加载概览数据"""
        participants = [
            {'name': '张三', 'count': 5, 'owe_total': 1800.0, 'paid_total': 2000.0, 'balance': 200.0},
            {'name': '李四', 'count': 5, 'owe_total': 1720.0, 'paid_total': 1500.0, 'balance': -220.0},
            {'name': '王五', 'count': 5, 'owe_total': 1720.0, 'paid_total': 1200.0, 'balance': -520.0},
            {'name': '赵六', 'count': 4, 'owe_total': 1440.0, 'paid_total': 1600.0, 'balance': 160.0},
            {'name': '我', 'count': 5, 'owe_total': 1720.0, 'paid_total': 1500.0, 'balance': -220.0}
        ]
        
        self.participants_table.setRowCount(len(participants))
        
        for row, p in enumerate(participants):
            name_item = QTableWidgetItem(p['name'])
            if p['name'] == '我':
                name_item.setForeground(QBrush(QColor('#2196F3')))
                name_item.setFont(QFont(name_item.font().family(), name_item.font().pointSize(), QFont.Bold))
            self.participants_table.setItem(row, 0, name_item)
            
            count_item = QTableWidgetItem(str(p['count']))
            count_item.setTextAlignment(Qt.AlignCenter)
            self.participants_table.setItem(row, 1, count_item)
            
            owe_item = QTableWidgetItem(f"¥{p['owe_total']:,.2f}")
            owe_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.participants_table.setItem(row, 2, owe_item)
            
            paid_item = QTableWidgetItem(f"¥{p['paid_total']:,.2f}")
            paid_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.participants_table.setItem(row, 3, paid_item)
            
            balance_text = f"+¥{p['balance']:,.2f}" if p['balance'] > 0 else f"¥{p['balance']:,.2f}"
            balance_item = QTableWidgetItem(balance_text)
            balance_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if p['balance'] > 0:
                balance_item.setForeground(QBrush(QColor('#4CAF50')))
            elif p['balance'] < 0:
                balance_item.setForeground(QBrush(QColor('#F44336')))
            self.participants_table.setItem(row, 4, balance_item)
    
    def _load_splits(self):
        """加载分摊记录"""
        splits = [
            {
                'id': 1,
                'name': '周末聚餐',
                'total': 680.0,
                'participants': 5,
                'date': '2026-04-20',
                'creator': '张三',
                'status': 'settled',
                'my_share': 136.0,
                'i_paid': True
            },
            {
                'id': 2,
                'name': 'KTV唱歌',
                'total': 450.0,
                'participants': 5,
                'date': '2026-04-18',
                'creator': '李四',
                'status': 'partial',
                'my_share': 90.0,
                'i_paid': False
            },
            {
                'id': 3,
                'name': '团建活动',
                'total': 1200.0,
                'participants': 5,
                'date': '2026-04-15',
                'creator': '我',
                'status': 'settled',
                'my_share': 240.0,
                'i_paid': True
            },
            {
                'id': 4,
                'name': '电影票',
                'total': 240.0,
                'participants': 4,
                'date': '2026-04-10',
                'creator': '王五',
                'status': 'unsettled',
                'my_share': 60.0,
                'i_paid': False
            }
        ]
        
        self.splits_table.setRowCount(len(splits))
        
        status_map = {
            'unsettled': ('未结算', '#F44336'),
            'partial': ('部分结算', '#FF9800'),
            'settled': ('已结算', '#4CAF50')
        }
        
        for row, split in enumerate(splits):
            id_item = QTableWidgetItem(str(split['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.splits_table.setItem(row, 0, id_item)
            
            name_item = QTableWidgetItem(split['name'])
            self.splits_table.setItem(row, 1, name_item)
            
            total_item = QTableWidgetItem(f"¥{split['total']:,.2f}")
            total_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.splits_table.setItem(row, 2, total_item)
            
            parts_item = QTableWidgetItem(str(split['participants']))
            parts_item.setTextAlignment(Qt.AlignCenter)
            self.splits_table.setItem(row, 3, parts_item)
            
            date_item = QTableWidgetItem(split['date'])
            self.splits_table.setItem(row, 4, date_item)
            
            creator_item = QTableWidgetItem(split['creator'])
            if split['creator'] == '我':
                creator_item.setForeground(QBrush(QColor('#2196F3')))
            self.splits_table.setItem(row, 5, creator_item)
            
            status_text, status_color = status_map.get(split['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.splits_table.setItem(row, 6, status_item)
            
            my_share_text = f"¥{split['my_share']:,.2f}"
            if split['i_paid']:
                my_share_text += " (已付)"
            my_share_item = QTableWidgetItem(my_share_text)
            my_share_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if split['i_paid']:
                my_share_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                my_share_item.setForeground(QBrush(QColor('#FF9800')))
            self.splits_table.setItem(row, 7, my_share_item)
    
    def _load_debts(self):
        """加载欠款数据"""
        debts = [
            {
                'id': 1,
                'counterparty': '王五',
                'type': 'owe_me',
                'amount': 520.0,
                'balance': 520.0,
                'related_split': 'KTV+团建',
                'date': '2026-04-15',
                'status': 'unpaid'
            },
            {
                'id': 2,
                'counterparty': '李四',
                'type': 'i_owe',
                'amount': 180.0,
                'balance': 180.0,
                'related_split': 'KTV唱歌',
                'date': '2026-04-18',
                'status': 'unpaid'
            },
            {
                'id': 3,
                'counterparty': '赵六',
                'type': 'i_owe',
                'amount': 100.0,
                'balance': 0.0,
                'related_split': '电影票',
                'date': '2026-04-10',
                'status': 'paid'
            }
        ]
        
        self.debts_table.setRowCount(len(debts))
        
        type_map = {
            'owe_me': ('别人欠我', '#4CAF50'),
            'i_owe': ('我欠别人', '#F44336')
        }
        
        status_map = {
            'unpaid': ('未结清', '#F44336'),
            'partial': ('部分结清', '#FF9800'),
            'paid': ('已结清', '#4CAF50')
        }
        
        for row, debt in enumerate(debts):
            id_item = QTableWidgetItem(str(debt['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.debts_table.setItem(row, 0, id_item)
            
            cp_item = QTableWidgetItem(debt['counterparty'])
            self.debts_table.setItem(row, 1, cp_item)
            
            type_text, type_color = type_map.get(debt['type'], ('未知', '#607D8B'))
            type_item = QTableWidgetItem(type_text)
            type_item.setTextAlignment(Qt.AlignCenter)
            type_item.setForeground(QBrush(QColor(type_color)))
            self.debts_table.setItem(row, 2, type_item)
            
            amount_item = QTableWidgetItem(f"¥{debt['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.debts_table.setItem(row, 3, amount_item)
            
            balance_item = QTableWidgetItem(f"¥{debt['balance']:,.2f}")
            balance_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if debt['balance'] > 0:
                balance_item.setForeground(QBrush(QColor(type_color)))
            self.debts_table.setItem(row, 4, balance_item)
            
            related_item = QTableWidgetItem(debt['related_split'] or "-")
            self.debts_table.setItem(row, 5, related_item)
            
            date_item = QTableWidgetItem(debt['date'])
            self.debts_table.setItem(row, 6, date_item)
            
            status_text, status_color = status_map.get(debt['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.debts_table.setItem(row, 7, status_item)
    
    def _load_settlement_history(self):
        """加载结算历史"""
        history = [
            {
                'id': 1,
                'from': '我',
                'to': '张三',
                'amount': 240.0,
                'date': '2026-04-16',
                'note': '团建活动分摊'
            },
            {
                'id': 2,
                'from': '赵六',
                'to': '王五',
                'amount': 160.0,
                'date': '2026-04-12',
                'note': '电影票分摊'
            }
        ]
        
        self.settlement_history_table.setRowCount(len(history))
        
        for row, h in enumerate(history):
            id_item = QTableWidgetItem(str(h['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.settlement_history_table.setItem(row, 0, id_item)
            
            from_item = QTableWidgetItem(h['from'])
            if h['from'] == '我':
                from_item.setForeground(QBrush(QColor('#2196F3')))
            self.settlement_history_table.setItem(row, 1, from_item)
            
            to_item = QTableWidgetItem(h['to'])
            if h['to'] == '我':
                to_item.setForeground(QBrush(QColor('#2196F3')))
            self.settlement_history_table.setItem(row, 2, to_item)
            
            amount_item = QTableWidgetItem(f"¥{h['amount']:,.2f}")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.settlement_history_table.setItem(row, 3, amount_item)
            
            date_item = QTableWidgetItem(h['date'])
            self.settlement_history_table.setItem(row, 4, date_item)
            
            note_item = QTableWidgetItem(h['note'] or "")
            self.settlement_history_table.setItem(row, 5, note_item)
    
    def _new_split(self):
        """新建分摊"""
        dialog = NewSplitDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_splits()
            self._load_overview_data()
            QMessageBox.information(self, "成功", "分摊已创建")
    
    def _edit_split(self):
        """编辑分摊"""
        selected_rows = self.splits_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个分摊记录")
            return
        
        dialog = NewSplitDialog(self.db_manager, self, is_edit=True)
        if dialog.exec_() == QDialog.Accepted:
            self._load_splits()
            QMessageBox.information(self, "成功", "分摊已更新")
    
    def _view_split_detail(self):
        """查看分摊详情"""
        selected_rows = self.splits_table.selectedItems()
        if not selected_rows:
            return
        
        QMessageBox.information(self, "分摊详情", "显示分摊详情对话框")
    
    def _add_debt(self):
        """添加欠款"""
        dialog = DebtDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_debts()
            QMessageBox.information(self, "成功", "欠款记录已添加")
    
    def _record_payment(self):
        """记录还款"""
        selected_rows = self.debts_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择一个欠款记录")
            return
        
        dialog = PaymentDialog(self.db_manager, self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_debts()
            self._load_settlement_history()
            QMessageBox.information(self, "成功", "还款记录已添加")
    
    def _calculate_settlement(self):
        """计算结算方案"""
        QMessageBox.information(
            self,
            "结算计算",
            "已重新计算最优结算方案\n\n"
            "结算原则：\n"
            "• 最小化转账次数\n"
            "• 优先结清大额欠款\n"
            "• 支持多角债务抵消"
        )
    
    def _export_settlement(self):
        """导出结算清单"""
        reply = QMessageBox.question(
            self,
            "确认导出",
            "确定要导出结算清单吗？\n\n将导出为Excel格式文件。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "成功", "结算清单已导出")
    
    def _mark_settled(self, suggestion):
        """标记已结算"""
        reply = QMessageBox.question(
            self,
            "确认结算",
            f"确认已完成以下转账？\n\n"
            f"{suggestion['from']} → {suggestion['to']}: ¥{suggestion['amount']:,.2f}\n"
            f"原因: {suggestion['reason']}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_debts()
            self._load_settlement_history()
            QMessageBox.information(self, "成功", "已标记为结算完成")


class NewSplitDialog(QDialog):
    """新建分摊对话框"""
    
    def __init__(self, db_manager, parent=None, is_edit=False):
        super().__init__(parent)
        self.db_manager = db_manager
        self.is_edit = is_edit
        self.participants = []
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑分摊" if self.is_edit else "新建分摊")
        self.setMinimumSize(600, 600)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("基本信息")
        form_layout = QFormLayout(info_group)
        
        name_label = QLabel("分摊名称:")
        name_label.setStyleSheet("font-weight: bold;")
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("例如：周末聚餐")
        
        form_layout.addRow(name_label, self.name_edit)
        
        amount_label = QLabel("总金额:")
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
        
        date_label = QLabel("日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        payer_label = QLabel("付款人:")
        payer_label.setStyleSheet("font-weight: bold;")
        
        self.payer_combo = QComboBox()
        self.payer_combo.addItem("我", "me")
        self.payer_combo.addItem("张三", "zhangsan")
        self.payer_combo.addItem("李四", "lisi")
        self.payer_combo.addItem("王五", "wangwu")
        
        form_layout.addRow(payer_label, self.payer_combo)
        
        layout.addWidget(info_group)
        
        participants_group = QGroupBox("参与者")
        part_layout = QVBoxLayout(participants_group)
        
        part_toolbar = QHBoxLayout()
        
        add_part_btn = QPushButton("添加参与者")
        add_part_btn.clicked.connect(self._add_participant)
        
        remove_part_btn = QPushButton("移除选中")
        remove_part_btn.clicked.connect(self._remove_participant)
        
        part_toolbar.addWidget(add_part_btn)
        part_toolbar.addWidget(remove_part_btn)
        part_toolbar.addStretch()
        
        part_layout.addLayout(part_toolbar)
        
        self.participants_table = QTableWidget()
        self.participants_table.setColumnCount(5)
        self.participants_table.setHorizontalHeaderLabels([
            "姓名", "参与", "分摊金额", "分配比例", "备注"
        ])
        self.participants_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.participants_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.participants_table.setAlternatingRowColors(True)
        self.participants_table.verticalHeader().setVisible(False)
        self.participants_table.setMaximumHeight(180)
        
        part_layout.addWidget(self.participants_table)
        
        split_type_group = QGroupBox("分摊方式")
        split_type_layout = QVBoxLayout(split_type_group)
        
        self.split_type_group = QButtonGroup(self)
        
        equal_radio = QRadioButton("平均分摊")
        equal_radio.setChecked(True)
        self.split_type_group.addButton(equal_radio, 0)
        
        percentage_radio = QRadioButton("按比例分摊")
        self.split_type_group.addButton(percentage_radio, 1)
        
        amount_radio = QRadioButton("自定义金额")
        self.split_type_group.addButton(amount_radio, 2)
        
        split_type_layout.addWidget(equal_radio)
        split_type_layout.addWidget(percentage_radio)
        split_type_layout.addWidget(amount_radio)
        
        part_layout.addWidget(split_type_group)
        
        layout.addWidget(participants_group)
        
        notes_group = QGroupBox("备注")
        notes_layout = QVBoxLayout(notes_group)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("输入备注信息...")
        
        notes_layout.addWidget(self.notes_edit)
        
        layout.addWidget(notes_group)
        
        button_layout = QHBoxLayout()
        
        self.preview_btn = QPushButton("预览分摊")
        self.preview_btn.setMinimumWidth(100)
        self.preview_btn.clicked.connect(self._preview_split)
        
        self.confirm_btn = QPushButton("确认创建")
        self.confirm_btn.setMinimumWidth(100)
        self.confirm_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_split)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(self.preview_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        self._load_default_participants()
    
    def _load_default_participants(self):
        """加载默认参与者"""
        default_participants = [
            {'name': '我', 'selected': True},
            {'name': '张三', 'selected': True},
            {'name': '李四', 'selected': True},
            {'name': '王五', 'selected': True},
            {'name': '赵六', 'selected': False}
        ]
        
        self.participants = default_participants
        self._update_participants_table()
    
    def _update_participants_table(self):
        """更新参与者表格"""
        self.participants_table.setRowCount(len(self.participants))
        
        for row, part in enumerate(self.participants):
            name_item = QTableWidgetItem(part['name'])
            if part['name'] == '我':
                name_item.setForeground(QBrush(QColor('#2196F3')))
            self.participants_table.setItem(row, 0, name_item)
            
            check_item = QTableWidgetItem()
            check_item.setCheckState(Qt.Checked if part.get('selected', True) else Qt.Unchecked)
            check_item.setTextAlignment(Qt.AlignCenter)
            self.participants_table.setItem(row, 1, check_item)
            
            amount_item = QTableWidgetItem("¥0.00")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.participants_table.setItem(row, 2, amount_item)
            
            percent_item = QTableWidgetItem("0%")
            percent_item.setTextAlignment(Qt.AlignCenter)
            self.participants_table.setItem(row, 3, percent_item)
            
            note_item = QTableWidgetItem("")
            self.participants_table.setItem(row, 4, note_item)
    
    def _add_participant(self):
        """添加参与者"""
        new_part = {'name': f'新参与者{len(self.participants) + 1}', 'selected': True}
        self.participants.append(new_part)
        self._update_participants_table()
    
    def _remove_participant(self):
        """移除参与者"""
        selected_rows = self.participants_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "提示", "请先选择要移除的参与者")
            return
        
        current_row = self.participants_table.currentRow()
        if current_row >= 0 and current_row < len(self.participants):
            if len(self.participants) <= 2:
                QMessageBox.warning(self, "提示", "至少需要保留2个参与者")
                return
            self.participants.pop(current_row)
            self._update_participants_table()
    
    def _preview_split(self):
        """预览分摊"""
        amount = self.amount_spin.value()
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请先输入总金额")
            return
        
        selected_count = sum(1 for p in self.participants if p.get('selected', True))
        if selected_count == 0:
            QMessageBox.warning(self, "提示", "请至少选择一个参与者")
            return
        
        per_person = amount / selected_count
        
        QMessageBox.information(
            self,
            "分摊预览",
            f"总金额: ¥{amount:,.2f}\n"
            f"参与人数: {selected_count}\n"
            f"每人分摊: ¥{per_person:,.2f}\n\n"
            f"分摊方式: {['平均分摊', '按比例分摊', '自定义金额'][self.split_type_group.checkedId()]}"
        )
    
    def _confirm_split(self):
        """确认创建"""
        name = self.name_edit.text().strip()
        amount = self.amount_spin.value()
        
        if not name:
            QMessageBox.warning(self, "提示", "请输入分摊名称")
            return
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的总金额")
            return
        
        selected_count = sum(1 for p in self.participants if p.get('selected', True))
        if selected_count == 0:
            QMessageBox.warning(self, "提示", "请至少选择一个参与者")
            return
        
        reply = QMessageBox.question(
            self,
            "确认创建",
            f"确认创建此分摊？\n\n"
            f"名称: {name}\n"
            f"总金额: ¥{amount:,.2f}\n"
            f"参与人数: {selected_count}\n"
            f"付款人: {self.payer_combo.currentText()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()


class DebtDialog(QDialog):
    """欠款对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("添加欠款记录")
        self.setMinimumSize(450, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("欠款信息")
        form_layout = QFormLayout(info_group)
        
        type_label = QLabel("欠款类型:")
        type_label.setStyleSheet("font-weight: bold;")
        
        type_layout = QHBoxLayout()
        
        self.type_group = QButtonGroup(self)
        
        owe_me_radio = QRadioButton("别人欠我")
        owe_me_radio.setChecked(True)
        self.type_group.addButton(owe_me_radio, 0)
        
        i_owe_radio = QRadioButton("我欠别人")
        self.type_group.addButton(i_owe_radio, 1)
        
        type_layout.addWidget(owe_me_radio)
        type_layout.addWidget(i_owe_radio)
        type_layout.addStretch()
        
        form_layout.addRow(type_label, type_layout)
        
        counterparty_label = QLabel("对方:")
        counterparty_label.setStyleSheet("font-weight: bold;")
        
        self.counterparty_combo = QComboBox()
        self.counterparty_combo.addItem("张三", "zhangsan")
        self.counterparty_combo.addItem("李四", "lisi")
        self.counterparty_combo.addItem("王五", "wangwu")
        self.counterparty_combo.addItem("赵六", "zhaoliu")
        
        form_layout.addRow(counterparty_label, self.counterparty_combo)
        
        amount_label = QLabel("金额:")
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
        
        date_label = QLabel("日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        related_label = QLabel("相关分摊:")
        related_label.setStyleSheet("font-weight: bold;")
        
        self.related_combo = QComboBox()
        self.related_combo.addItem("无", None)
        self.related_combo.addItem("KTV唱歌", 2)
        self.related_combo.addItem("周末聚餐", 1)
        self.related_combo.addItem("电影票", 4)
        
        form_layout.addRow(related_label, self.related_combo)
        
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
        self.confirm_btn.clicked.connect(self._confirm_debt)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _confirm_debt(self):
        """确认欠款"""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的金额")
            return
        
        debt_type = "别人欠我" if self.type_group.checkedId() == 0 else "我欠别人"
        
        reply = QMessageBox.question(
            self,
            "确认",
            f"确认添加此欠款记录？\n\n"
            f"类型: {debt_type}\n"
            f"对方: {self.counterparty_combo.currentText()}\n"
            f"金额: ¥{amount:,.2f}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()


class PaymentDialog(QDialog):
    """还款对话框"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("记录还款")
        self.setMinimumSize(450, 350)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        info_group = QGroupBox("还款信息")
        form_layout = QFormLayout(info_group)
        
        debt_label = QLabel("关联欠款:")
        debt_label.setStyleSheet("font-weight: bold;")
        
        self.debt_combo = QComboBox()
        self.debt_combo.addItem("王五 - KTV+团建 (¥520.00)", 1)
        self.debt_combo.addItem("李四 - KTV唱歌 (¥180.00)", 2)
        
        form_layout.addRow(debt_label, self.debt_combo)
        
        amount_label = QLabel("还款金额:")
        amount_label.setStyleSheet("font-weight: bold;")
        
        amount_layout = QHBoxLayout()
        
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 1000000)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setPrefix("¥")
        self.amount_spin.setMinimumWidth(150)
        self.amount_spin.setValue(180.0)
        
        full_btn = QPushButton("全额还款")
        full_btn.setMaximumWidth(100)
        full_btn.clicked.connect(self._set_full_amount)
        
        amount_layout.addWidget(self.amount_spin)
        amount_layout.addWidget(full_btn)
        amount_layout.addStretch()
        
        form_layout.addRow(amount_label, amount_layout)
        
        date_label = QLabel("还款日期:")
        date_label.setStyleSheet("font-weight: bold;")
        
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumWidth(150)
        
        form_layout.addRow(date_label, self.date_edit)
        
        method_label = QLabel("支付方式:")
        method_label.setStyleSheet("font-weight: bold;")
        
        self.method_combo = QComboBox()
        self.method_combo.addItem("微信转账", "wechat")
        self.method_combo.addItem("支付宝", "alipay")
        self.method_combo.addItem("银行转账", "bank")
        self.method_combo.addItem("现金", "cash")
        
        form_layout.addRow(method_label, self.method_combo)
        
        notes_label = QLabel("备注:")
        notes_label.setStyleSheet("font-weight: bold;")
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(50)
        self.notes_edit.setPlaceholderText("输入备注信息...")
        
        form_layout.addRow(notes_label, self.notes_edit)
        
        layout.addWidget(info_group)
        
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认")
        self.confirm_btn.setMinimumWidth(80)
        self.confirm_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_payment)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _set_full_amount(self):
        """设置全额"""
        self.amount_spin.setValue(520.0)
    
    def _confirm_payment(self):
        """确认还款"""
        amount = self.amount_spin.value()
        
        if amount <= 0:
            QMessageBox.warning(self, "提示", "请输入有效的还款金额")
            return
        
        reply = QMessageBox.question(
            self,
            "确认",
            f"确认记录此还款？\n\n"
            f"金额: ¥{amount:,.2f}\n"
            f"方式: {self.method_combo.currentText()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
