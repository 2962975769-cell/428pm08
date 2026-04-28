#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
管理应用程序配置和主题设置
"""

import json
import os
from datetime import datetime
from PyQt5.QtCore import Qt, QSettings, QDate, QTime
from PyQt5.QtGui import QColor, QPalette
from PyQt5.QtWidgets import QApplication


class AppConfig:
    """应用程序配置管理类"""
    
    def __init__(self, config_file=None):
        if config_file is None:
            # 默认配置文件路径
            config_dir = os.path.join(os.path.expanduser("~"), ".finance_assistant")
            os.makedirs(config_dir, exist_ok=True)
            self.config_file = os.path.join(config_dir, "config.json")
        else:
            self.config_file = config_file
        
        # 默认配置
        self.default_config = {
            "theme": "light",
            "offline_mode": False,
            "encryption_enabled": True,
            "reminder_enabled": True,
            "reminder_time": "20:00",
            "last_reminder_date": None,
            "currency": "CNY",
            "language": "zh_CN",
            "cloud_sync_enabled": False,
            "cloud_service": "none",
            "auto_backup_enabled": True,
            "backup_frequency": "daily",
            "default_account": None
        }
        
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并默认配置和加载的配置
                    config = self.default_config.copy()
                    config.update(loaded_config)
                    return config
            else:
                return self.default_config.copy()
        except Exception as e:
            print("加载配置文件失败: {}".format(e))
            return self.default_config.copy()
    
    def save_config(self):
        """保存配置文件"""
        try:
            config_dir = os.path.dirname(self.config_file)
            os.makedirs(config_dir, exist_ok=True)
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print("保存配置文件失败: {}".format(e))
            return False
    
    def get(self, key, default=None):
        """获取配置值"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """设置配置值"""
        self.config[key] = value
        self.save_config()
    
    # 主题相关
    def get_current_theme(self):
        """获取当前主题"""
        return self.config.get("theme", "light")
    
    def set_current_theme(self, theme):
        """设置当前主题"""
        self.config["theme"] = theme
        self.save_config()
    
    # 离线模式
    def is_offline_mode(self):
        """检查是否是离线模式"""
        return self.config.get("offline_mode", False)
    
    def set_offline_mode(self, enabled):
        """设置离线模式"""
        self.config["offline_mode"] = enabled
        self.save_config()
    
    # 加密相关
    def is_encryption_enabled(self):
        """检查是否启用加密"""
        return self.config.get("encryption_enabled", True)
    
    def set_encryption_enabled(self, enabled):
        """设置是否启用加密"""
        self.config["encryption_enabled"] = enabled
        self.save_config()
    
    # 提醒相关
    def is_reminder_enabled(self):
        """检查是否启用提醒"""
        return self.config.get("reminder_enabled", True)
    
    def set_reminder_enabled(self, enabled):
        """设置是否启用提醒"""
        self.config["reminder_enabled"] = enabled
        self.save_config()
    
    def get_reminder_time(self):
        """获取提醒时间"""
        time_str = self.config.get("reminder_time", "20:00")
        return QTime.fromString(time_str, "HH:mm")
    
    def set_reminder_time(self, time):
        """设置提醒时间"""
        if isinstance(time, QTime):
            self.config["reminder_time"] = time.toString("HH:mm")
        else:
            self.config["reminder_time"] = str(time)
        self.save_config()
    
    def get_last_reminder_date(self):
        """获取上次提醒日期"""
        date_str = self.config.get("last_reminder_date")
        if date_str:
            return QDate.fromString(date_str, "yyyy-MM-dd")
        return QDate(1970, 1, 1)
    
    def set_last_reminder_date(self, date):
        """设置上次提醒日期"""
        if isinstance(date, QDate):
            self.config["last_reminder_date"] = date.toString("yyyy-MM-dd")
        else:
            self.config["last_reminder_date"] = str(date)
        self.save_config()
    
    # 货币相关
    def get_currency(self):
        """获取当前货币"""
        return self.config.get("currency", "CNY")
    
    def set_currency(self, currency):
        """设置当前货币"""
        self.config["currency"] = currency
        self.save_config()


class ThemeManager:
    """主题管理器"""
    
    # 定义可用主题
    THEMES = {
        "light": {
            "name": "浅色主题",
            "background": "#F5F5F5",
            "foreground": "#333333",
            "accent": "#2196F3",
            "secondary": "#607D8B",
            "success": "#4CAF50",
            "warning": "#FF9800",
            "error": "#F44336",
            "income": "#4CAF50",
            "expense": "#F44336",
            "neutral": "#9E9E9E"
        },
        "dark": {
            "name": "深色主题",
            "background": "#121212",
            "foreground": "#E0E0E0",
            "accent": "#64B5F6",
            "secondary": "#90A4AE",
            "success": "#81C784",
            "warning": "#FFB74D",
            "error": "#E57373",
            "income": "#81C784",
            "expense": "#E57373",
            "neutral": "#757575"
        },
        "blue": {
            "name": "蓝色主题",
            "background": "#E3F2FD",
            "foreground": "#1A237E",
            "accent": "#1976D2",
            "secondary": "#5472AE",
            "success": "#388E3C",
            "warning": "#F57C00",
            "error": "#D32F2F",
            "income": "#388E3C",
            "expense": "#D32F2F",
            "neutral": "#78909C"
        },
        "green": {
            "name": "绿色主题",
            "background": "#E8F5E9",
            "foreground": "#1B5E20",
            "accent": "#388E3C",
            "secondary": "#689F38",
            "success": "#43A047",
            "warning": "#FF9800",
            "error": "#E53935",
            "income": "#2E7D32",
            "expense": "#C62828",
            "neutral": "#607D8B"
        },
        "purple": {
            "name": "紫色主题",
            "background": "#F3E5F5",
            "foreground": "#4A148C",
            "accent": "#7B1FA2",
            "secondary": "#5E35B1",
            "success": "#43A047",
            "warning": "#FF9800",
            "error": "#E53935",
            "income": "#2E7D32",
            "expense": "#C62828",
            "neutral": "#607D8B"
        }
    }
    
    @classmethod
    def get_available_themes(cls):
        """获取所有可用主题"""
        return list(cls.THEMES.keys())
    
    @classmethod
    def get_theme_info(cls, theme_name):
        """获取主题信息"""
        return cls.THEMES.get(theme_name, cls.THEMES["light"])
    
    def apply_theme(self, widget, theme_name):
        """应用主题到指定控件"""
        theme = self.get_theme_info(theme_name)
        
        # 创建调色板
        palette = QPalette()
        
        # 设置颜色
        palette.setColor(QPalette.Window, QColor(theme["background"]))
        palette.setColor(QPalette.WindowText, QColor(theme["foreground"]))
        palette.setColor(QPalette.Base, QColor(theme["background"]))
        palette.setColor(QPalette.Text, QColor(theme["foreground"]))
        palette.setColor(QPalette.Button, QColor(theme["accent"]))
        palette.setColor(QPalette.ButtonText, QColor(theme["foreground"]))
        palette.setColor(QPalette.Highlight, QColor(theme["accent"]))
        palette.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
        
        # 应用调色板
        if hasattr(QApplication, 'instance'):
            app = QApplication.instance()
            if app:
                app.setPalette(palette)
        
        # 还可以设置样式表
        style_sheet = self._generate_style_sheet(theme)
        widget.setStyleSheet(style_sheet)
    
    def _generate_style_sheet(self, theme):
        """生成样式表"""
        return """
            QMainWindow, QWidget {{
                background-color: {background};
                color: {foreground};
            }}
            
            QTabWidget::pane {{
                border: 1px solid {secondary};
                background-color: {background};
            }}
            
            QTabBar::tab {{
                background-color: {secondary};
                color: {foreground};
                padding: 8px 16px;
                margin-right: 2px;
            }}
            
            QTabBar::tab:selected {{
                background-color: {accent};
                color: white;
            }}
            
            QTabBar::tab:hover:!selected {{
                background-color: {neutral};
            }}
            
            QPushButton {{
                background-color: {accent};
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }}
            
            QPushButton:hover {{
                background-color: {secondary};
            }}
            
            QPushButton:pressed {{
                background-color: {neutral};
            }}
            
            QTableWidget {{
                background-color: {background};
                color: {foreground};
                gridline-color: {secondary};
            }}
            
            QTableWidget::item:selected {{
                background-color: {accent};
                color: white;
            }}
            
            QHeaderView::section {{
                background-color: {accent};
                color: white;
                padding: 4px;
                font-weight: bold;
            }}
            
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
                background-color: white;
                color: {foreground};
                border: 1px solid {secondary};
                border-radius: 4px;
                padding: 4px;
            }}
            
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
                border: 2px solid {accent};
            }}
            
            QGroupBox {{
                border: 1px solid {secondary};
                border-radius: 4px;
                margin-top: 16px;
                padding-top: 16px;
                font-weight: bold;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px;
            }}
            
            QScrollBar:vertical {{
                background-color: {background};
                width: 12px;
            }}
            
            QScrollBar::handle:vertical {{
                background-color: {secondary};
                border-radius: 6px;
                min-height: 20px;
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """.format(**theme)
