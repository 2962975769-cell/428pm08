#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析模块
实现消费分析与异常检测功能
"""

from datetime import datetime, timedelta
from collections import defaultdict
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QGroupBox, QHeaderView,
    QDateEdit, QComboBox, QScrollArea, QSplitter, QFrame,
    QGridLayout, QMessageBox, QCheckBox
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QColor, QFont, QBrush, QLinearGradient

# 尝试导入matplotlib，如果不可用则使用模拟图表
try:
    import matplotlib
    matplotlib.use('Qt5Agg')
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

from models import AnalyticsResult, Transaction


class AnalyticsWidget(QWidget):
    """数据分析部件"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_analytics()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("数据分析")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 筛选条件
        filter_group = QGroupBox("分析范围")
        filter_layout = QHBoxLayout(filter_group)
        filter_layout.setSpacing(10)
        
        # 日期范围
        date_label = QLabel("日期:")
        filter_layout.addWidget(date_label)
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setMinimumWidth(100)
        filter_layout.addWidget(self.start_date)
        
        to_label = QLabel("至")
        filter_layout.addWidget(to_label)
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setMinimumWidth(100)
        filter_layout.addWidget(self.end_date)
        
        # 快速筛选按钮
        quick_filter_layout = QHBoxLayout()
        
        week_btn = QPushButton("本周")
        week_btn.setMaximumWidth(60)
        week_btn.clicked.connect(self._filter_week)
        
        month_btn = QPushButton("本月")
        month_btn.setMaximumWidth(60)
        month_btn.clicked.connect(self._filter_month)
        
        quarter_btn = QPushButton("本季度")
        quarter_btn.setMaximumWidth(70)
        quarter_btn.clicked.connect(self._filter_quarter)
        
        year_btn = QPushButton("本年")
        year_btn.setMaximumWidth(60)
        year_btn.clicked.connect(self._filter_year)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(60)
        refresh_btn.clicked.connect(self._load_analytics)
        
        quick_filter_layout.addWidget(week_btn)
        quick_filter_layout.addWidget(month_btn)
        quick_filter_layout.addWidget(quarter_btn)
        quick_filter_layout.addWidget(year_btn)
        quick_filter_layout.addWidget(refresh_btn)
        quick_filter_layout.addStretch()
        
        filter_layout.addLayout(quick_filter_layout)
        
        layout.addWidget(filter_group)
        
        # 概览统计
        overview_group = QGroupBox("财务概览")
        overview_layout = QGridLayout(overview_group)
        
        # 总收入
        income_label = QLabel("总收入:")
        income_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(income_label, 0, 0)
        
        self.income_value = QLabel("¥0.00")
        self.income_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        overview_layout.addWidget(self.income_value, 0, 1)
        
        # 总支出
        expense_label = QLabel("总支出:")
        expense_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(expense_label, 0, 2)
        
        self.expense_value = QLabel("¥0.00")
        self.expense_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        overview_layout.addWidget(self.expense_value, 0, 3)
        
        # 净收入
        net_label = QLabel("净收入:")
        net_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(net_label, 0, 4)
        
        self.net_value = QLabel("¥0.00")
        self.net_value.setStyleSheet("font-size: 20px; font-weight: bold;")
        overview_layout.addWidget(self.net_value, 0, 5)
        
        # 交易笔数
        count_label = QLabel("交易笔数:")
        count_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(count_label, 1, 0)
        
        self.count_value = QLabel("0")
        self.count_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        overview_layout.addWidget(self.count_value, 1, 1)
        
        # 平均金额
        avg_label = QLabel("平均金额:")
        avg_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(avg_label, 1, 2)
        
        self.avg_value = QLabel("¥0.00")
        self.avg_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #FF9800;")
        overview_layout.addWidget(self.avg_value, 1, 3)
        
        # 最大交易
        max_label = QLabel("最大交易:")
        max_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        overview_layout.addWidget(max_label, 1, 4)
        
        self.max_value = QLabel("¥0.00")
        self.max_value.setStyleSheet("font-size: 16px; font-weight: bold; color: #9C27B0;")
        overview_layout.addWidget(self.max_value, 1, 5)
        
        layout.addWidget(overview_group)
        
        # 主内容区域 - 分左右两部分
        main_splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：图表区域
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)
        
        # 支出分类图表
        expense_chart_group = QGroupBox("支出分类分析")
        expense_chart_layout = QVBoxLayout(expense_chart_group)
        
        # 如果matplotlib可用，显示图表，否则显示文本分析
        if MATPLOTLIB_AVAILABLE:
            self.expense_chart = ChartWidget()
            expense_chart_layout.addWidget(self.expense_chart)
        else:
            self.expense_text_analysis = QLabel("图表功能需要安装matplotlib库")
            self.expense_text_analysis.setAlignment(Qt.AlignCenter)
            expense_chart_layout.addWidget(self.expense_text_analysis)
        
        left_layout.addWidget(expense_chart_group)
        
        # 收入分类图表
        income_chart_group = QGroupBox("收入分类分析")
        income_chart_layout = QVBoxLayout(income_chart_group)
        
        if MATPLOTLIB_AVAILABLE:
            self.income_chart = ChartWidget()
            income_chart_layout.addWidget(self.income_chart)
        else:
            self.income_text_analysis = QLabel("图表功能需要安装matplotlib库")
            self.income_text_analysis.setAlignment(Qt.AlignCenter)
            income_chart_layout.addWidget(self.income_text_analysis)
        
        left_layout.addWidget(income_chart_group)
        
        main_splitter.addWidget(left_widget)
        
        # 右侧：详细数据
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)
        
        # 支出分类排行
        expense_rank_group = QGroupBox("支出分类排行")
        expense_rank_layout = QVBoxLayout(expense_rank_group)
        
        self.expense_rank_table = QTableWidget()
        self.expense_rank_table.setColumnCount(4)
        self.expense_rank_table.setHorizontalHeaderLabels(["排名", "分类", "金额", "占比"])
        self.expense_rank_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.expense_rank_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.expense_rank_table.setAlternatingRowColors(True)
        self.expense_rank_table.verticalHeader().setVisible(False)
        
        expense_rank_layout.addWidget(self.expense_rank_table)
        right_layout.addWidget(expense_rank_group)
        
        # 异常检测
        anomaly_group = QGroupBox("异常交易检测")
        anomaly_layout = QVBoxLayout(anomaly_group)
        
        self.anomaly_table = QTableWidget()
        self.anomaly_table.setColumnCount(5)
        self.anomaly_table.setHorizontalHeaderLabels(["日期", "分类", "金额", "描述", "异常原因"])
        self.anomaly_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.anomaly_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.anomaly_table.setAlternatingRowColors(True)
        self.anomaly_table.verticalHeader().setVisible(False)
        
        anomaly_layout.addWidget(self.anomaly_table)
        right_layout.addWidget(anomaly_group)
        
        # 每日趋势
        trend_group = QGroupBox("每日收支趋势")
        trend_layout = QVBoxLayout(trend_group)
        
        self.trend_table = QTableWidget()
        self.trend_table.setColumnCount(5)
        self.trend_table.setHorizontalHeaderLabels(["日期", "收入", "支出", "净收入", "交易笔数"])
        self.trend_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.trend_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.trend_table.setAlternatingRowColors(True)
        self.trend_table.verticalHeader().setVisible(False)
        
        trend_layout.addWidget(self.trend_table)
        right_layout.addWidget(trend_group)
        
        main_splitter.addWidget(right_widget)
        
        # 设置分割器比例
        main_splitter.setSizes([600, 600])
        
        layout.addWidget(main_splitter)
    
    def _filter_week(self):
        """筛选本周"""
        today = QDate.currentDate()
        week_start = today.addDays(-today.dayOfWeek() + 1)
        self.start_date.setDate(week_start)
        self.end_date.setDate(today)
        self._load_analytics()
    
    def _filter_month(self):
        """筛选本月"""
        today = QDate.currentDate()
        month_start = QDate(today.year(), today.month(), 1)
        self.start_date.setDate(month_start)
        self.end_date.setDate(today)
        self._load_analytics()
    
    def _filter_quarter(self):
        """筛选本季度"""
        today = QDate.currentDate()
        quarter = (today.month() - 1) // 3 + 1
        quarter_start = QDate(today.year(), (quarter - 1) * 3 + 1, 1)
        self.start_date.setDate(quarter_start)
        self.end_date.setDate(today)
        self._load_analytics()
    
    def _filter_year(self):
        """筛选本年"""
        today = QDate.currentDate()
        year_start = QDate(today.year(), 1, 1)
        self.start_date.setDate(year_start)
        self.end_date.setDate(today)
        self._load_analytics()
    
    def _load_analytics(self):
        """加载分析数据"""
        # 获取筛选条件
        start_date = self.start_date.date().toString(Qt.ISODate)
        end_date = self.end_date.date().toString(Qt.ISODate) + " 23:59:59"
        
        # 获取交易数据
        transactions = self.db_manager.get_transactions(
            start_date=start_date,
            end_date=end_date,
            limit=None
        )
        
        # 分析数据
        self._analyze_transactions(transactions)
        
        # 更新图表
        if MATPLOTLIB_AVAILABLE:
            self._update_charts(transactions)
    
    def _analyze_transactions(self, transactions):
        """分析交易数据"""
        # 统计数据
        total_income = 0.0
        total_expense = 0.0
        count = 0
        max_amount = 0.0
        
        # 分类统计
        income_by_category = defaultdict(float)
        expense_by_category = defaultdict(float)
        
        # 每日统计
        daily_stats = defaultdict(lambda: {'income': 0.0, 'expense': 0.0, 'count': 0})
        
        # 异常检测
        anomalies = []
        
        for transaction in transactions:
            trans_type = transaction['type']
            amount = float(transaction['amount'])
            category_name = transaction.get('category_name') or "未分类"
            
            # 统计总额
            if trans_type == 'income':
                total_income += amount
                income_by_category[category_name] += amount
            else:
                total_expense += amount
                expense_by_category[category_name] += amount
            
            # 最大金额
            if amount > max_amount:
                max_amount = amount
            
            # 每日统计
            transaction_date = str(transaction['transaction_date'])[:10]
            daily_stats[transaction_date]['income'] += amount if trans_type == 'income' else 0
            daily_stats[transaction_date]['expense'] += amount if trans_type == 'expense' else 0
            daily_stats[transaction_date]['count'] += 1
            
            count += 1
        
        # 更新概览统计
        net_income = total_income - total_expense
        avg_amount = (total_income + total_expense) / count if count > 0 else 0.0
        
        self.income_value.setText("¥{:,.2f}".format(total_income))
        self.expense_value.setText("¥{:,.2f}".format(total_expense))
        self.net_value.setText("¥{:,.2f}".format(net_income))
        
        if net_income >= 0:
            self.net_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #4CAF50;")
        else:
            self.net_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #F44336;")
        
        self.count_value.setText(str(count))
        self.avg_value.setText("¥{:,.2f}".format(avg_amount))
        self.max_value.setText("¥{:,.2f}".format(max_amount))
        
        # 更新支出分类排行
        self._update_expense_rank(expense_by_category, total_expense)
        
        # 更新每日趋势
        self._update_daily_trend(daily_stats)
        
        # 异常检测
        self._detect_anomalies(transactions, expense_by_category, total_expense, count)
    
    def _update_expense_rank(self, expense_by_category, total_expense):
        """更新支出分类排行"""
        # 转换为列表并排序
        expense_list = [(category, amount) for category, amount in expense_by_category.items()]
        expense_list.sort(key=lambda x: x[1], reverse=True)
        
        self.expense_rank_table.setRowCount(len(expense_list))
        
        for row, (category, amount) in enumerate(expense_list):
            # 排名
            rank_item = QTableWidgetItem(str(row + 1))
            rank_item.setTextAlignment(Qt.AlignCenter)
            self.expense_rank_table.setItem(row, 0, rank_item)
            
            # 分类
            category_item = QTableWidgetItem(category)
            self.expense_rank_table.setItem(row, 1, category_item)
            
            # 金额
            amount_item = QTableWidgetItem("¥{:,.2f}".format(amount))
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.expense_rank_table.setItem(row, 2, amount_item)
            
            # 占比
            percentage = (amount / total_expense * 100) if total_expense > 0 else 0
            percent_item = QTableWidgetItem("{:.1f}%".format(percentage))
            percent_item.setTextAlignment(Qt.AlignCenter)
            
            if percentage > 30:
                percent_item.setForeground(QBrush(QColor('#F44336')))
            elif percentage > 15:
                percent_item.setForeground(QBrush(QColor('#FF9800')))
            
            self.expense_rank_table.setItem(row, 3, percent_item)
    
    def _update_daily_trend(self, daily_stats):
        """更新每日趋势"""
        # 按日期排序
        dates = sorted(daily_stats.keys())
        
        self.trend_table.setRowCount(len(dates))
        
        for row, date in enumerate(dates):
            stats = daily_stats[date]
            
            # 日期
            date_item = QTableWidgetItem(date)
            date_item.setTextAlignment(Qt.AlignCenter)
            self.trend_table.setItem(row, 0, date_item)
            
            # 收入
            income = stats['income']
            income_item = QTableWidgetItem("¥{:,.2f}".format(income))
            income_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            income_item.setForeground(QBrush(QColor('#4CAF50')))
            self.trend_table.setItem(row, 1, income_item)
            
            # 支出
            expense = stats['expense']
            expense_item = QTableWidgetItem("¥{:,.2f}".format(expense))
            expense_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            expense_item.setForeground(QBrush(QColor('#F44336')))
            self.trend_table.setItem(row, 2, expense_item)
            
            # 净收入
            net = income - expense
            net_item = QTableWidgetItem("¥{:,.2f}".format(net))
            net_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            if net >= 0:
                net_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                net_item.setForeground(QBrush(QColor('#F44336')))
            
            self.trend_table.setItem(row, 3, net_item)
            
            # 交易笔数
            count = stats['count']
            count_item = QTableWidgetItem(str(count))
            count_item.setTextAlignment(Qt.AlignCenter)
            self.trend_table.setItem(row, 4, count_item)
    
    def _detect_anomalies(self, transactions, expense_by_category, total_expense, count):
        """检测异常交易"""
        anomalies = []
        
        if count == 0:
            self.anomaly_table.setRowCount(0)
            return
        
        # 计算平均金额
        avg_amount = total_expense / count if count > 0 else 0
        
        # 异常检测规则
        for transaction in transactions:
            trans_type = transaction['type']
            amount = float(transaction['amount'])
            category_name = transaction.get('category_name') or "未分类"
            
            anomaly_reasons = []
            
            # 规则1：单笔金额超过平均值的3倍
            if amount > avg_amount * 3 and trans_type == 'expense':
                anomaly_reasons.append("金额异常（超过平均值3倍）")
            
            # 规则2：凌晨交易
            transaction_date = str(transaction['transaction_date'])
            if ' 00:' in transaction_date or ' 01:' in transaction_date or ' 02:' in transaction_date:
                anomaly_reasons.append("时间异常（凌晨交易）")
            
            # 规则3：大金额未分类
            if amount > 1000 and category_name == "未分类":
                anomaly_reasons.append("未分类大金额交易")
            
            # 规则4：用户标记的异常
            if transaction.get('is_flagged'):
                anomaly_reasons.append("用户标记异常")
            
            if anomaly_reasons:
                anomalies.append({
                    'date': transaction_date,
                    'category': category_name,
                    'amount': amount,
                    'description': transaction.get('description') or "",
                    'reasons': "; ".join(anomaly_reasons)
                })
        
        # 按金额排序
        anomalies.sort(key=lambda x: x['amount'], reverse=True)
        
        self.anomaly_table.setRowCount(len(anomalies))
        
        for row, anomaly in enumerate(anomalies):
            # 日期
            date_item = QTableWidgetItem(anomaly['date'][:19] if len(anomaly['date']) > 19 else anomaly['date'])
            self.anomaly_table.setItem(row, 0, date_item)
            
            # 分类
            category_item = QTableWidgetItem(anomaly['category'])
            self.anomaly_table.setItem(row, 1, category_item)
            
            # 金额
            amount_item = QTableWidgetItem("¥{:,.2f}".format(anomaly['amount']))
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amount_item.setForeground(QBrush(QColor('#F44336')))
            self.anomaly_table.setItem(row, 2, amount_item)
            
            # 描述
            desc_item = QTableWidgetItem(anomaly['description'])
            self.anomaly_table.setItem(row, 3, desc_item)
            
            # 异常原因
            reason_item = QTableWidgetItem(anomaly['reasons'])
            reason_item.setForeground(QBrush(QColor('#FF9800')))
            self.anomaly_table.setItem(row, 4, reason_item)
    
    def _update_charts(self, transactions):
        """更新图表"""
        # 支出分类饼图
        expense_by_category = defaultdict(float)
        income_by_category = defaultdict(float)
        
        for transaction in transactions:
            trans_type = transaction['type']
            amount = float(transaction['amount'])
            category_name = transaction.get('category_name') or "未分类"
            
            if trans_type == 'income':
                income_by_category[category_name] += amount
            else:
                expense_by_category[category_name] += amount
        
        # 更新支出图表
        if expense_by_category:
            categories = list(expense_by_category.keys())
            amounts = list(expense_by_category.values())
            self.expense_chart.plot_piechart(categories, amounts, "支出分类")
        else:
            self.expense_chart.clear()
        
        # 更新收入图表
        if income_by_category:
            categories = list(income_by_category.keys())
            amounts = list(income_by_category.values())
            self.income_chart.plot_piechart(categories, amounts, "收入分类")
        else:
            self.income_chart.clear()
    
    def refresh_data(self):
        """刷新数据"""
        self._load_analytics()


