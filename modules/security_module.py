#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全模块
实现AES密钥恢复方案、云同步冲突解决逻辑
"""

import os
import json
import base64
import hashlib
import secrets
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional, List, Dict
from enum import Enum
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QMessageBox, QGroupBox, QHeaderView,
    QTextEdit, QSpinBox, QCheckBox, QProgressBar, QTabWidget
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QBrush

from models import KeyRecoveryQuestion, RecoveryCode, KeyRecoveryLog, SyncConflict, SyncLog


class SecurityModuleWidget(QWidget):
    """安全模块部件"""
    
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
        title_label = QLabel("安全管理")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 说明
        desc_label = QLabel("管理密钥恢复方案、云同步冲突解决等安全功能")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 标签页
        tabs = QTabWidget()
        
        # 1. 密钥恢复
        key_recovery_widget = self._create_key_recovery_tab()
        tabs.addTab(key_recovery_widget, "密钥恢复")
        
        # 2. 云同步冲突
        sync_conflict_widget = self._create_sync_conflict_tab()
        tabs.addTab(sync_conflict_widget, "同步冲突")
        
        # 3. 安全日志
        log_widget = self._create_security_log_tab()
        tabs.addTab(log_widget, "安全日志")
        
        layout.addWidget(tabs)
    
    def _create_key_recovery_tab(self):
        """创建密钥恢复标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 安全提示
        security_group = QGroupBox("安全提示")
        security_layout = QVBoxLayout(security_group)
        
        security_label = QLabel(
            "⚠️ 重要提示：\n"
            "• 请妥善保管您的加密密码和恢复信息\n"
            "• 一旦丢失加密密码且无法恢复，所有加密数据将无法解密\n"
            "• 建议设置多种恢复方式（安全问题 + 恢复码）"
        )
        security_label.setStyleSheet("""
            color: #D32F2F;
            background-color: #FFEBEE;
            padding: 10px;
            border-radius: 5px;
            border: 1px solid #FFCDD2;
        """)
        security_layout.addWidget(security_label)
        
        layout.addWidget(security_group)
        
        # 恢复方式配置
        config_group = QGroupBox("恢复方式配置")
        config_layout = QVBoxLayout(config_group)
        
        # 安全问题
        question_group = QGroupBox("安全问题")
        question_layout = QVBoxLayout(question_group)
        
        # 设置按钮
        question_btn_layout = QHBoxLayout()
        
        self.setup_question_btn = QPushButton("设置安全问题")
        self.setup_question_btn.setMinimumWidth(120)
        self.setup_question_btn.clicked.connect(self._setup_security_questions)
        
        self.test_question_btn = QPushButton("测试恢复")
        self.test_question_btn.setMinimumWidth(120)
        self.test_question_btn.clicked.connect(self._test_question_recovery)
        
        question_btn_layout.addWidget(self.setup_question_btn)
        question_btn_layout.addWidget(self.test_question_btn)
        question_btn_layout.addStretch()
        
        question_layout.addLayout(question_btn_layout)
        
        # 状态显示
        self.question_status_label = QLabel("状态: 未设置")
        self.question_status_label.setStyleSheet("color: #F44336; font-weight: bold;")
        question_layout.addWidget(self.question_status_label)
        
        config_layout.addWidget(question_group)
        
        # 恢复码
        code_group = QGroupBox("恢复码")
        code_layout = QVBoxLayout(code_group)
        
        code_btn_layout = QHBoxLayout()
        
        self.generate_code_btn = QPushButton("生成恢复码")
        self.generate_code_btn.setMinimumWidth(120)
        self.generate_code_btn.clicked.connect(self._generate_recovery_codes)
        
        self.view_code_btn = QPushButton("查看恢复码")
        self.view_code_btn.setMinimumWidth(120)
        self.view_code_btn.clicked.connect(self._view_recovery_codes)
        
        code_btn_layout.addWidget(self.generate_code_btn)
        code_btn_layout.addWidget(self.view_code_btn)
        code_btn_layout.addStretch()
        
        code_layout.addLayout(code_btn_layout)
        
        # 状态显示
        self.code_status_label = QLabel("状态: 未生成")
        self.code_status_label.setStyleSheet("color: #F44336; font-weight: bold;")
        code_layout.addWidget(self.code_status_label)
        
        # 说明
        code_desc = QLabel("恢复码是一组一次性密码，可用于恢复密钥。每个恢复码只能使用一次。")
        code_desc.setStyleSheet("color: #666666; font-size: 12px;")
        code_layout.addWidget(code_desc)
        
        config_layout.addWidget(code_group)
        
        layout.addWidget(config_group)
        
        # 恢复方法状态
        status_group = QGroupBox("恢复方法状态")
        status_layout = QGridLayout(status_group)
        
        # 安全问题
        q_status_label = QLabel("安全问题:")
        q_status_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(q_status_label, 0, 0)
        
        self.q_status_value = QLabel("未设置")
        self.q_status_value.setStyleSheet("color: #F44336;")
        status_layout.addWidget(self.q_status_value, 0, 1)
        
        # 恢复码
        c_status_label = QLabel("恢复码:")
        c_status_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(c_status_label, 1, 0)
        
        self.c_status_value = QLabel("未生成")
        self.c_status_value.setStyleSheet("color: #F44336;")
        status_layout.addWidget(self.c_status_value, 1, 1)
        
        # 整体状态
        overall_label = QLabel("整体安全性:")
        overall_label.setStyleSheet("font-weight: bold;")
        status_layout.addWidget(overall_label, 2, 0)
        
        self.overall_value = QLabel("弱 - 建议设置至少两种恢复方式")
        self.overall_value.setStyleSheet("color: #FF9800;")
        status_layout.addWidget(self.overall_value, 2, 1)
        
        layout.addWidget(status_group)
        layout.addStretch()
        
        # 模拟设置状态
        self._update_recovery_status()
        
        return widget
    
    def _create_sync_conflict_tab(self):
        """创建同步冲突标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("查看和解决云同步冲突。当本地和云端数据修改发生冲突时，需要手动或自动解决。")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 冲突解决策略
        strategy_group = QGroupBox("冲突解决策略")
        strategy_layout = QFormLayout(strategy_group)
        
        # 默认策略
        default_label = QLabel("默认解决策略:")
        default_label.setStyleSheet("font-weight: bold;")
        
        self.default_strategy_combo = QComboBox()
        strategies = [
            ('manual', '手动解决（推荐）'),
            ('keep_local', '优先保留本地'),
            ('keep_cloud', '优先保留云端'),
            ('keep_both', '保留两者')
        ]
        
        for value, label in strategies:
            self.default_strategy_combo.addItem(label, value)
        
        strategy_layout.addRow(default_label, self.default_strategy_combo)
        
        # 自动解决阈值
        auto_label = QLabel("自动解决条件:")
        auto_label.setStyleSheet("font-weight: bold;")
        
        auto_layout = QHBoxLayout()
        
        self.auto_check = QCheckBox("当冲突双方修改时间差超过")
        self.auto_check.setChecked(True)
        
        self.auto_minutes_spin = QSpinBox()
        self.auto_minutes_spin.setRange(1, 10080)  # 7天
        self.auto_minutes_spin.setValue(1440)  # 24小时
        self.auto_minutes_spin.setSuffix(" 分钟")
        
        auto_then_label = QLabel("时，使用默认策略自动解决")
        
        auto_layout.addWidget(self.auto_check)
        auto_layout.addWidget(self.auto_minutes_spin)
        auto_layout.addWidget(auto_then_label)
        auto_layout.addStretch()
        
        strategy_layout.addRow(auto_label, auto_layout)
        
        # 保存按钮
        save_strategy_btn = QPushButton("保存策略设置")
        save_strategy_btn.setMaximumWidth(150)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(save_strategy_btn)
        
        strategy_layout.addRow(btn_layout)
        
        layout.addWidget(strategy_group)
        
        # 待解决冲突
        pending_group = QGroupBox("待解决冲突")
        pending_layout = QVBoxLayout(pending_group)
        
        # 操作按钮
        pending_btn_layout = QHBoxLayout()
        
        self.resolve_all_btn = QPushButton("批量解决")
        self.resolve_all_btn.setMinimumWidth(100)
        self.resolve_all_btn.clicked.connect(self._resolve_all_conflicts)
        
        self.refresh_conflict_btn = QPushButton("刷新")
        self.refresh_conflict_btn.setMinimumWidth(80)
        self.refresh_conflict_btn.clicked.connect(self._load_conflicts)
        
        pending_btn_layout.addWidget(self.resolve_all_btn)
        pending_btn_layout.addWidget(self.refresh_conflict_btn)
        pending_btn_layout.addStretch()
        
        pending_layout.addLayout(pending_btn_layout)
        
        # 冲突列表
        self.conflict_table = QTableWidget()
        self.conflict_table.setColumnCount(8)
        self.conflict_table.setHorizontalHeaderLabels([
            "ID", "冲突类型", "数据类型", "本地修改", "云端修改", "检测时间", "状态", "操作"
        ])
        self.conflict_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.conflict_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.conflict_table.setAlternatingRowColors(True)
        self.conflict_table.verticalHeader().setVisible(False)
        self.conflict_table.doubleClicked.connect(self._resolve_conflict)
        
        pending_layout.addWidget(self.conflict_table)
        
        layout.addWidget(pending_group)
        
        # 已解决冲突
        resolved_group = QGroupBox("已解决冲突历史")
        resolved_layout = QVBoxLayout(resolved_group)
        
        self.resolved_table = QTableWidget()
        self.resolved_table.setColumnCount(7)
        self.resolved_table.setHorizontalHeaderLabels([
            "ID", "冲突类型", "数据类型", "解决方式", "解决时间", "解决人", "备注"
        ])
        self.resolved_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.resolved_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.resolved_table.setAlternatingRowColors(True)
        self.resolved_table.verticalHeader().setVisible(False)
        
        resolved_layout.addWidget(self.resolved_table)
        
        layout.addWidget(resolved_group)
        
        # 加载数据
        self._load_conflicts()
        
        return widget
    
    def _create_security_log_tab(self):
        """创建安全日志标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel("安全操作日志，记录密钥恢复尝试、同步操作等安全相关事件")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 筛选
        filter_layout = QHBoxLayout()
        
        type_label = QLabel("事件类型:")
        filter_layout.addWidget(type_label)
        
        self.log_type_filter = QComboBox()
        self.log_type_filter.addItem("全部", None)
        self.log_type_filter.addItem("密钥恢复", "key_recovery")
        self.log_type_filter.addItem("同步操作", "sync")
        self.log_type_filter.addItem("登录", "login")
        self.log_type_filter.addItem("配置变更", "config_change")
        filter_layout.addWidget(self.log_type_filter)
        
        result_label = QLabel("结果:")
        filter_layout.addWidget(result_label)
        
        self.log_result_filter = QComboBox()
        self.log_result_filter.addItem("全部", None)
        self.log_result_filter.addItem("成功", "success")
        self.log_result_filter.addItem("失败", "failed")
        filter_layout.addWidget(self.log_result_filter)
        
        refresh_log_btn = QPushButton("刷新")
        refresh_log_btn.setMaximumWidth(80)
        refresh_log_btn.clicked.connect(self._load_security_logs)
        filter_layout.addWidget(refresh_log_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # 日志列表
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(7)
        self.log_table.setHorizontalHeaderLabels([
            "ID", "事件类型", "操作", "结果", "时间", "IP地址", "设备信息"
        ])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.log_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.log_table.setAlternatingRowColors(True)
        self.log_table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.log_table)
        
        # 加载数据
        self._load_security_logs()
        
        return widget
    
    def _update_recovery_status(self):
        """更新恢复状态"""
        # 模拟状态
        question_set = False
        code_generated = False
        
        if question_set:
            self.question_status_label.setText("状态: 已设置 (3个问题)")
            self.question_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.q_status_value.setText("已设置 (3个问题)")
            self.q_status_value.setStyleSheet("color: #4CAF50;")
        else:
            self.question_status_label.setText("状态: 未设置")
            self.question_status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.q_status_value.setText("未设置")
            self.q_status_value.setStyleSheet("color: #F44336;")
        
        if code_generated:
            self.code_status_label.setText("状态: 已生成 (10个恢复码)")
            self.code_status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.c_status_value.setText("已生成 (10个)")
            self.c_status_value.setStyleSheet("color: #4CAF50;")
        else:
            self.code_status_label.setText("状态: 未生成")
            self.code_status_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.c_status_value.setText("未生成")
            self.c_status_value.setStyleSheet("color: #F44336;")
        
        # 整体状态
        if question_set and code_generated:
            self.overall_value.setText("强 - 两种恢复方式已设置")
            self.overall_value.setStyleSheet("color: #4CAF50; font-weight: bold;")
        elif question_set or code_generated:
            self.overall_value.setText("中 - 建议设置第二种恢复方式")
            self.overall_value.setStyleSheet("color: #FF9800; font-weight: bold;")
        else:
            self.overall_value.setText("弱 - 建议设置至少两种恢复方式")
            self.overall_value.setStyleSheet("color: #F44336; font-weight: bold;")
    
    def _load_conflicts(self):
        """加载冲突数据"""
        # 模拟冲突数据
        conflicts = [
            {
                'id': 1,
                'type': '更新-更新冲突',
                'data_type': '交易记录',
                'local_modified': '2026-04-28 14:30:00',
                'cloud_modified': '2026-04-28 15:00:00',
                'detected': '2026-04-28 15:05:00',
                'status': '待解决',
                'resolution': None
            },
            {
                'id': 2,
                'type': '更新-删除冲突',
                'data_type': '预算',
                'local_modified': '2026-04-28 10:00:00',
                'cloud_modified': '2026-04-27 16:00:00',
                'detected': '2026-04-28 15:05:00',
                'status': '待解决',
                'resolution': None
            }
        ]
        
        self.conflict_table.setRowCount(len(conflicts))
        
        for row, conflict in enumerate(conflicts):
            # ID
            id_item = QTableWidgetItem(str(conflict['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.conflict_table.setItem(row, 0, id_item)
            
            # 冲突类型
            type_item = QTableWidgetItem(conflict['type'])
            type_item.setForeground(QBrush(QColor('#F44336')))
            self.conflict_table.setItem(row, 1, type_item)
            
            # 数据类型
            data_type_item = QTableWidgetItem(conflict['data_type'])
            self.conflict_table.setItem(row, 2, data_type_item)
            
            # 本地修改
            local_item = QTableWidgetItem(conflict['local_modified'])
            self.conflict_table.setItem(row, 3, local_item)
            
            # 云端修改
            cloud_item = QTableWidgetItem(conflict['cloud_modified'])
            self.conflict_table.setItem(row, 4, cloud_item)
            
            # 检测时间
            detected_item = QTableWidgetItem(conflict['detected'])
            self.conflict_table.setItem(row, 5, detected_item)
            
            # 状态
            status_item = QTableWidgetItem(conflict['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor('#FF9800')))
            self.conflict_table.setItem(row, 6, status_item)
            
            # 操作
            action_item = QTableWidgetItem("双击解决")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QBrush(QColor('#2196F3')))
            self.conflict_table.setItem(row, 7, action_item)
        
        # 已解决冲突
        resolved_conflicts = [
            {
                'id': 1,
                'type': '更新-更新冲突',
                'data_type': '账户',
                'resolution': '保留云端',
                'resolved_time': '2026-04-27 10:30:00',
                'resolved_by': '自动 (时间差阈值)',
                'notes': '本地修改时间比云端早25小时'
            }
        ]
        
        self.resolved_table.setRowCount(len(resolved_conflicts))
        
        for row, conflict in enumerate(resolved_conflicts):
            # ID
            id_item = QTableWidgetItem(str(conflict['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.resolved_table.setItem(row, 0, id_item)
            
            # 冲突类型
            type_item = QTableWidgetItem(conflict['type'])
            self.resolved_table.setItem(row, 1, type_item)
            
            # 数据类型
            data_type_item = QTableWidgetItem(conflict['data_type'])
            self.resolved_table.setItem(row, 2, data_type_item)
            
            # 解决方式
            resolution_item = QTableWidgetItem(conflict['resolution'])
            resolution_item.setForeground(QBrush(QColor('#4CAF50')))
            self.resolved_table.setItem(row, 3, resolution_item)
            
            # 解决时间
            time_item = QTableWidgetItem(conflict['resolved_time'])
            self.resolved_table.setItem(row, 4, time_item)
            
            # 解决人
            by_item = QTableWidgetItem(conflict['resolved_by'])
            self.resolved_table.setItem(row, 5, by_item)
            
            # 备注
            notes_item = QTableWidgetItem(conflict['notes'])
            self.resolved_table.setItem(row, 6, notes_item)
    
    def _load_security_logs(self):
        """加载安全日志"""
        # 模拟日志数据
        logs = [
            {
                'id': 1,
                'type': '密钥恢复',
                'action': '安全问题验证尝试',
                'result': '失败',
                'time': '2026-04-28 14:30:00',
                'ip': '192.168.1.100',
                'device': 'Windows 10 - Chrome'
            },
            {
                'id': 2,
                'type': '同步操作',
                'action': '本地→云端同步',
                'result': '成功',
                'time': '2026-04-28 10:15:00',
                'ip': '192.168.1.100',
                'device': 'Windows 10 - Chrome'
            },
            {
                'id': 3,
                'type': '登录',
                'action': '用户登录',
                'result': '成功',
                'time': '2026-04-28 09:00:00',
                'ip': '192.168.1.100',
                'device': 'Windows 10 - Chrome'
            },
            {
                'id': 4,
                'type': '配置变更',
                'action': '修改加密密码',
                'result': '成功',
                'time': '2026-04-27 16:30:00',
                'ip': '192.168.1.100',
                'device': 'Windows 10 - Chrome'
            }
        ]
        
        self.log_table.setRowCount(len(logs))
        
        for row, log in enumerate(logs):
            # ID
            id_item = QTableWidgetItem(str(log['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.log_table.setItem(row, 0, id_item)
            
            # 事件类型
            type_item = QTableWidgetItem(log['type'])
            self.log_table.setItem(row, 1, type_item)
            
            # 操作
            action_item = QTableWidgetItem(log['action'])
            self.log_table.setItem(row, 2, action_item)
            
            # 结果
            result_item = QTableWidgetItem(log['result'])
            result_item.setTextAlignment(Qt.AlignCenter)
            
            if log['result'] == '成功':
                result_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                result_item.setForeground(QBrush(QColor('#F44336')))
            
            self.log_table.setItem(row, 3, result_item)
            
            # 时间
            time_item = QTableWidgetItem(log['time'])
            self.log_table.setItem(row, 4, time_item)
            
            # IP地址
            ip_item = QTableWidgetItem(log['ip'])
            self.log_table.setItem(row, 5, ip_item)
            
            # 设备信息
            device_item = QTableWidgetItem(log['device'])
            self.log_table.setItem(row, 6, device_item)
    
    def _setup_security_questions(self):
        """设置安全问题"""
        dialog = SecurityQuestionDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            QMessageBox.information(self, "成功", "安全问题已设置")
            self._update_recovery_status()
    
    def _test_question_recovery(self):
        """测试安全问题恢复"""
        dialog = QuestionRecoveryDialog(self)
        dialog.exec_()
    
    def _generate_recovery_codes(self):
        """生成恢复码"""
        reply = QMessageBox.question(
            self,
            "确认生成",
            "确定要生成恢复码吗？\n\n"
            "• 将生成10个一次性恢复码\n"
            "• 每个恢复码只能使用一次\n"
            "• 请立即保存这些恢复码到安全的地方\n"
            "• 之前生成的恢复码将失效",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 生成恢复码
            codes = []
            for i in range(10):
                # 生成格式为 XXXX-XXXX-XXXX 的恢复码
                code = '-'.join([
                    ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(4))
                    for _ in range(3)
                ])
                codes.append(code)
            
            # 显示恢复码
            dialog = RecoveryCodeDisplayDialog(codes, self)
            dialog.exec_()
            
            QMessageBox.information(self, "成功", "恢复码已生成，请立即保存！")
            self._update_recovery_status()
    
    def _view_recovery_codes(self):
        """查看恢复码"""
        QMessageBox.information(
            self,
            "查看恢复码",
            "为了安全起见，恢复码只在生成时显示一次。\n"
            "如果您丢失了恢复码，请重新生成新的恢复码。\n\n"
            "注意：重新生成将使之前的恢复码失效。"
        )
    
    def _resolve_conflict(self):
        """解决单个冲突"""
        selected_rows = self.conflict_table.selectedItems()
        if not selected_rows:
            return
        
        dialog = ConflictResolutionDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_conflicts()
            QMessageBox.information(self, "成功", "冲突已解决")
    
    def _resolve_all_conflicts(self):
        """批量解决所有冲突"""
        reply = QMessageBox.question(
            self,
            "确认批量解决",
            "确定要使用默认策略批量解决所有冲突吗？\n\n"
            f"当前默认策略: {self.default_strategy_combo.currentText()}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_conflicts()
            QMessageBox.information(self, "成功", "所有冲突已解决")


class SecurityQuestionDialog(QDialog):
    """安全问题设置对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("设置安全问题")
        self.setMinimumSize(500, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel(
            "请设置3个安全问题及答案。这些问题将用于恢复您的加密密码。\n"
            "请选择您确定记得答案的问题。"
        )
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 预定义问题
        predefined_questions = [
            "您的第一只宠物叫什么名字？",
            "您出生的城市是哪里？",
            "您母亲的娘家姓是什么？",
            "您高中的名字是什么？",
            "您最喜欢的电影是什么？",
            "您第一份工作的公司名称是什么？",
            "您的幸运数字是什么？",
            "您最喜欢的颜色是什么？"
        ]
        
        # 问题列表
        self.questions = []
        
        for i in range(3):
            group = QGroupBox(f"问题 {i+1}")
            form_layout = QFormLayout(group)
            
            # 问题选择
            question_combo = QComboBox()
            question_combo.setEditable(True)
            question_combo.addItems(predefined_questions)
            question_combo.setMinimumWidth(300)
            
            form_layout.addRow("问题:", question_combo)
            
            # 答案
            answer_edit = QLineEdit()
            answer_edit.setPlaceholderText("请输入答案")
            answer_edit.setMinimumWidth(300)
            
            form_layout.addRow("答案:", answer_edit)
            
            # 确认答案
            confirm_edit = QLineEdit()
            confirm_edit.setPlaceholderText("请再次输入答案确认")
            confirm_edit.setMinimumWidth(300)
            
            form_layout.addRow("确认答案:", confirm_edit)
            
            layout.addWidget(group)
            
            self.questions.append({
                'question_combo': question_combo,
                'answer_edit': answer_edit,
                'confirm_edit': confirm_edit
            })
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("保存")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self._save_questions)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _save_questions(self):
        """保存问题"""
        # 验证
        for i, q in enumerate(self.questions):
            question = q['question_combo'].currentText().strip()
            answer = q['answer_edit'].text().strip()
            confirm = q['confirm_edit'].text().strip()
            
            if not question:
                QMessageBox.warning(self, "提示", f"问题 {i+1}: 请输入或选择一个问题")
                return
            
            if not answer:
                QMessageBox.warning(self, "提示", f"问题 {i+1}: 请输入答案")
                return
            
            if answer != confirm:
                QMessageBox.warning(self, "提示", f"问题 {i+1}: 两次输入的答案不一致")
                return
        
        self.accept()


class QuestionRecoveryDialog(QDialog):
    """安全问题恢复对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("通过安全问题恢复")
        self.setMinimumSize(450, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 说明
        desc_label = QLabel(
            "请回答以下安全问题以验证您的身份。\n"
            "您需要回答所有问题才能继续。"
        )
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 模拟问题
        questions = [
            "您的第一只宠物叫什么名字？",
            "您出生的城市是哪里？",
            "您母亲的娘家姓是什么？"
        ]
        
        self.answers = []
        
        for i, question in enumerate(questions):
            group = QGroupBox(f"问题 {i+1}")
            form_layout = QFormLayout(group)
            
            question_label = QLabel(question)
            question_label.setStyleSheet("font-weight: bold;")
            form_layout.addRow(question_label)
            
            answer_edit = QLineEdit()
            answer_edit.setPlaceholderText("请输入答案")
            answer_edit.setMinimumWidth(300)
            
            form_layout.addRow("答案:", answer_edit)
            
            layout.addWidget(group)
            
            self.answers.append(answer_edit)
        
        # 剩余尝试次数
        self.attempts_label = QLabel("剩余尝试次数: 3")
        self.attempts_label.setStyleSheet("color: #FF9800; font-weight: bold;")
        layout.addWidget(self.attempts_label)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.verify_btn = QPushButton("验证")
        self.verify_btn.setMinimumWidth(80)
        self.verify_btn.clicked.connect(self._verify_answers)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.verify_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.attempts = 3
    
    def _verify_answers(self):
        """验证答案"""
        # 模拟验证
        # 实际项目中应该验证答案的哈希值
        
        all_filled = True
        for answer_edit in self.answers:
            if not answer_edit.text().strip():
                all_filled = False
                break
        
        if not all_filled:
            QMessageBox.warning(self, "提示", "请回答所有问题")
            return
        
        # 模拟验证失败
        self.attempts -= 1
        
        if self.attempts > 0:
            self.attempts_label.setText(f"剩余尝试次数: {self.attempts}")
            QMessageBox.warning(self, "验证失败", f"答案不正确。\n剩余尝试次数: {self.attempts}")
        else:
            self.attempts_label.setText("剩余尝试次数: 0 (已锁定)")
            self.attempts_label.setStyleSheet("color: #F44336; font-weight: bold;")
            self.verify_btn.setEnabled(False)
            QMessageBox.critical(
                self,
                "验证失败",
                "安全问题验证已失败3次。\n"
                "为了安全起见，此恢复方式已暂时锁定。\n"
                "请尝试其他恢复方式或稍后再试。"
            )


class RecoveryCodeDisplayDialog(QDialog):
    """恢复码显示对话框"""
    
    def __init__(self, codes, parent=None):
        super().__init__(parent)
        self.codes = codes
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("恢复码")
        self.setMinimumSize(500, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 警告
        warning_label = QLabel(
            "⚠️ 重要提示：请立即保存这些恢复码！\n"
            "• 每个恢复码只能使用一次\n"
            "• 关闭此窗口后将无法再次查看这些恢复码\n"
            "• 请将恢复码保存到安全的地方（如密码管理器）"
        )
        warning_label.setStyleSheet("""
            color: #D32F2F;
            background-color: #FFEBEE;
            padding: 10px;
            border-radius: 5px;
            border: 1px solid #FFCDD2;
        """)
        layout.addWidget(warning_label)
        
        # 恢复码显示
        codes_group = QGroupBox("您的恢复码")
        codes_layout = QGridLayout(codes_group)
        
        for i, code in enumerate(self.codes):
            row = i // 2
            col = i % 2
            
            code_frame = QFrame()
            code_frame.setFrameStyle(QFrame.StyledPanel)
            code_frame.setStyleSheet("""
                QFrame {
                    background-color: #F5F5F5;
                    border: 1px solid #E0E0E0;
                    border-radius: 4px;
                    padding: 5px;
                }
            """)
            
            code_layout = QVBoxLayout(code_frame)
            
            index_label = QLabel(f"恢复码 {i+1}")
            index_label.setStyleSheet("font-weight: bold; color: #666666;")
            code_layout.addWidget(index_label)
            
            code_label = QLabel(code)
            code_label.setStyleSheet("font-family: monospace; font-size: 14px; font-weight: bold; color: #2196F3;")
            code_label.setAlignment(Qt.AlignCenter)
            code_layout.addWidget(code_label)
            
            codes_layout.addWidget(code_frame, row, col)
        
        layout.addWidget(codes_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.copy_btn = QPushButton("复制所有恢复码")
        self.copy_btn.setMinimumWidth(120)
        self.copy_btn.clicked.connect(self._copy_codes)
        
        self.close_btn = QPushButton("我已保存")
        self.close_btn.setMinimumWidth(100)
        self.close_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold;")
        self.close_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(self.copy_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
    
    def _copy_codes(self):
        """复制恢复码到剪贴板"""
        # 实际项目中应该复制到剪贴板
        QMessageBox.information(self, "提示", "恢复码已复制到剪贴板")


class ConflictResolutionDialog(QDialog):
    """冲突解决对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("解决同步冲突")
        self.setMinimumSize(550, 500)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 冲突信息
        info_group = QGroupBox("冲突信息")
        info_layout = QFormLayout(info_group)
        
        # 模拟冲突数据
        info_layout.addRow("冲突类型:", QLabel("更新-更新冲突"))
        info_layout.addRow("数据类型:", QLabel("交易记录"))
        info_layout.addRow("本地修改时间:", QLabel("2026-04-28 14:30:00"))
        info_layout.addRow("云端修改时间:", QLabel("2026-04-28 15:00:00"))
        
        layout.addWidget(info_group)
        
        # 数据对比
        compare_group = QGroupBox("数据对比")
        compare_layout = QHBoxLayout(compare_group)
        
        # 本地数据
        local_frame = QGroupBox("本地数据")
        local_layout = QVBoxLayout(local_frame)
        
        local_text = QTextEdit()
        local_text.setReadOnly(True)
        local_text.setPlainText(
            "交易ID: 123\n"
            "金额: ¥500.00\n"
            "分类: 餐饮\n"
            "描述: 午餐\n"
            "修改时间: 2026-04-28 14:30:00"
        )
        local_text.setMinimumHeight(120)
        
        local_layout.addWidget(local_text)
        compare_layout.addWidget(local_frame)
        
        # 云端数据
        cloud_frame = QGroupBox("云端数据")
        cloud_layout = QVBoxLayout(cloud_frame)
        
        cloud_text = QTextEdit()
        cloud_text.setReadOnly(True)
        cloud_text.setPlainText(
            "交易ID: 123\n"
            "金额: ¥550.00\n"
            "分类: 餐饮\n"
            "描述: 午餐 (含服务费)\n"
            "修改时间: 2026-04-28 15:00:00"
        )
        cloud_text.setMinimumHeight(120)
        
        cloud_layout.addWidget(cloud_text)
        compare_layout.addWidget(cloud_frame)
        
        layout.addWidget(compare_group)
        
        # 解决方式
        resolution_group = QGroupBox("选择解决方式")
        resolution_layout = QVBoxLayout(resolution_group)
        
        self.resolution_group = QButtonGroup(self)
        
        self.keep_local_radio = QRadioButton("保留本地版本")
        self.keep_local_radio.setToolTip("使用本地数据覆盖云端数据")
        self.resolution_group.addButton(self.keep_local_radio)
        
        self.keep_cloud_radio = QRadioButton("保留云端版本")
        self.keep_cloud_radio.setToolTip("使用云端数据覆盖本地数据")
        self.keep_cloud_radio.setChecked(True)
        self.resolution_group.addButton(self.keep_cloud_radio)
        
        self.keep_both_radio = QRadioButton("保留两者（创建重复记录）")
        self.keep_both_radio.setToolTip("保留两个版本，标记为冲突记录")
        self.resolution_group.addButton(self.keep_both_radio)
        
        resolution_layout.addWidget(self.keep_local_radio)
        resolution_layout.addWidget(self.keep_cloud_radio)
        resolution_layout.addWidget(self.keep_both_radio)
        
        layout.addWidget(resolution_group)
        
        # 备注
        note_label = QLabel("备注（可选）:")
        layout.addWidget(note_label)
        
        self.note_edit = QTextEdit()
        self.note_edit.setMaximumHeight(60)
        self.note_edit.setPlaceholderText("输入解决此冲突的原因...")
        layout.addWidget(self.note_edit)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.confirm_btn = QPushButton("确认解决")
        self.confirm_btn.setMinimumWidth(100)
        self.confirm_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        self.confirm_btn.clicked.connect(self._confirm_resolution)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _confirm_resolution(self):
        """确认解决"""
        # 获取选择的解决方式
        if self.keep_local_radio.isChecked():
            resolution = "保留本地"
        elif self.keep_cloud_radio.isChecked():
            resolution = "保留云端"
        else:
            resolution = "保留两者"
        
        reply = QMessageBox.question(
            self,
            "确认",
            f"确定要使用以下方式解决冲突吗？\n\n"
            f"解决方式: {resolution}\n"
            f"备注: {self.note_edit.toPlainText() or '无'}",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()


class KeyRecoveryManager:
    """密钥恢复管理器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self._salt = None
        self._attempts = 0
        self._lock_until = None
    
    def _derive_key_from_password(self, password: str, salt: bytes = None) -> bytes:
        """从密码派生密钥"""
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt
    
    def _hash_answer(self, answer: str, salt: bytes = None) -> tuple:
        """哈希处理答案"""
        if salt is None:
            salt = os.urandom(16)
        
        # 标准化答案（小写、去除空格）
        normalized_answer = answer.strip().lower().replace(' ', '')
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        hash_value = base64.urlsafe_b64encode(kdf.derive(normalized_answer.encode()))
        return hash_value, salt
    
    def generate_recovery_codes(self, count: int = 10) -> list:
        """生成恢复码"""
        codes = []
        for i in range(count):
            code = '-'.join([
                ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(4))
                for _ in range(3)
            ])
            codes.append(code)
        
        return codes
    
    def verify_security_questions(self, answers: list) -> bool:
        """验证安全问题答案"""
        # 检查是否被锁定
        if self._lock_until and datetime.now() < self._lock_until:
            remaining = (self._lock_until - datetime.now()).total_seconds() / 60
            raise Exception(f"账户已被临时锁定，请在 {int(remaining)} 分钟后再试")
        
        # 实际项目中应该从数据库获取保存的答案哈希进行验证
        # 这里仅作为示例
        self._attempts += 1
        
        if self._attempts >= 3:
            # 锁定15分钟
            self._lock_until = datetime.now() + timedelta(minutes=15)
            raise Exception("验证失败次数过多，账户已被临时锁定15分钟")
        
        return False  # 模拟失败，实际应该验证答案
    
    def verify_recovery_code(self, code: str) -> bool:
        """验证恢复码"""
        # 实际项目中应该从数据库验证恢复码
        # 这里仅作为示例
        return False
    
    def reset_encryption_key(self, new_password: str):
        """重置加密密钥"""
        # 派生新密钥
        new_key, salt = self._derive_key_from_password(new_password)
        
        # 实际项目中应该：
        # 1. 使用旧密钥解密所有数据
        # 2. 使用新密钥重新加密所有数据
        # 3. 更新数据库中的密钥信息
        
        # 重置尝试次数
        self._attempts = 0
        self._lock_until = None


class SyncConflictResolver:
    """同步冲突解决器"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.default_strategy = 'manual'
        self.auto_resolve_threshold_minutes = 1440  # 24小时
    
    def detect_conflict(self, local_data, cloud_data) -> dict:
        """检测冲突类型"""
        if local_data is None and cloud_data is None:
            return None
        
        if local_data is None:
            return {'type': 'local_deleted', 'data': cloud_data}
        
        if cloud_data is None:
            return {'type': 'cloud_deleted', 'data': local_data}
        
        local_modified = local_data.get('updated_at', datetime.min)
        cloud_modified = cloud_data.get('updated_at', datetime.min)
        
        # 比较修改时间
        if local_modified == cloud_modified:
            # 时间相同但内容可能不同
            return {'type': 'update_update', 'local': local_data, 'cloud': cloud_data}
        
        if local_modified > cloud_modified:
            return {'type': 'local_newer', 'local': local_data, 'cloud': cloud_data}
        else:
            return {'type': 'cloud_newer', 'local': local_data, 'cloud': cloud_data}
    
    def resolve_conflict(self, conflict: dict, strategy: str = None) -> dict:
        """解决冲突"""
        if strategy is None:
            strategy = self.default_strategy
        
        conflict_type = conflict.get('type')
        local_data = conflict.get('local')
        cloud_data = conflict.get('cloud')
        
        if strategy == 'keep_local':
            # 保留本地
            return {
                'resolution': 'keep_local',
                'result': local_data,
                'discarded': cloud_data
            }
        
        elif strategy == 'keep_cloud':
            # 保留云端
            return {
                'resolution': 'keep_cloud',
                'result': cloud_data,
                'discarded': local_data
            }
        
        elif strategy == 'keep_both':
            # 保留两者
            return {
                'resolution': 'keep_both',
                'local': local_data,
                'cloud': cloud_data
            }
        
        else:  # manual
            # 需要手动解决
            return {
                'resolution': 'manual',
                'conflict': conflict
            }
    
    def should_auto_resolve(self, local_modified, cloud_modified) -> bool:
        """检查是否应该自动解决"""
        if not isinstance(local_modified, datetime):
            local_modified = datetime.min
        
        if not isinstance(cloud_modified, datetime):
            cloud_modified = datetime.min
        
        time_diff = abs((local_modified - cloud_modified).total_seconds() / 60)
        
        return time_diff >= self.auto_resolve_threshold_minutes
    
    def log_resolution(self, conflict: dict, resolution: str, resolved_by: str = 'system'):
        """记录解决日志"""
        # 实际项目中应该记录到数据库
        pass
