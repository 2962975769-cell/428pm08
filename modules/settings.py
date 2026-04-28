#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
设置模块
实现个性化主题、隐私设置、数据管理等功能
"""

from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QScrollArea, QSplitter, QFrame,
    QGridLayout, QCheckBox, QRadioButton, QButtonGroup,
    QTimeEdit, QSpinBox, QFileDialog, QProgressBar, QTabWidget
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate, QTime
from PyQt5.QtGui import QColor, QFont, QBrush, QPalette

from config import ThemeManager


class SettingsWidget(QWidget):
    """设置部件"""
    
    theme_changed = pyqtSignal(str)
    
    def __init__(self, config, theme_manager, parent=None):
        super().__init__(parent)
        self.config = config
        self.theme_manager = theme_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("设置")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 创建标签页
        self.tabs = QTabWidget()
        
        # 1. 外观设置
        appearance_widget = self._create_appearance_widget()
        self.tabs.addTab(appearance_widget, "外观设置")
        
        # 2. 隐私安全
        privacy_widget = self._create_privacy_widget()
        self.tabs.addTab(privacy_widget, "隐私安全")
        
        # 3. 提醒设置
        reminder_widget = self._create_reminder_widget()
        self.tabs.addTab(reminder_widget, "提醒设置")
        
        # 4. 数据管理
        data_widget = self._create_data_widget()
        self.tabs.addTab(data_widget, "数据管理")
        
        # 5. 关于
        about_widget = self._create_about_widget()
        self.tabs.addTab(about_widget, "关于")
        
        layout.addWidget(self.tabs)
    
    def _create_appearance_widget(self):
        """创建外观设置部件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 主题设置
        theme_group = QGroupBox("主题设置")
        theme_layout = QVBoxLayout(theme_group)
        
        # 主题选择
        theme_select_layout = QHBoxLayout()
        
        theme_label = QLabel("选择主题:")
        theme_label.setStyleSheet("font-weight: bold;")
        theme_select_layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.setMinimumWidth(200)
        
        # 添加可用主题
        themes = ThemeManager.get_available_themes()
        for theme_name in themes:
            theme_info = ThemeManager.get_theme_info(theme_name)
            self.theme_combo.addItem(theme_info['name'], theme_name)
        
        # 设置当前主题
        current_theme = self.config.get_current_theme()
        index = self.theme_combo.findData(current_theme)
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)
        
        theme_select_layout.addWidget(self.theme_combo)
        theme_select_layout.addStretch()
        
        theme_layout.addLayout(theme_select_layout)
        
        # 主题预览
        preview_label = QLabel("主题预览:")
        preview_label.setStyleSheet("font-weight: bold;")
        theme_layout.addWidget(preview_label)
        
        # 预览区域
        self.preview_frame = QFrame()
        self.preview_frame.setFrameStyle(QFrame.StyledPanel)
        self.preview_frame.setMinimumHeight(100)
        
        preview_layout = QHBoxLayout(self.preview_frame)
        
        # 预览颜色块
        self.preview_colors = {}
        colors_info = [
            ('背景', 'background'),
            ('强调', 'accent'),
            ('成功', 'success'),
            ('警告', 'warning'),
            ('错误', 'error'),
            ('收入', 'income'),
            ('支出', 'expense')
        ]
        
        for label_text, color_key in colors_info:
            color_frame = QFrame()
            color_frame.setMinimumSize(60, 60)
            color_frame.setFrameStyle(QFrame.StyledPanel)
            
            color_layout = QVBoxLayout(color_frame)
            color_label = QLabel(label_text)
            color_label.setAlignment(Qt.AlignCenter)
            color_layout.addWidget(color_label)
            
            preview_layout.addWidget(color_frame)
            self.preview_colors[color_key] = color_frame
        
        preview_layout.addStretch()
        theme_layout.addWidget(self.preview_frame)
        
        # 应用按钮
        apply_btn_layout = QHBoxLayout()
        
        self.apply_theme_btn = QPushButton("应用主题")
        self.apply_theme_btn.setMinimumWidth(100)
        self.apply_theme_btn.clicked.connect(self._apply_theme)
        
        apply_btn_layout.addStretch()
        apply_btn_layout.addWidget(self.apply_theme_btn)
        
        theme_layout.addLayout(apply_btn_layout)
        
        layout.addWidget(theme_group)
        
        # 字体设置
        font_group = QGroupBox("界面设置")
        font_layout = QFormLayout(font_group)
        
        # 语言
        language_label = QLabel("语言:")
        language_label.setStyleSheet("font-weight: bold;")
        
        self.language_combo = QComboBox()
        self.language_combo.addItem("简体中文", "zh_CN")
        self.language_combo.addItem("English", "en_US")
        
        # 设置当前语言
        current_lang = self.config.get('language', 'zh_CN')
        index = self.language_combo.findData(current_lang)
        if index >= 0:
            self.language_combo.setCurrentIndex(index)
        
        font_layout.addRow(language_label, self.language_combo)
        
        # 默认货币
        currency_label = QLabel("默认货币:")
        currency_label.setStyleSheet("font-weight: bold;")
        
        self.currency_combo = QComboBox()
        currencies = [
            ('CNY', '人民币 (¥)'),
            ('USD', '美元 ($)'),
            ('EUR', '欧元 (€)'),
            ('GBP', '英镑 (£)'),
            ('JPY', '日元 (¥)')
        ]
        
        for value, label in currencies:
            self.currency_combo.addItem(label, value)
        
        # 设置当前货币
        current_currency = self.config.get_currency()
        index = self.currency_combo.findData(current_currency)
        if index >= 0:
            self.currency_combo.setCurrentIndex(index)
        
        font_layout.addRow(currency_label, self.currency_combo)
        
        # 保存按钮
        save_btn_layout = QHBoxLayout()
        
        self.save_appearance_btn = QPushButton("保存设置")
        self.save_appearance_btn.setMinimumWidth(100)
        self.save_appearance_btn.clicked.connect(self._save_appearance_settings)
        
        save_btn_layout.addStretch()
        save_btn_layout.addWidget(self.save_appearance_btn)
        
        font_layout.addRow(save_btn_layout)
        
        layout.addWidget(font_group)
        layout.addStretch()
        
        # 更新预览
        self._update_theme_preview()
        
        # 连接主题选择信号
        self.theme_combo.currentIndexChanged.connect(self._update_theme_preview)
        
        return widget
    
    def _create_privacy_widget(self):
        """创建隐私安全部件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 数据加密
        encryption_group = QGroupBox("数据加密")
        encryption_layout = QVBoxLayout(encryption_group)
        
        # 加密说明
        encryption_desc = QLabel(
            "启用数据加密可以保护您的财务数据安全。\n"
            "所有敏感数据将使用AES加密算法进行加密存储。"
        )
        encryption_desc.setStyleSheet("color: #666666;")
        encryption_layout.addWidget(encryption_desc)
        
        # 启用加密
        self.encryption_check = QCheckBox("启用数据加密")
        self.encryption_check.setChecked(self.config.is_encryption_enabled())
        encryption_layout.addWidget(self.encryption_check)
        
        # 密码设置
        password_group = QGroupBox("加密密码")
        password_form = QFormLayout(password_group)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setPlaceholderText("请输入加密密码")
        password_form.addRow("密码:", self.password_edit)
        
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setEchoMode(QLineEdit.Password)
        self.confirm_password_edit.setPlaceholderText("请确认密码")
        password_form.addRow("确认密码:", self.confirm_password_edit)
        
        encryption_layout.addWidget(password_group)
        
        layout.addWidget(encryption_group)
        
        # 云同步设置
        cloud_group = QGroupBox("云同步设置")
        cloud_layout = QVBoxLayout(cloud_group)
        
        # 同步说明
        cloud_desc = QLabel(
            "启用云同步可以将您的数据备份到云端，\n"
            "确保数据安全并支持多设备同步。"
        )
        cloud_desc.setStyleSheet("color: #666666;")
        cloud_layout.addWidget(cloud_desc)
        
        # 启用云同步
        self.cloud_sync_check = QCheckBox("启用云同步")
        self.cloud_sync_check.setChecked(self.config.get('cloud_sync_enabled', False))
        cloud_layout.addWidget(self.cloud_sync_check)
        
        # 云服务选择
        service_layout = QFormLayout()
        
        self.service_combo = QComboBox()
        cloud_services = [
            ('none', '无'),
            ('webdav', 'WebDAV'),
            ('dropbox', 'Dropbox'),
            ('googledrive', 'Google Drive')
        ]
        
        for value, label in cloud_services:
            self.service_combo.addItem(label, value)
        
        current_service = self.config.get('cloud_service', 'none')
        index = self.service_combo.findData(current_service)
        if index >= 0:
            self.service_combo.setCurrentIndex(index)
        
        service_layout.addRow("云服务:", self.service_combo)
        
        cloud_layout.addLayout(service_layout)
        
        layout.addWidget(cloud_group)
        
        # 离线模式
        offline_group = QGroupBox("离线模式")
        offline_layout = QVBoxLayout(offline_group)
        
        # 离线说明
        offline_desc = QLabel(
            "离线模式下，所有操作都将在本地进行，\n"
            "不会尝试连接云服务进行同步。"
        )
        offline_desc.setStyleSheet("color: #666666;")
        offline_layout.addWidget(offline_desc)
        
        # 启用离线模式
        self.offline_check = QCheckBox("启用离线模式")
        self.offline_check.setChecked(self.config.is_offline_mode())
        offline_layout.addWidget(self.offline_check)
        
        layout.addWidget(offline_group)
        
        # 保存按钮
        save_btn_layout = QHBoxLayout()
        
        self.save_privacy_btn = QPushButton("保存隐私设置")
        self.save_privacy_btn.setMinimumWidth(120)
        self.save_privacy_btn.clicked.connect(self._save_privacy_settings)
        
        save_btn_layout.addStretch()
        save_btn_layout.addWidget(self.save_privacy_btn)
        
        layout.addLayout(save_btn_layout)
        layout.addStretch()
        
        return widget
    
    def _create_reminder_widget(self):
        """创建提醒设置部件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 记账提醒
        reminder_group = QGroupBox("记账提醒")
        reminder_layout = QVBoxLayout(reminder_group)
        
        # 提醒说明
        reminder_desc = QLabel(
            "设置每日记账提醒，帮助您养成良好的记账习惯。\n"
            "系统将在指定时间提醒您记录当天的收支。"
        )
        reminder_desc.setStyleSheet("color: #666666;")
        reminder_layout.addWidget(reminder_desc)
        
        # 启用提醒
        self.reminder_check = QCheckBox("启用记账提醒")
        self.reminder_check.setChecked(self.config.is_reminder_enabled())
        reminder_layout.addWidget(self.reminder_check)
        
        # 提醒时间
        time_layout = QFormLayout()
        
        self.reminder_time_edit = QTimeEdit()
        self.reminder_time_edit.setTime(self.config.get_reminder_time())
        self.reminder_time_edit.setDisplayFormat("HH:mm")
        
        time_layout.addRow("提醒时间:", self.reminder_time_edit)
        
        reminder_layout.addLayout(time_layout)
        
        layout.addWidget(reminder_group)
        
        # 预算预警
        budget_alert_group = QGroupBox("预算预警")
        budget_alert_layout = QVBoxLayout(budget_alert_group)
        
        # 预警说明
        budget_desc = QLabel(
            "当预算支出达到预警阈值时，系统将自动提醒您。\n"
            "这有助于您及时控制支出，避免超支。"
        )
        budget_desc.setStyleSheet("color: #666666;")
        budget_alert_layout.addWidget(budget_desc)
        
        # 预警选项
        alert_form = QFormLayout()
        
        # 默认预警阈值
        threshold_label = QLabel("默认预警阈值:")
        threshold_label.setStyleSheet("font-weight: bold;")
        
        threshold_layout = QHBoxLayout()
        
        self.threshold_spin = QSpinBox()
        self.threshold_spin.setRange(1, 100)
        self.threshold_spin.setValue(80)
        self.threshold_spin.setSuffix("%")
        
        threshold_desc = QLabel("(达到此比例时预警)")
        threshold_desc.setStyleSheet("color: #666666;")
        
        threshold_layout.addWidget(self.threshold_spin)
        threshold_layout.addWidget(threshold_desc)
        threshold_layout.addStretch()
        
        alert_form.addRow(threshold_label, threshold_layout)
        
        # 超支提醒
        self.over_budget_check = QCheckBox("超支时立即提醒")
        self.over_budget_check.setChecked(True)
        alert_form.addRow(self.over_budget_check)
        
        # 接近预算提醒
        self.near_budget_check = QCheckBox("接近预算时提醒")
        self.near_budget_check.setChecked(True)
        alert_form.addRow(self.near_budget_check)
        
        budget_alert_layout.addLayout(alert_form)
        
        layout.addWidget(budget_alert_group)
        
        # 异常交易提醒
        anomaly_group = QGroupBox("异常交易提醒")
        anomaly_layout = QVBoxLayout(anomaly_group)
        
        anomaly_desc = QLabel(
            "系统将自动检测异常交易（如大额支出、凌晨交易等），\n"
            "并在发现异常时提醒您确认。"
        )
        anomaly_desc.setStyleSheet("color: #666666;")
        anomaly_layout.addWidget(anomaly_desc)
        
        # 启用异常检测
        self.anomaly_check = QCheckBox("启用异常交易检测")
        self.anomaly_check.setChecked(True)
        anomaly_layout.addWidget(self.anomaly_check)
        
        # 异常检测阈值
        anomaly_form = QFormLayout()
        
        # 大额交易阈值
        large_amount_label = QLabel("大额交易阈值:")
        large_amount_label.setStyleSheet("font-weight: bold;")
        
        large_amount_layout = QHBoxLayout()
        
        self.large_amount_spin = QDoubleSpinBox()
        self.large_amount_spin.setRange(0, 1000000)
        self.large_amount_spin.setValue(1000)
        self.large_amount_spin.setPrefix("¥")
        
        large_amount_desc = QLabel("(超过此金额视为大额交易)")
        large_amount_desc.setStyleSheet("color: #666666;")
        
        large_amount_layout.addWidget(self.large_amount_spin)
        large_amount_layout.addWidget(large_amount_desc)
        large_amount_layout.addStretch()
        
        anomaly_form.addRow(large_amount_label, large_amount_layout)
        
        anomaly_layout.addLayout(anomaly_form)
        
        layout.addWidget(anomaly_group)
        
        # 保存按钮
        save_btn_layout = QHBoxLayout()
        
        self.save_reminder_btn = QPushButton("保存提醒设置")
        self.save_reminder_btn.setMinimumWidth(120)
        self.save_reminder_btn.clicked.connect(self._save_reminder_settings)
        
        save_btn_layout.addStretch()
        save_btn_layout.addWidget(self.save_reminder_btn)
        
        layout.addLayout(save_btn_layout)
        layout.addStretch()
        
        return widget
    
    def _create_data_widget(self):
        """创建数据管理部件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 数据备份
        backup_group = QGroupBox("数据备份")
        backup_layout = QVBoxLayout(backup_group)
        
        # 备份说明
        backup_desc = QLabel(
            "定期备份数据可以防止数据丢失。\n"
            "您可以选择手动备份或设置自动备份。"
        )
        backup_desc.setStyleSheet("color: #666666;")
        backup_layout.addWidget(backup_desc)
        
        # 自动备份
        auto_backup_check = QCheckBox("启用自动备份")
        auto_backup_check.setChecked(self.config.get('auto_backup_enabled', True))
        backup_layout.addWidget(auto_backup_check)
        
        # 备份频率
        freq_layout = QFormLayout()
        
        self.freq_combo = QComboBox()
        frequencies = [
            ('daily', '每日'),
            ('weekly', '每周'),
            ('monthly', '每月')
        ]
        
        for value, label in frequencies:
            self.freq_combo.addItem(label, value)
        
        current_freq = self.config.get('backup_frequency', 'daily')
        index = self.freq_combo.findData(current_freq)
        if index >= 0:
            self.freq_combo.setCurrentIndex(index)
        
        freq_layout.addRow("备份频率:", self.freq_combo)
        
        backup_layout.addLayout(freq_layout)
        
        # 备份操作按钮
        backup_btn_layout = QHBoxLayout()
        
        self.export_btn = QPushButton("导出数据")
        self.export_btn.setMinimumWidth(100)
        self.export_btn.clicked.connect(self._export_data)
        
        self.import_btn = QPushButton("导入数据")
        self.import_btn.setMinimumWidth(100)
        self.import_btn.clicked.connect(self._import_data)
        
        self.backup_now_btn = QPushButton("立即备份")
        self.backup_now_btn.setMinimumWidth(100)
        self.backup_now_btn.clicked.connect(self._backup_now)
        
        backup_btn_layout.addWidget(self.export_btn)
        backup_btn_layout.addWidget(self.import_btn)
        backup_btn_layout.addWidget(self.backup_now_btn)
        backup_btn_layout.addStretch()
        
        backup_layout.addLayout(backup_btn_layout)
        
        layout.addWidget(backup_group)
        
        # 数据清理
        cleanup_group = QGroupBox("数据清理")
        cleanup_layout = QVBoxLayout(cleanup_group)
        
        cleanup_desc = QLabel(
            "清理旧数据可以释放存储空间。\n"
            "注意：此操作不可撤销，请谨慎操作！"
        )
        cleanup_desc.setStyleSheet("color: #666666;")
        cleanup_layout.addWidget(cleanup_desc)
        
        # 清理选项
        cleanup_form = QFormLayout()
        
        # 保留时间
        retention_label = QLabel("保留最近:")
        retention_label.setStyleSheet("font-weight: bold;")
        
        retention_layout = QHBoxLayout()
        
        self.retention_spin = QSpinBox()
        self.retention_spin.setRange(1, 120)
        self.retention_spin.setValue(24)
        
        retention_unit = QLabel("个月的数据")
        retention_unit.setStyleSheet("color: #666666;")
        
        retention_layout.addWidget(self.retention_spin)
        retention_layout.addWidget(retention_unit)
        retention_layout.addStretch()
        
        cleanup_form.addRow(retention_label, retention_layout)
        
        cleanup_layout.addLayout(cleanup_form)
        
        # 清理按钮
        cleanup_btn_layout = QHBoxLayout()
        
        self.cleanup_btn = QPushButton("清理旧数据")
        self.cleanup_btn.setMinimumWidth(100)
        self.cleanup_btn.setStyleSheet("background-color: #F44336;")
        self.cleanup_btn.clicked.connect(self._cleanup_data)
        
        self.clear_all_btn = QPushButton("清空所有数据")
        self.clear_all_btn.setMinimumWidth(120)
        self.clear_all_btn.setStyleSheet("background-color: #F44336;")
        self.clear_all_btn.clicked.connect(self._clear_all_data)
        
        cleanup_btn_layout.addWidget(self.cleanup_btn)
        cleanup_btn_layout.addWidget(self.clear_all_btn)
        cleanup_btn_layout.addStretch()
        
        cleanup_layout.addLayout(cleanup_btn_layout)
        
        layout.addWidget(cleanup_group)
        
        # 同步状态
        sync_group = QGroupBox("同步状态")
        sync_layout = QVBoxLayout(sync_group)
        
        # 同步信息
        sync_info_layout = QFormLayout()
        
        self.last_sync_label = QLabel("从未同步")
        sync_info_layout.addRow("上次同步:", self.last_sync_label)
        
        self.sync_status_label = QLabel("未同步")
        sync_info_layout.addRow("同步状态:", self.sync_status_label)
        
        sync_layout.addLayout(sync_info_layout)
        
        # 同步按钮
        sync_btn_layout = QHBoxLayout()
        
        self.sync_now_btn = QPushButton("立即同步")
        self.sync_now_btn.setMinimumWidth(100)
        self.sync_now_btn.clicked.connect(self._sync_now)
        
        sync_btn_layout.addWidget(self.sync_now_btn)
        sync_btn_layout.addStretch()
        
        sync_layout.addLayout(sync_btn_layout)
        
        layout.addWidget(sync_group)
        layout.addStretch()
        
        return widget
    
    def _create_about_widget(self):
        """创建关于部件"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 应用信息
        app_group = QGroupBox("应用信息")
        app_layout = QVBoxLayout(app_group)
        
        # 应用名称
        name_label = QLabel("个人记账助手")
        name_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2196F3;")
        name_label.setAlignment(Qt.AlignCenter)
        app_layout.addWidget(name_label)
        
        # 版本
        version_label = QLabel("版本: 1.0.0")
        version_label.setStyleSheet("font-size: 14px; color: #666666;")
        version_label.setAlignment(Qt.AlignCenter)
        app_layout.addWidget(version_label)
        
        # 发布日期
        date_label = QLabel("发布日期: 2026-04-28")
        date_label.setStyleSheet("font-size: 14px; color: #666666;")
        date_label.setAlignment(Qt.AlignCenter)
        app_layout.addWidget(date_label)
        
        layout.addWidget(app_group)
        
        # 功能特性
        features_group = QGroupBox("功能特性")
        features_layout = QVBoxLayout(features_group)
        
        features_text = QLabel(
            "✓ 多账户/多币种管理\n"
            "✓ 智能语音/图像识别记账\n"
            "✓ 动态预算控制与超支预警\n"
            "✓ 消费分析与异常检测\n"
            "✓ 家庭协作记账与审批流\n"
            "✓ 本地加密及云同步保障\n"
            "✓ 个性化主题及离线使用\n"
            "✓ 智能提醒与理财目标"
        )
        features_text.setStyleSheet("font-size: 13px; line-height: 1.5;")
        features_layout.addWidget(features_text)
        
        layout.addWidget(features_group)
        
        # 技术支持
        support_group = QGroupBox("技术支持")
        support_layout = QVBoxLayout(support_group)
        
        support_text = QLabel(
            "如果您在使用过程中遇到任何问题，\n"
            "请联系技术支持获取帮助。"
        )
        support_text.setStyleSheet("color: #666666;")
        support_layout.addWidget(support_text)
        
        layout.addWidget(support_group)
        
        # 许可证
        license_group = QGroupBox("许可证")
        license_layout = QVBoxLayout(license_group)
        
        license_text = QLabel(
            "本软件采用MIT许可证发布。\n"
            "您可以自由使用、修改和分发本软件。"
        )
        license_text.setStyleSheet("color: #666666;")
        license_layout.addWidget(license_text)
        
        layout.addWidget(license_group)
        layout.addStretch()
        
        return widget
    
    def _update_theme_preview(self):
        """更新主题预览"""
        theme_name = self.theme_combo.currentData()
        theme_info = ThemeManager.get_theme_info(theme_name)
        
        # 更新预览框架背景
        self.preview_frame.setStyleSheet("background-color: {};".format(theme_info['background']))
        
        # 更新颜色块
        for color_key, frame in self.preview_colors.items():
            color = theme_info.get(color_key, '#757575')
            frame.setStyleSheet("""
                QFrame {
                    background-color: %s;
                    border: 1px solid #999999;
                    border-radius: 4px;
                }
                QLabel {
                    color: white;
                    font-weight: bold;
                }
            """ % color)
    
    def _apply_theme(self):
        """应用主题"""
        theme_name = self.theme_combo.currentData()
        self.config.set_current_theme(theme_name)
        
        # 发送主题变化信号
        self.theme_changed.emit(theme_name)
        
        QMessageBox.information(self, "成功", "主题已应用")
    
    def update_theme_display(self, theme_name):
        """更新主题显示"""
        index = self.theme_combo.findData(theme_name)
        if index >= 0:
            self.theme_combo.setCurrentIndex(index)
        self._update_theme_preview()
    
    def _save_appearance_settings(self):
        """保存外观设置"""
        # 保存语言
        language = self.language_combo.currentData()
        self.config.set('language', language)
        
        # 保存货币
        currency = self.currency_combo.currentData()
        self.config.set_currency(currency)
        
        QMessageBox.information(self, "成功", "外观设置已保存")
    
    def _save_privacy_settings(self):
        """保存隐私设置"""
        # 保存加密设置
        encryption_enabled = self.encryption_check.isChecked()
        self.config.set_encryption_enabled(encryption_enabled)
        
        # 检查密码
        if encryption_enabled:
            password = self.password_edit.text()
            confirm_password = self.confirm_password_edit.text()
            
            if password and password != confirm_password:
                QMessageBox.warning(self, "警告", "两次输入的密码不一致")
                return
            
            if password:
                # 保存密码相关设置（实际项目中应该安全存储）
                pass
        
        # 保存云同步设置
        cloud_sync_enabled = self.cloud_sync_check.isChecked()
        self.config.set('cloud_sync_enabled', cloud_sync_enabled)
        
        cloud_service = self.service_combo.currentData()
        self.config.set('cloud_service', cloud_service)
        
        # 保存离线模式
        offline_mode = self.offline_check.isChecked()
        self.config.set_offline_mode(offline_mode)
        
        QMessageBox.information(self, "成功", "隐私设置已保存")
    
    def _save_reminder_settings(self):
        """保存提醒设置"""
        # 保存记账提醒
        reminder_enabled = self.reminder_check.isChecked()
        self.config.set_reminder_enabled(reminder_enabled)
        
        if reminder_enabled:
            reminder_time = self.reminder_time_edit.time()
            self.config.set_reminder_time(reminder_time)
        
        QMessageBox.information(self, "成功", "提醒设置已保存")
    
    def _export_data(self):
        """导出数据"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出数据",
            "",
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            # 模拟导出
            QMessageBox.information(self, "成功", "数据已导出到: {}".format(file_path))
    
    def _import_data(self):
        """导入数据"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "导入数据",
            "",
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            reply = QMessageBox.question(
                self,
                "确认导入",
                "导入数据将覆盖现有数据，确定继续吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                # 模拟导入
                QMessageBox.information(self, "成功", "数据已导入")
    
    def _backup_now(self):
        """立即备份"""
        # 模拟备份
        QMessageBox.information(self, "成功", "数据备份完成")
    
    def _cleanup_data(self):
        """清理旧数据"""
        retention_months = self.retention_spin.value()
        
        reply = QMessageBox.question(
            self,
            "确认清理",
            "确定要删除{}个月之前的所有数据吗？\n此操作不可撤销！".format(retention_months),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 模拟清理
            QMessageBox.information(self, "成功", "旧数据已清理")
    
    def _clear_all_data(self):
        """清空所有数据"""
        reply = QMessageBox.question(
            self,
            "危险操作",
            "确定要清空所有数据吗？\n此操作将删除所有账户、交易和预算数据！\n此操作不可撤销！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 再次确认
            reply2 = QMessageBox.question(
                self,
                "最终确认",
                "真的要删除所有数据吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply2 == QMessageBox.Yes:
                # 模拟清空
                QMessageBox.information(self, "完成", "所有数据已清空")
    
    def _sync_now(self):
        """立即同步"""
        # 模拟同步
        QMessageBox.information(self, "同步完成", "数据同步完成")