class ChartWidget(QWidget):
    """图表部件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)
        
        self.axes = None
    
    def plot_piechart(self, categories, amounts, title):
        """绘制饼图"""
        self.figure.clear()
        
        # 颜色方案
        colors = ['#F44336', '#E91E63', '#9C27B0', '#673AB7', '#3F51B5',
                  '#2196F3', '#03A9F4', '#00BCD4', '#009688', '#4CAF50',
                  '#8BC34A', '#CDDC39', '#FFEB3B', '#FFC107', '#FF9800']
        
        # 如果分类太多，合并小分类
        if len(categories) > 8:
            # 按金额排序
            sorted_items = sorted(zip(categories, amounts), key=lambda x: x[1], reverse=True)
            
            # 取前7个，其余合并为"其他"
            main_categories = [item[0] for item in sorted_items[:7]]
            main_amounts = [item[1] for item in sorted_items[:7]]
            
            other_amount = sum(item[1] for item in sorted_items[7:])
            if other_amount > 0:
                main_categories.append("其他")
                main_amounts.append(other_amount)
            
            categories = main_categories
            amounts = main_amounts
        
        # 创建饼图
        ax = self.figure.add_subplot(111)
        
        # 计算百分比
        total = sum(amounts)
        if total > 0:
            percentages = [100 * amount / total for amount in amounts]
            labels = ["{} ({:.1f}%)".format(cat, pct) for cat, pct in zip(categories, percentages)]
        else:
            labels = categories
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=labels,
            colors=colors[:len(categories)],
            autopct='%1.1f%%',
            startangle=90,
            textprops={'fontsize': 8}
        )
        
        # 确保饼图是圆形
        ax.set_aspect('equal')
        
        # 添加标题
        ax.set_title(title, fontsize=12, fontweight='bold')
        
        # 更新画布
        self.canvas.draw()
    
    def clear(self):
        """清除图表"""
        self.figure.clear()
        self.canvas.draw()
