#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人记账助手小程序
功能全面的个人财务管理工具
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QMessageBox
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon

# 导入自定义模块
from config import AppConfig, ThemeManager
from database import DatabaseManager, init_database
from models import Account, Transaction, Budget, Category
from modules.account_manager import AccountManagerWidget
from modules.transaction_manager import TransactionManagerWidget
from modules.budget_manager import BudgetManagerWidget
from modules.analytics import AnalyticsWidget
from modules.family_collaboration import FamilyCollaborationWidget
from modules.settings import SettingsWidget


class PersonalFinanceAssistant(QMainWindow):
    """个人记账助手主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.config = AppConfig()
        self.theme_manager = ThemeManager()
        self.db_manager = DatabaseManager()
        
        self.init_ui()
        self.connect_signals()
        self.check_daily_reminders()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("个人记账助手")
        self.setMinimumSize(1200, 800)
        self.setGeometry(100, 100, 1400, 900)
        
        # 应用主题
        self.apply_theme(self.config.get_current_theme())
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建标签页部件
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        
        # 添加各个功能模块
        self.init_tabs()
        
        main_layout.addWidget(self.tabs)
        
        # 状态栏
        self.statusBar().showMessage("就绪 | 离线模式: {} | 已加密: {}".format(
            "是" if self.config.is_offline_mode() else "否",
            "是" if self.config.is_encryption_enabled() else "否"
        ))
    
    def init_tabs(self):
        """初始化各个功能标签页"""
        # 1. 账户管理
        self.account_manager = AccountManagerWidget(self.db_manager)
        self.tabs.addTab(self.account_manager, "账户管理")
        
        # 2. 交易记录
        self.transaction_manager = TransactionManagerWidget(self.db_manager)
        self.tabs.addTab(self.transaction_manager, "交易记录")
        
        # 3. 预算管理
        self.budget_manager = BudgetManagerWidget(self.db_manager)
        self.tabs.addTab(self.budget_manager, "预算管理")
        
        # 4. 数据分析
        self.analytics = AnalyticsWidget(self.db_manager)
        self.tabs.addTab(self.analytics, "数据分析")
        
        # 5. 家庭协作
        self.family_collab = FamilyCollaborationWidget(self.db_manager)
        self.tabs.addTab(self.family_collab, "家庭协作")
        
        # 6. 设置
        self.settings = SettingsWidget(self.config, self.theme_manager)
        self.tabs.addTab(self.settings, "设置")
    
    def connect_signals(self):
        """连接信号和槽"""
        # 主题变化信号
        self.settings.theme_changed.connect(self.apply_theme)
        
        # 交易添加信号
        self.transaction_manager.transaction_added.connect(self.on_transaction_added)
        
        # 预算变化信号
        self.budget_manager.budget_updated.connect(self.on_budget_updated)
    
    def apply_theme(self, theme_name):
        """应用主题"""
        self.theme_manager.apply_theme(self, theme_name)
        if hasattr(self, 'settings'):
            self.settings.update_theme_display(theme_name)
    
    def on_transaction_added(self, transaction):
        """交易添加后的处理"""
        # 检查预算超支
        self.budget_manager.check_budget_alerts(transaction)
        
        # 更新数据分析
        self.analytics.refresh_data()
        
        # 更新账户余额
        self.account_manager.refresh_accounts()
        
        # 显示提示
        self.statusBar().showMessage("交易已添加: {} - ¥{:.2f}".format(
            transaction.description, transaction.amount
        ), 3000)
    
    def on_budget_updated(self):
        """预算更新后的处理"""
        self.analytics.refresh_data()
        self.statusBar().showMessage("预算已更新", 2000)
    
    def check_daily_reminders(self):
        """检查每日提醒"""
        if self.config.is_reminder_enabled():
            current_time = QDateTime.currentDateTime()
            reminder_time = self.config.get_reminder_time()
            
            # 简化的提醒逻辑
            if self.config.get_last_reminder_date() != current_time.date():
                QMessageBox.information(
                    self,
                    "记账提醒",
                    "记得记录今天的收支哦！\n保持记账习惯，掌控财务状况。"
                )
                self.config.set_last_reminder_date(current_time.date())
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 同步数据
        if not self.config.is_offline_mode():
            self.sync_data()
        
        # 关闭数据库连接
        self.db_manager.close()
        
        event.accept()
    
    def sync_data(self):
        """同步数据到云端"""
        try:
            # 这里可以实现云同步逻辑
            self.statusBar().showMessage("正在同步数据...", 2000)
            # 实际项目中这里会有真实的云同步代码
            self.statusBar().showMessage("数据同步完成", 2000)
        except Exception as e:
            self.statusBar().showMessage("数据同步失败: {}".format(str(e)), 3000)


def main():
    """主函数"""
    # 初始化数据库
    init_database()
    
    # 创建应用
    app = QApplication(sys.argv)
    
    # 设置应用字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    # 创建主窗口
    window = PersonalFinanceAssistant()
    window.show()
    
    # 运行应用
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
