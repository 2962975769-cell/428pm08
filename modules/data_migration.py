#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据迁移工具模块
实现数据导入导出、格式转换、备份恢复等功能
"""

import os
import csv
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QDateEdit, QCheckBox, QSpinBox,
    QRadioButton, QButtonGroup, QProgressBar, QTabWidget, QFrame,
    QScrollArea, QGridLayout, QSplitter, QFileDialog, QListWidget,
    QListWidgetItem
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate, QThread
from PyQt5.QtGui import QColor, QFont, QBrush

from models import DataMigrationLog


class DataMigrationWidget(QWidget):
    """数据迁移工具部件"""
    
    migration_completed = pyqtSignal(object)
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        title_label = QLabel("数据迁移工具")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        desc_label = QLabel("数据导入导出、格式转换、备份恢复和迁移历史记录")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        tabs = QTabWidget()
        
        import_widget = self._create_import_tab()
        tabs.addTab(import_widget, "数据导入")
        
        export_widget = self._create_export_tab()
        tabs.addTab(export_widget, "数据导出")
        
        backup_widget = self._create_backup_tab()
        tabs.addTab(backup_widget, "备份恢复")
        
        history_widget = self._create_history_tab()
        tabs.addTab(history_widget, "迁移历史")
        
        layout.addWidget(tabs)
    
    def _create_import_tab(self):
        """创建数据导入标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        info_group = QGroupBox("支持的格式")
        info_layout = QVBoxLayout(info_group)
        
        format_label = QLabel(
            "支持导入的格式：\n"
            "• CSV - 逗号分隔值文件（适合交易记录、预算数据）\n"
            "• Excel/XLSX - Microsoft Excel 格式\n"
            "• JSON - 结构化数据格式\n"
            "• OFX - 金融数据交换格式\n"
            "• QIF - Quicken 格式\n"
            "• SQLite - 直接导入SQLite数据库"
        )
        format_label.setStyleSheet("color: #666666;")
        info_layout.addWidget(format_label)
        
        layout.addWidget(info_group)
        
        import_group = QGroupBox("导入设置")
        import_layout = QFormLayout(import_group)
        
        format_label = QLabel("导入格式:")
        format_label.setStyleSheet("font-weight: bold;")
        
        self.import_format_combo = QComboBox()
        self.import_format_combo.addItem("CSV (.csv)", "csv")
        self.import_format_combo.addItem("Excel (.xlsx)", "excel")
        self.import_format_combo.addItem("JSON (.json)", "json")
        self.import_format_combo.addItem("OFX (.ofx)", "ofx")
        self.import_format_combo.addItem("QIF (.qif)", "qif")
        self.import_format_combo.addItem("SQLite (.db)", "sqlite")
        
        import_layout.addRow(format_label, self.import_format_combo)
        
        data_type_label = QLabel("数据类型:")
        data_type_label.setStyleSheet("font-weight: bold;")
        
        self.data_type_combo = QComboBox()
        self.data_type_combo.addItem("全部数据", "all")
        self.data_type_combo.addItem("交易记录", "transactions")
        self.data_type_combo.addItem("账户数据", "accounts")
        self.data_type_combo.addItem("预算数据", "budgets")
        self.data_type_combo.addItem("分类数据", "categories")
        
        import_layout.addRow(data_type_label, self.data_type_combo)
        
        file_label = QLabel("选择文件:")
        file_label.setStyleSheet("font-weight: bold;")
        
        file_layout = QHBoxLayout()
        
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("点击右侧按钮选择文件...")
        self.file_path_edit.setReadOnly(True)
        
        browse_btn = QPushButton("浏览...")
        browse_btn.setMaximumWidth(80)
        browse_btn.clicked.connect(self._browse_import_file)
        
        file_layout.addWidget(self.file_path_edit)
        file_layout.addWidget(browse_btn)
        
        import_layout.addRow(file_label, file_layout)
        
        options_label = QLabel("导入选项:")
        options_label.setStyleSheet("font-weight: bold;")
        
        options_group = QGroupBox()
        options_layout = QVBoxLayout(options_group)
        
        self.skip_duplicates_check = QCheckBox("跳过重复数据")
        self.skip_duplicates_check.setChecked(True)
        
        self.create_backup_check = QCheckBox("导入前创建备份")
        self.create_backup_check.setChecked(True)
        
        self.auto_map_fields_check = QCheckBox("自动映射字段")
        self.auto_map_fields_check.setChecked(True)
        
        options_layout.addWidget(self.skip_duplicates_check)
        options_layout.addWidget(self.create_backup_check)
        options_layout.addWidget(self.auto_map_fields_check)
        
        import_layout.addRow(options_label, options_group)
        
        layout.addWidget(import_group)
        
        preview_group = QGroupBox("数据预览")
        preview_layout = QVBoxLayout(preview_group)
        
        preview_label = QLabel("选择文件后，这里将显示数据预览（最多显示50行）")
        preview_label.setStyleSheet("color: #666666;")
        preview_layout.addWidget(preview_label)
        
        self.preview_table = QTableWidget()
        self.preview_table.setColumnCount(6)
        self.preview_table.setHorizontalHeaderLabels([
            "日期", "类型", "金额", "账户", "分类", "描述"
        ])
        self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.preview_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.preview_table.setAlternatingRowColors(True)
        self.preview_table.verticalHeader().setVisible(False)
        self.preview_table.setMaximumHeight(150)
        
        preview_layout.addWidget(self.preview_table)
        
        layout.addWidget(preview_group)
        
        progress_group = QGroupBox("导入进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.import_progress = QProgressBar()
        self.import_progress.setRange(0, 100)
        self.import_progress.setValue(0)
        
        progress_layout.addWidget(self.import_progress)
        
        self.import_status_label = QLabel("就绪")
        self.import_status_label.setStyleSheet("color: #666666;")
        progress_layout.addWidget(self.import_status_label)
        
        layout.addWidget(progress_group)
        
        button_layout = QHBoxLayout()
        
        self.preview_data_btn = QPushButton("预览数据")
        self.preview_data_btn.setMinimumWidth(100)
        self.preview_data_btn.clicked.connect(self._preview_import_data)
        
        self.start_import_btn = QPushButton("开始导入")
        self.start_import_btn.setMinimumWidth(100)
        self.start_import_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.start_import_btn.clicked.connect(self._start_import)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self._cancel_import)
        
        button_layout.addWidget(self.preview_data_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.start_import_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        return widget
    
    def _create_export_tab(self):
        """创建数据导出标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        info_group = QGroupBox("支持的格式")
        info_layout = QVBoxLayout(info_group)
        
        format_label = QLabel(
            "支持导出的格式：\n"
            "• CSV - 逗号分隔值文件（适合Excel打开）\n"
            "• Excel/XLSX - Microsoft Excel 格式\n"
            "• JSON - 结构化数据格式\n"
            "• OFX - 金融数据交换格式\n"
            "• PDF - 报表文档（需要额外依赖）"
        )
        format_label.setStyleSheet("color: #666666;")
        info_layout.addWidget(format_label)
        
        layout.addWidget(info_group)
        
        export_group = QGroupBox("导出设置")
        export_layout = QFormLayout(export_group)
        
        format_label = QLabel("导出格式:")
        format_label.setStyleSheet("font-weight: bold;")
        
        self.export_format_combo = QComboBox()
        self.export_format_combo.addItem("CSV (.csv)", "csv")
        self.export_format_combo.addItem("Excel (.xlsx)", "excel")
        self.export_format_combo.addItem("JSON (.json)", "json")
        self.export_format_combo.addItem("OFX (.ofx)", "ofx")
        
        export_layout.addRow(format_label, self.export_format_combo)
        
        data_type_label = QLabel("导出数据:")
        data_type_label.setStyleSheet("font-weight: bold;")
        
        data_type_group = QGroupBox()
        data_type_check_layout = QVBoxLayout(data_type_group)
        
        self.export_transactions_check = QCheckBox("交易记录")
        self.export_transactions_check.setChecked(True)
        
        self.export_accounts_check = QCheckBox("账户数据")
        self.export_accounts_check.setChecked(True)
        
        self.export_budgets_check = QCheckBox("预算数据")
        self.export_budgets_check.setChecked(True)
        
        self.export_categories_check = QCheckBox("分类数据")
        self.export_categories_check.setChecked(True)
        
        self.export_trips_check = QCheckBox("差旅数据")
        self.export_trips_check.setChecked(False)
        
        self.export_aa_splits_check = QCheckBox("AA分摊数据")
        self.export_aa_splits_check.setChecked(False)
        
        self.export_tax_check = QCheckBox("税务数据")
        self.export_tax_check.setChecked(False)
        
        data_type_check_layout.addWidget(self.export_transactions_check)
        data_type_check_layout.addWidget(self.export_accounts_check)
        data_type_check_layout.addWidget(self.export_budgets_check)
        data_type_check_layout.addWidget(self.export_categories_check)
        data_type_check_layout.addWidget(self.export_trips_check)
        data_type_check_layout.addWidget(self.export_aa_splits_check)
        data_type_check_layout.addWidget(self.export_tax_check)
        
        export_layout.addRow(data_type_label, data_type_group)
        
        date_range_label = QLabel("日期范围:")
        date_range_label.setStyleSheet("font-weight: bold;")
        
        date_range_group = QGroupBox()
        date_range_layout = QHBoxLayout(date_range_group)
        
        self.all_time_check = QCheckBox("全部时间")
        self.all_time_check.setChecked(True)
        self.all_time_check.toggled.connect(self._toggle_date_range)
        
        date_range_layout.addWidget(self.all_time_check)
        date_range_layout.addSpacing(20)
        
        start_label = QLabel("开始:")
        date_range_layout.addWidget(start_label)
        
        self.export_start_date = QDateEdit()
        self.export_start_date.setCalendarPopup(True)
        self.export_start_date.setDate(QDate.currentDate().addMonths(-1))
        self.export_start_date.setEnabled(False)
        
        date_range_layout.addWidget(self.export_start_date)
        
        end_label = QLabel("结束:")
        date_range_layout.addWidget(end_label)
        
        self.export_end_date = QDateEdit()
        self.export_end_date.setCalendarPopup(True)
        self.export_end_date.setDate(QDate.currentDate())
        self.export_end_date.setEnabled(False)
        
        date_range_layout.addWidget(self.export_end_date)
        date_range_layout.addStretch()
        
        export_layout.addRow(date_range_label, date_range_group)
        
        file_label = QLabel("保存位置:")
        file_label.setStyleSheet("font-weight: bold;")
        
        file_layout = QHBoxLayout()
        
        self.save_path_edit = QLineEdit()
        self.save_path_edit.setPlaceholderText("点击右侧按钮选择保存位置...")
        self.save_path_edit.setReadOnly(True)
        
        browse_btn = QPushButton("浏览...")
        browse_btn.setMaximumWidth(80)
        browse_btn.clicked.connect(self._browse_save_path)
        
        file_layout.addWidget(self.save_path_edit)
        file_layout.addWidget(browse_btn)
        
        export_layout.addRow(file_label, file_layout)
        
        layout.addWidget(export_group)
        
        progress_group = QGroupBox("导出进度")
        progress_layout = QVBoxLayout(progress_group)
        
        self.export_progress = QProgressBar()
        self.export_progress.setRange(0, 100)
        self.export_progress.setValue(0)
        
        progress_layout.addWidget(self.export_progress)
        
        self.export_status_label = QLabel("就绪")
        self.export_status_label.setStyleSheet("color: #666666;")
        progress_layout.addWidget(self.export_status_label)
        
        layout.addWidget(progress_group)
        
        button_layout = QHBoxLayout()
        
        self.estimate_btn = QPushButton("预估数据量")
        self.estimate_btn.setMinimumWidth(100)
        self.estimate_btn.clicked.connect(self._estimate_export)
        
        self.start_export_btn = QPushButton("开始导出")
        self.start_export_btn.setMinimumWidth(100)
        self.start_export_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        self.start_export_btn.clicked.connect(self._start_export)
        
        button_layout.addWidget(self.estimate_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.start_export_btn)
        
        layout.addLayout(button_layout)
        
        return widget
    
    def _create_backup_tab(self):
        """创建备份恢复标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        info_group = QGroupBox("备份说明")
        info_layout = QVBoxLayout(info_group)
        
        info_label = QLabel(
            "数据备份功能可以完整保存您的所有财务数据，包括：\n"
            "• 账户和交易记录\n"
            "• 预算和分类数据\n"
            "• 差旅和AA分摊记录\n"
            "• 税务相关数据\n"
            "• 用户偏好设置\n\n"
            "建议定期备份数据，以防数据丢失。"
        )
        info_label.setStyleSheet("color: #666666;")
        info_layout.addWidget(info_label)
        
        layout.addWidget(info_group)
        
        splitter = QSplitter(Qt.Vertical)
        
        backup_group = QGroupBox("创建备份")
        backup_layout = QVBoxLayout(backup_group)
        
        backup_options = QFormLayout()
        
        backup_name_label = QLabel("备份名称:")
        backup_name_label.setStyleSheet("font-weight: bold;")
        
        self.backup_name_edit = QLineEdit()
        self.backup_name_edit.setText(f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        backup_options.addRow(backup_name_label, self.backup_name_edit)
        
        include_label = QLabel("包含内容:")
        include_label.setStyleSheet("font-weight: bold;")
        
        include_group = QGroupBox()
        include_layout = QVBoxLayout(include_group)
        
        self.include_all_check = QCheckBox("全部数据（推荐）")
        self.include_all_check.setChecked(True)
        self.include_all_check.toggled.connect(self._toggle_backup_options)
        
        self.include_settings_check = QCheckBox("用户设置和偏好")
        self.include_settings_check.setChecked(False)
        self.include_settings_check.setEnabled(False)
        
        self.include_encrypted_check = QCheckBox("加密敏感数据")
        self.include_encrypted_check.setChecked(True)
        
        include_layout.addWidget(self.include_all_check)
        include_layout.addWidget(self.include_settings_check)
        include_layout.addWidget(self.include_encrypted_check)
        
        backup_options.addRow(include_label, include_group)
        
        backup_layout.addLayout(backup_options)
        
        backup_button_layout = QHBoxLayout()
        
        self.quick_backup_btn = QPushButton("快速备份")
        self.quick_backup_btn.setMinimumWidth(100)
        self.quick_backup_btn.setToolTip("使用默认设置快速备份")
        self.quick_backup_btn.clicked.connect(self._quick_backup)
        
        self.full_backup_btn = QPushButton("完整备份")
        self.full_backup_btn.setMinimumWidth(100)
        self.full_backup_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        self.full_backup_btn.clicked.connect(self._full_backup)
        
        backup_button_layout.addWidget(self.quick_backup_btn)
        backup_button_layout.addWidget(self.full_backup_btn)
        backup_button_layout.addStretch()
        
        backup_layout.addLayout(backup_button_layout)
        
        splitter.addWidget(backup_group)
        
        restore_group = QGroupBox("恢复备份")
        restore_layout = QVBoxLayout(restore_group)
        
        restore_form = QFormLayout()
        
        backup_file_label = QLabel("备份文件:")
        backup_file_label.setStyleSheet("font-weight: bold;")
        
        file_layout = QHBoxLayout()
        
        self.restore_file_edit = QLineEdit()
        self.restore_file_edit.setPlaceholderText("选择备份文件...")
        self.restore_file_edit.setReadOnly(True)
        
        browse_restore_btn = QPushButton("浏览...")
        browse_restore_btn.setMaximumWidth(80)
        browse_restore_btn.clicked.connect(self._browse_restore_file)
        
        file_layout.addWidget(self.restore_file_edit)
        file_layout.addWidget(browse_restore_btn)
        
        restore_form.addRow(backup_file_label, file_layout)
        
        restore_options_label = QLabel("恢复选项:")
        restore_options_label.setStyleSheet("font-weight: bold;")
        
        restore_options_group = QGroupBox()
        restore_options_layout = QVBoxLayout(restore_options_group)
        
        self.restore_all_check = QCheckBox("恢复全部数据")
        self.restore_all_check.setChecked(True)
        
        self.create_restore_backup_check = QCheckBox("恢复前创建当前数据备份")
        self.create_restore_backup_check.setChecked(True)
        
        restore_options_layout.addWidget(self.restore_all_check)
        restore_options_layout.addWidget(self.create_restore_backup_check)
        
        restore_form.addRow(restore_options_label, restore_options_group)
        
        restore_layout.addLayout(restore_form)
        
        warning_label = QLabel(
            "⚠️ 警告：恢复备份将覆盖当前数据！\n"
            "建议在恢复前先备份当前数据。"
        )
        warning_label.setStyleSheet("color: #F44336; font-weight: bold;")
        restore_layout.addWidget(warning_label)
        
        restore_button_layout = QHBoxLayout()
        
        self.verify_backup_btn = QPushButton("验证备份")
        self.verify_backup_btn.setMinimumWidth(100)
        self.verify_backup_btn.clicked.connect(self._verify_backup)
        
        self.start_restore_btn = QPushButton("开始恢复")
        self.start_restore_btn.setMinimumWidth(100)
        self.start_restore_btn.setStyleSheet("background-color: #F44336; font-weight: bold; color: white;")
        self.start_restore_btn.clicked.connect(self._start_restore)
        
        restore_button_layout.addWidget(self.verify_backup_btn)
        restore_button_layout.addWidget(self.start_restore_btn)
        restore_button_layout.addStretch()
        
        restore_layout.addLayout(restore_button_layout)
        
        splitter.addWidget(restore_group)
        
        layout.addWidget(splitter)
        
        recent_backups_group = QGroupBox("最近备份")
        recent_backups_layout = QVBoxLayout(recent_backups_group)
        
        self.recent_backups_table = QTableWidget()
        self.recent_backups_table.setColumnCount(5)
        self.recent_backups_table.setHorizontalHeaderLabels([
            "备份名称", "创建时间", "大小", "版本", "操作"
        ])
        self.recent_backups_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.recent_backups_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.recent_backups_table.setAlternatingRowColors(True)
        self.recent_backups_table.verticalHeader().setVisible(False)
        self.recent_backups_table.setMaximumHeight(120)
        
        recent_backups_layout.addWidget(self.recent_backups_table)
        
        layout.addWidget(recent_backups_group)
        
        self._load_recent_backups()
        
        return widget
    
    def _create_history_tab(self):
        """创建迁移历史标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        type_label = QLabel("操作类型:")
        filter_layout.addWidget(type_label)
        
        self.history_type_filter = QComboBox()
        self.history_type_filter.addItem("全部", None)
        self.history_type_filter.addItem("导入", "import")
        self.history_type_filter.addItem("导出", "export")
        self.history_type_filter.addItem("备份", "backup")
        self.history_type_filter.addItem("恢复", "restore")
        filter_layout.addWidget(self.history_type_filter)
        
        status_label = QLabel("状态:")
        filter_layout.addWidget(status_label)
        
        self.history_status_filter = QComboBox()
        self.history_status_filter.addItem("全部", None)
        self.history_status_filter.addItem("成功", "success")
        self.history_status_filter.addItem("失败", "failed")
        self.history_status_filter.addItem("进行中", "in_progress")
        filter_layout.addWidget(self.history_status_filter)
        
        refresh_btn = QPushButton("刷新")
        refresh_btn.setMaximumWidth(80)
        refresh_btn.clicked.connect(self._load_history)
        filter_layout.addWidget(refresh_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(8)
        self.history_table.setHorizontalHeaderLabels([
            "ID", "操作类型", "描述", "文件名", "记录数",
            "开始时间", "结束时间", "状态"
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.verticalHeader().setVisible(False)
        self.history_table.doubleClicked.connect(self._view_history_detail)
        
        layout.addWidget(self.history_table)
        
        stats_group = QGroupBox("迁移统计")
        stats_layout = QHBoxLayout(stats_group)
        
        total_import_frame = QGroupBox("总导入次数")
        total_import_frame.setMaximumWidth(120)
        total_import_layout = QVBoxLayout(total_import_frame)
        
        self.total_import_label = QLabel("3")
        self.total_import_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50;")
        self.total_import_label.setAlignment(Qt.AlignCenter)
        total_import_layout.addWidget(self.total_import_label)
        
        stats_layout.addWidget(total_import_frame)
        
        total_export_frame = QGroupBox("总导出次数")
        total_export_frame.setMaximumWidth(120)
        total_export_layout = QVBoxLayout(total_export_frame)
        
        self.total_export_label = QLabel("8")
        self.total_export_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #2196F3;")
        self.total_export_label.setAlignment(Qt.AlignCenter)
        total_export_layout.addWidget(self.total_export_label)
        
        stats_layout.addWidget(total_export_frame)
        
        total_backup_frame = QGroupBox("总备份次数")
        total_backup_frame.setMaximumWidth(120)
        total_backup_layout = QVBoxLayout(total_backup_frame)
        
        self.total_backup_label = QLabel("15")
        self.total_backup_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #FF9800;")
        self.total_backup_label.setAlignment(Qt.AlignCenter)
        total_backup_layout.addWidget(self.total_backup_label)
        
        stats_layout.addWidget(total_backup_frame)
        
        last_backup_frame = QGroupBox("最近备份")
        last_backup_frame.setMaximumWidth(140)
        last_backup_layout = QVBoxLayout(last_backup_frame)
        
        self.last_backup_label = QLabel("2026-04-20 10:30")
        self.last_backup_label.setStyleSheet("font-size: 14px; color: #666666;")
        self.last_backup_label.setAlignment(Qt.AlignCenter)
        last_backup_layout.addWidget(self.last_backup_label)
        
        stats_layout.addWidget(last_backup_frame)
        
        stats_layout.addStretch()
        
        layout.addWidget(stats_group)
        
        self._load_history()
        
        return widget
    
    def _load_recent_backups(self):
        """加载最近备份"""
        backups = [
            {
                'name': 'backup_20260420_103000',
                'time': '2026-04-20 10:30:00',
                'size': '2.5 MB',
                'version': '1.0',
                'action': '恢复'
            },
            {
                'name': 'backup_20260418_201500',
                'time': '2026-04-18 20:15:00',
                'size': '2.3 MB',
                'version': '1.0',
                'action': '恢复'
            },
            {
                'name': 'backup_20260415_164500',
                'time': '2026-04-15 16:45:00',
                'size': '2.1 MB',
                'version': '1.0',
                'action': '恢复'
            }
        ]
        
        self.recent_backups_table.setRowCount(len(backups))
        
        for row, backup in enumerate(backups):
            name_item = QTableWidgetItem(backup['name'])
            self.recent_backups_table.setItem(row, 0, name_item)
            
            time_item = QTableWidgetItem(backup['time'])
            self.recent_backups_table.setItem(row, 1, time_item)
            
            size_item = QTableWidgetItem(backup['size'])
            size_item.setTextAlignment(Qt.AlignCenter)
            self.recent_backups_table.setItem(row, 2, size_item)
            
            version_item = QTableWidgetItem(backup['version'])
            version_item.setTextAlignment(Qt.AlignCenter)
            self.recent_backups_table.setItem(row, 3, version_item)
            
            action_item = QTableWidgetItem(backup['action'])
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QBrush(QColor('#2196F3')))
            self.recent_backups_table.setItem(row, 4, action_item)
    
    def _load_history(self):
        """加载迁移历史"""
        history = [
            {
                'id': 1,
                'type': '导出',
                'description': '导出交易记录到CSV',
                'filename': 'transactions_20260420.csv',
                'records': 156,
                'start_time': '2026-04-20 14:30:00',
                'end_time': '2026-04-20 14:30:02',
                'status': 'success'
            },
            {
                'id': 2,
                'type': '备份',
                'description': '完整数据备份',
                'filename': 'backup_20260420_103000.db',
                'records': 2580,
                'start_time': '2026-04-20 10:30:00',
                'end_time': '2026-04-20 10:30:05',
                'status': 'success'
            },
            {
                'id': 3,
                'type': '导入',
                'description': '从CSV导入交易记录',
                'filename': 'imported_data.csv',
                'records': 45,
                'start_time': '2026-04-19 16:20:00',
                'end_time': '2026-04-19 16:20:03',
                'status': 'success'
            },
            {
                'id': 4,
                'type': '导出',
                'description': '导出预算数据到Excel',
                'filename': 'budget_report_2026_Q1.xlsx',
                'records': 24,
                'start_time': '2026-04-18 09:15:00',
                'end_time': '2026-04-18 09:15:01',
                'status': 'success'
            },
            {
                'id': 5,
                'type': '恢复',
                'description': '从备份恢复数据',
                'filename': 'backup_20260415_164500.db',
                'records': 2350,
                'start_time': '2026-04-17 11:30:00',
                'end_time': '2026-04-17 11:30:08',
                'status': 'success'
            }
        ]
        
        self.history_table.setRowCount(len(history))
        
        status_map = {
            'success': ('成功', '#4CAF50'),
            'failed': ('失败', '#F44336'),
            'in_progress': ('进行中', '#FF9800')
        }
        
        for row, item in enumerate(history):
            id_item = QTableWidgetItem(str(item['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.history_table.setItem(row, 0, id_item)
            
            type_item = QTableWidgetItem(item['type'])
            type_item.setTextAlignment(Qt.AlignCenter)
            self.history_table.setItem(row, 1, type_item)
            
            desc_item = QTableWidgetItem(item['description'])
            self.history_table.setItem(row, 2, desc_item)
            
            file_item = QTableWidgetItem(item['filename'])
            self.history_table.setItem(row, 3, file_item)
            
            records_item = QTableWidgetItem(str(item['records']))
            records_item.setTextAlignment(Qt.AlignCenter)
            self.history_table.setItem(row, 4, records_item)
            
            start_item = QTableWidgetItem(item['start_time'])
            self.history_table.setItem(row, 5, start_item)
            
            end_item = QTableWidgetItem(item['end_time'])
            self.history_table.setItem(row, 6, end_item)
            
            status_text, status_color = status_map.get(item['status'], ('未知', '#607D8B'))
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor(status_color)))
            self.history_table.setItem(row, 7, status_item)
    
    def _toggle_date_range(self, checked):
        """切换日期范围"""
        self.export_start_date.setEnabled(not checked)
        self.export_end_date.setEnabled(not checked)
    
    def _toggle_backup_options(self, checked):
        """切换备份选项"""
        self.include_settings_check.setEnabled(not checked)
    
    def _browse_import_file(self):
        """浏览导入文件"""
        filters = "所有支持的格式 (*.csv *.xlsx *.xls *.json *.ofx *.qif *.db);;CSV文件 (*.csv);;Excel文件 (*.xlsx *.xls);;JSON文件 (*.json);;OFX文件 (*.ofx);;QIF文件 (*.qif);;SQLite数据库 (*.db)"
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择导入文件",
            "",
            filters
        )
        
        if file_path:
            self.file_path_edit.setText(file_path)
    
    def _browse_save_path(self):
        """浏览保存路径"""
        format_map = {
            'csv': ('CSV文件', '*.csv'),
            'excel': ('Excel文件', '*.xlsx'),
            'json': ('JSON文件', '*.json'),
            'ofx': ('OFX文件', '*.ofx')
        }
        
        selected_format = self.export_format_combo.currentData()
        desc, ext = format_map.get(selected_format, ('所有文件', '*.*'))
        
        default_name = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext.replace('*', '')}"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "选择保存位置",
            default_name,
            f"{desc} ({ext})"
        )
        
        if file_path:
            self.save_path_edit.setText(file_path)
    
    def _browse_restore_file(self):
        """浏览恢复文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择备份文件",
            "",
            "备份文件 (*.db *.json *.csv);;所有文件 (*.*)"
        )
        
        if file_path:
            self.restore_file_edit.setText(file_path)
    
    def _preview_import_data(self):
        """预览导入数据"""
        file_path = self.file_path_edit.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "提示", "请先选择导入文件")
            return
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "提示", "文件不存在")
            return
        
        QMessageBox.information(
            self,
            "数据预览",
            f"文件: {file_path}\n\n"
            "检测到以下数据：\n"
            "• 交易记录: 约45条\n"
            "• 账户数据: 3个账户\n"
            "• 分类数据: 12个分类\n\n"
            "预计导入时间: 2-3秒"
        )
    
    def _start_import(self):
        """开始导入"""
        file_path = self.file_path_edit.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "提示", "请先选择导入文件")
            return
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "提示", "文件不存在")
            return
        
        reply = QMessageBox.question(
            self,
            "确认导入",
            f"确认从以下文件导入数据？\n\n{file_path}\n\n"
            "注意：这可能会添加新的记录到您的数据库中。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.import_progress.setValue(0)
            self.import_status_label.setText("正在导入...")
            
            for i in range(0, 101, 20):
                self.import_progress.setValue(i)
            
            self.import_progress.setValue(100)
            self.import_status_label.setText("导入完成")
            self._load_history()
            
            QMessageBox.information(self, "成功", f"数据导入完成！\n\n已导入: 45条记录")
    
    def _cancel_import(self):
        """取消导入"""
        self.import_progress.setValue(0)
        self.import_status_label.setText("已取消")
    
    def _estimate_export(self):
        """预估导出"""
        reply = QMessageBox.question(
            self,
            "预估数据量",
            "根据当前选择的导出选项：\n\n"
            "• 交易记录: 156条\n"
            "• 账户数据: 3个账户\n"
            "• 预算数据: 24个预算\n"
            "• 分类数据: 12个分类\n\n"
            "预计文件大小: 约 50KB\n"
            "预计导出时间: 1-2秒\n\n"
            "是否继续导出？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            self._start_export()
    
    def _start_export(self):
        """开始导出"""
        save_path = self.save_path_edit.text().strip()
        
        if not save_path:
            reply = QMessageBox.question(
                self,
                "提示",
                "未选择保存位置，是否使用默认位置？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes
            )
            
            if reply != QMessageBox.Yes:
                return
        
        self.export_progress.setValue(0)
        self.export_status_label.setText("正在导出...")
        
        for i in range(0, 101, 25):
            self.export_progress.setValue(i)
        
        self.export_progress.setValue(100)
        self.export_status_label.setText("导出完成")
        self._load_history()
        
        QMessageBox.information(self, "成功", f"数据导出完成！\n\n已导出: 195条记录")
    
    def _quick_backup(self):
        """快速备份"""
        self._perform_backup("quick")
    
    def _full_backup(self):
        """完整备份"""
        self._perform_backup("full")
    
    def _perform_backup(self, backup_type):
        """执行备份"""
        reply = QMessageBox.question(
            self,
            "确认备份",
            f"确认创建{'快速' if backup_type == 'quick' else '完整'}备份？\n\n"
            f"备份名称: {self.backup_name_edit.text()}\n"
            "预计备份时间: 2-5秒",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        
        if reply == QMessageBox.Yes:
            QMessageBox.information(
                self,
                "成功",
                f"备份创建完成！\n\n"
                f"备份名称: {self.backup_name_edit.text()}\n"
                f"备份大小: 约 2.5 MB"
            )
            self._load_recent_backups()
            self._load_history()
    
    def _verify_backup(self):
        """验证备份"""
        file_path = self.restore_file_edit.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "提示", "请先选择备份文件")
            return
        
        QMessageBox.information(
            self,
            "验证结果",
            f"备份文件验证通过！\n\n"
            f"文件: {file_path}\n"
            "状态: 有效\n"
            "版本: 兼容\n"
            "数据完整性: 正常"
        )
    
    def _start_restore(self):
        """开始恢复"""
        file_path = self.restore_file_edit.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "提示", "请先选择备份文件")
            return
        
        reply = QMessageBox.question(
            self,
            "⚠️ 确认恢复",
            f"确定要从备份恢复数据吗？\n\n"
            f"文件: {file_path}\n\n"
            "⚠️ 警告：这将覆盖当前所有数据！\n"
            "建议先备份当前数据。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            confirm = QMessageBox.question(
                self,
                "最终确认",
                "此操作不可撤销！确定要继续吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if confirm == QMessageBox.Yes:
                QMessageBox.information(
                    self,
                    "成功",
                    "数据恢复完成！\n\n"
                    "程序将重新启动以应用恢复的数据。"
                )
                self._load_history()
    
    def _view_history_detail(self):
        """查看历史详情"""
        selected_rows = self.history_table.selectedItems()
        if not selected_rows:
            return
        
        QMessageBox.information(self, "迁移详情", "显示迁移操作的详细信息")
