#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
家庭协作模块
实现家庭协作记账与审批流功能
"""

from datetime import datetime
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, 
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit, QMessageBox,
    QGroupBox, QHeaderView, QScrollArea, QSplitter, QFrame,
    QGridLayout, QCheckBox, QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QBrush

from models import UserRole, ApprovalStatus


class FamilyCollaborationWidget(QWidget):
    """家庭协作部件"""
    
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self._init_ui()
        self._load_data()
    
    def _init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("家庭协作")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(title_label)
        
        # 说明文字
        desc_label = QLabel("管理家庭成员、权限分配和交易审批流程")
        desc_label.setStyleSheet("color: #666666;")
        layout.addWidget(desc_label)
        
        # 主要内容区域 - 分左右两部分
        main_splitter = QSplitter(Qt.Horizontal)
        
        # 左侧：家庭成员管理
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)
        
        # 家庭成员组
        members_group = QGroupBox("家庭成员")
        members_layout = QVBoxLayout(members_group)
        
        # 成员操作按钮
        member_btn_layout = QHBoxLayout()
        
        self.add_member_btn = QPushButton("添加成员")
        self.add_member_btn.setMinimumWidth(100)
        self.add_member_btn.clicked.connect(self._add_member)
        
        self.edit_member_btn = QPushButton("编辑权限")
        self.edit_member_btn.setMinimumWidth(100)
        self.edit_member_btn.clicked.connect(self._edit_member_permissions)
        
        self.remove_member_btn = QPushButton("移除成员")
        self.remove_member_btn.setMinimumWidth(100)
        self.remove_member_btn.clicked.connect(self._remove_member)
        
        member_btn_layout.addWidget(self.add_member_btn)
        member_btn_layout.addWidget(self.edit_member_btn)
        member_btn_layout.addWidget(self.remove_member_btn)
        member_btn_layout.addStretch()
        
        members_layout.addLayout(member_btn_layout)
        
        # 成员列表
        self.members_table = QTableWidget()
        self.members_table.setColumnCount(6)
        self.members_table.setHorizontalHeaderLabels([
            "ID", "用户名", "显示名称", "角色", "权限", "状态"
        ])
        self.members_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.members_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.members_table.setSelectionMode(QTableWidget.SingleSelection)
        self.members_table.setAlternatingRowColors(True)
        self.members_table.verticalHeader().setVisible(False)
        
        members_layout.addWidget(self.members_table)
        
        left_layout.addWidget(members_group)
        
        # 家庭组信息
        group_info_group = QGroupBox("家庭组信息")
        group_info_layout = QFormLayout(group_info_group)
        
        self.group_name_label = QLabel("默认家庭组")
        self.group_name_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        group_info_layout.addRow("家庭组名称:", self.group_name_label)
        
        self.member_count_label = QLabel("0 人")
        group_info_layout.addRow("成员数量:", self.member_count_label)
        
        self.create_date_label = QLabel("2026-01-01")
        group_info_layout.addRow("创建日期:", self.create_date_label)
        
        left_layout.addWidget(group_info_group)
        
        main_splitter.addWidget(left_widget)
        
        # 右侧：交易审批
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)
        
        # 待审批交易
        pending_group = QGroupBox("待审批交易")
        pending_layout = QVBoxLayout(pending_group)
        
        # 审批操作按钮
        approve_btn_layout = QHBoxLayout()
        
        self.approve_btn = QPushButton("批准")
        self.approve_btn.setMinimumWidth(80)
        self.approve_btn.setStyleSheet("background-color: #4CAF50;")
        self.approve_btn.clicked.connect(self._approve_transaction)
        
        self.reject_btn = QPushButton("拒绝")
        self.reject_btn.setMinimumWidth(80)
        self.reject_btn.setStyleSheet("background-color: #F44336;")
        self.reject_btn.clicked.connect(self._reject_transaction)
        
        self.view_detail_btn = QPushButton("查看详情")
        self.view_detail_btn.setMinimumWidth(80)
        self.view_detail_btn.clicked.connect(self._view_transaction_detail)
        
        approve_btn_layout.addWidget(self.approve_btn)
        approve_btn_layout.addWidget(self.reject_btn)
        approve_btn_layout.addWidget(self.view_detail_btn)
        approve_btn_layout.addStretch()
        
        pending_layout.addLayout(approve_btn_layout)
        
        # 待审批列表
        self.pending_table = QTableWidget()
        self.pending_table.setColumnCount(7)
        self.pending_table.setHorizontalHeaderLabels([
            "ID", "交易日期", "申请人", "类型", "金额", "描述", "状态"
        ])
        self.pending_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.pending_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.pending_table.setSelectionMode(QTableWidget.SingleSelection)
        self.pending_table.setAlternatingRowColors(True)
        self.pending_table.verticalHeader().setVisible(False)
        
        pending_layout.addWidget(self.pending_table)
        
        right_layout.addWidget(pending_group)
        
        # 审批历史
        history_group = QGroupBox("审批历史")
        history_layout = QVBoxLayout(history_group)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "ID", "交易日期", "申请人", "审批人", "金额", "状态", "审批时间"
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.history_table.setAlternatingRowColors(True)
        self.history_table.verticalHeader().setVisible(False)
        
        history_layout.addWidget(self.history_table)
        
        right_layout.addWidget(history_group)
        
        main_splitter.addWidget(right_widget)
        
        # 设置分割器比例
        main_splitter.setSizes([500, 700])
        
        layout.addWidget(main_splitter)
    
    def _load_data(self):
        """加载数据"""
        self._load_members()
        self._load_pending_approvals()
        self._load_approval_history()
    
    def _load_members(self):
        """加载家庭成员"""
        # 模拟家庭成员数据
        # 实际项目中从数据库加载
        members = [
            {
                'id': 1,
                'username': 'admin',
                'display_name': '管理员',
                'role': 'owner',
                'permissions': '全部权限',
                'status': '活跃'
            },
            {
                'id': 2,
                'username': 'wife',
                'display_name': '配偶',
                'role': 'admin',
                'permissions': '添加交易、查看预算',
                'status': '活跃'
            },
            {
                'id': 3,
                'username': 'child1',
                'display_name': '孩子A',
                'role': 'member',
                'permissions': '仅添加交易（需审批）',
                'status': '活跃'
            },
            {
                'id': 4,
                'username': 'child2',
                'display_name': '孩子B',
                'role': 'member',
                'permissions': '仅添加交易（需审批）',
                'status': '非活跃'
            }
        ]
        
        self.members_table.setRowCount(len(members))
        
        role_colors = {
            'owner': '#9C27B0',
            'admin': '#2196F3',
            'member': '#607D8B'
        }
        
        role_names = {
            'owner': '所有者',
            'admin': '管理员',
            'member': '普通成员'
        }
        
        for row, member in enumerate(members):
            # ID
            id_item = QTableWidgetItem(str(member['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.members_table.setItem(row, 0, id_item)
            
            # 用户名
            username_item = QTableWidgetItem(member['username'])
            self.members_table.setItem(row, 1, username_item)
            
            # 显示名称
            display_item = QTableWidgetItem(member['display_name'])
            self.members_table.setItem(row, 2, display_item)
            
            # 角色
            role_text = role_names.get(member['role'], member['role'])
            role_item = QTableWidgetItem(role_text)
            role_item.setTextAlignment(Qt.AlignCenter)
            role_item.setForeground(QBrush(QColor(role_colors.get(member['role'], '#607D8B'))))
            self.members_table.setItem(row, 3, role_item)
            
            # 权限
            permissions_item = QTableWidgetItem(member['permissions'])
            self.members_table.setItem(row, 4, permissions_item)
            
            # 状态
            status_item = QTableWidgetItem(member['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if member['status'] == '活跃':
                status_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                status_item.setForeground(QBrush(QColor('#9E9E9E')))
            
            self.members_table.setItem(row, 5, status_item)
        
        # 更新统计
        self.member_count_label.setText("{} 人".format(len(members)))
        self.create_date_label.setText(datetime.now().strftime("%Y-%m-%d"))
    
    def _load_pending_approvals(self):
        """加载待审批交易"""
        # 模拟待审批数据
        pending_approvals = [
            {
                'id': 101,
                'transaction_date': '2026-04-28 14:30:00',
                'requester': '孩子A',
                'type': '支出',
                'amount': 500.0,
                'description': '购买学习用品',
                'status': '待审批'
            },
            {
                'id': 102,
                'transaction_date': '2026-04-28 10:15:00',
                'requester': '孩子B',
                'type': '支出',
                'amount': 200.0,
                'description': '课外活动费用',
                'status': '待审批'
            },
            {
                'id': 103,
                'transaction_date': '2026-04-27 19:45:00',
                'requester': '孩子A',
                'type': '支出',
                'amount': 150.0,
                'description': '朋友生日礼物',
                'status': '待审批'
            }
        ]
        
        self.pending_table.setRowCount(len(pending_approvals))
        
        for row, approval in enumerate(pending_approvals):
            # ID
            id_item = QTableWidgetItem(str(approval['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.pending_table.setItem(row, 0, id_item)
            
            # 交易日期
            date_item = QTableWidgetItem(approval['transaction_date'])
            self.pending_table.setItem(row, 1, date_item)
            
            # 申请人
            requester_item = QTableWidgetItem(approval['requester'])
            self.pending_table.setItem(row, 2, requester_item)
            
            # 类型
            type_item = QTableWidgetItem(approval['type'])
            type_item.setTextAlignment(Qt.AlignCenter)
            
            if approval['type'] == '收入':
                type_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                type_item.setForeground(QBrush(QColor('#F44336')))
            
            self.pending_table.setItem(row, 3, type_item)
            
            # 金额
            amount = approval['amount']
            if approval['type'] == '收入':
                amount_text = "+¥{:,.2f}".format(amount)
            else:
                amount_text = "-¥{:,.2f}".format(amount)
            
            amount_item = QTableWidgetItem(amount_text)
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            
            if approval['type'] == '收入':
                amount_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                amount_item.setForeground(QBrush(QColor('#F44336')))
            
            self.pending_table.setItem(row, 4, amount_item)
            
            # 描述
            desc_item = QTableWidgetItem(approval['description'])
            self.pending_table.setItem(row, 5, desc_item)
            
            # 状态
            status_item = QTableWidgetItem(approval['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(QBrush(QColor('#FF9800')))
            self.pending_table.setItem(row, 6, status_item)
    
    def _load_approval_history(self):
        """加载审批历史"""
        # 模拟审批历史数据
        approval_history = [
            {
                'id': 201,
                'transaction_date': '2026-04-27 15:00:00',
                'requester': '孩子A',
                'approver': '管理员',
                'amount': 300.0,
                'status': '已批准',
                'approval_time': '2026-04-27 16:30:00'
            },
            {
                'id': 202,
                'transaction_date': '2026-04-26 11:20:00',
                'requester': '孩子B',
                'approver': '配偶',
                'amount': 800.0,
                'status': '已拒绝',
                'approval_time': '2026-04-26 14:00:00'
            },
            {
                'id': 203,
                'transaction_date': '2026-04-25 09:15:00',
                'requester': '孩子A',
                'approver': '管理员',
                'amount': 200.0,
                'status': '已批准',
                'approval_time': '2026-04-25 10:00:00'
            },
            {
                'id': 204,
                'transaction_date': '2026-04-24 20:30:00',
                'requester': '配偶',
                'approver': '管理员',
                'amount': 1500.0,
                'status': '已批准',
                'approval_time': '2026-04-24 21:00:00'
            }
        ]
        
        self.history_table.setRowCount(len(approval_history))
        
        for row, record in enumerate(approval_history):
            # ID
            id_item = QTableWidgetItem(str(record['id']))
            id_item.setTextAlignment(Qt.AlignCenter)
            self.history_table.setItem(row, 0, id_item)
            
            # 交易日期
            date_item = QTableWidgetItem(record['transaction_date'])
            self.history_table.setItem(row, 1, date_item)
            
            # 申请人
            requester_item = QTableWidgetItem(record['requester'])
            self.history_table.setItem(row, 2, requester_item)
            
            # 审批人
            approver_item = QTableWidgetItem(record['approver'])
            self.history_table.setItem(row, 3, approver_item)
            
            # 金额
            amount_item = QTableWidgetItem("¥{:,.2f}".format(record['amount']))
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.history_table.setItem(row, 4, amount_item)
            
            # 状态
            status_item = QTableWidgetItem(record['status'])
            status_item.setTextAlignment(Qt.AlignCenter)
            
            if record['status'] == '已批准':
                status_item.setForeground(QBrush(QColor('#4CAF50')))
            else:
                status_item.setForeground(QBrush(QColor('#F44336')))
            
            self.history_table.setItem(row, 5, status_item)
            
            # 审批时间
            approval_time_item = QTableWidgetItem(record['approval_time'])
            self.history_table.setItem(row, 6, approval_time_item)
    
    def _get_selected_member_id(self):
        """获取选中的成员ID"""
        selected_rows = self.members_table.selectedItems()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        id_item = self.members_table.item(row, 0)
        if id_item:
            return int(id_item.text())
        
        return None
    
    def _get_selected_approval_id(self):
        """获取选中的审批ID"""
        selected_rows = self.pending_table.selectedItems()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        id_item = self.pending_table.item(row, 0)
        if id_item:
            return int(id_item.text())
        
        return None
    
    def _add_member(self):
        """添加成员"""
        dialog = MemberDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_members()
            QMessageBox.information(self, "成功", "成员添加成功")
    
    def _edit_member_permissions(self):
        """编辑成员权限"""
        member_id = self._get_selected_member_id()
        if not member_id:
            QMessageBox.warning(self, "提示", "请先选择一个成员")
            return
        
        dialog = PermissionDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_members()
            QMessageBox.information(self, "成功", "权限更新成功")
    
    def _remove_member(self):
        """移除成员"""
        member_id = self._get_selected_member_id()
        if not member_id:
            QMessageBox.warning(self, "提示", "请先选择一个成员")
            return
        
        # 不能移除自己（ID为1）
        if member_id == 1:
            QMessageBox.warning(self, "提示", "不能移除家庭组所有者")
            return
        
        reply = QMessageBox.question(
            self,
            "确认移除",
            "确定要移除该成员吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self._load_members()
            QMessageBox.information(self, "成功", "成员已移除")
    
    def _approve_transaction(self):
        """批准交易"""
        approval_id = self._get_selected_approval_id()
        if not approval_id:
            QMessageBox.warning(self, "提示", "请先选择一个待审批交易")
            return
        
        reply = QMessageBox.question(
            self,
            "确认批准",
            "确定要批准这笔交易吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 模拟批准
            self._load_data()
            QMessageBox.information(self, "成功", "交易已批准")
    
    def _reject_transaction(self):
        """拒绝交易"""
        approval_id = self._get_selected_approval_id()
        if not approval_id:
            QMessageBox.warning(self, "提示", "请先选择一个待审批交易")
            return
        
        dialog = RejectDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self._load_data()
            QMessageBox.information(self, "成功", "交易已拒绝")
    
    def _view_transaction_detail(self):
        """查看交易详情"""
        approval_id = self._get_selected_approval_id()
        if not approval_id:
            QMessageBox.warning(self, "提示", "请先选择一个待审批交易")
            return
        
        # 模拟显示详情
        detail_dialog = TransactionDetailDialog(self)
        detail_dialog.exec_()


class MemberDialog(QDialog):
    """添加成员对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("添加家庭成员")
        self.setMinimumSize(400, 300)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # 用户名
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入用户名")
        form_layout.addRow("用户名:", self.username_edit)
        
        # 显示名称
        self.display_name_edit = QLineEdit()
        self.display_name_edit.setPlaceholderText("请输入显示名称")
        form_layout.addRow("显示名称:", self.display_name_edit)
        
        # 角色
        self.role_combo = QComboBox()
        roles = [
            ('member', '普通成员'),
            ('admin', '管理员'),
        ]
        
        for value, label in roles:
            self.role_combo.addItem(label, value)
        
        form_layout.addRow("角色:", self.role_combo)
        
        # 权限说明
        perm_label = QLabel("权限说明：")
        perm_label.setStyleSheet("font-weight: bold;")
        form_layout.addRow(perm_label)
        
        perm_desc = QLabel(
            "• 普通成员：仅能添加交易（需审批）\n"
            "• 管理员：可添加交易、查看预算、审批交易"
        )
        perm_desc.setStyleSheet("color: #666666;")
        form_layout.addRow(perm_desc)
        
        layout.addLayout(form_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self._on_ok)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
    
    def _on_ok(self):
        """确定按钮点击"""
        username = self.username_edit.text().strip()
        if not username:
            QMessageBox.warning(self, "提示", "请输入用户名")
            self.username_edit.setFocus()
            return
        
        self.accept()


class PermissionDialog(QDialog):
    """编辑权限对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("编辑成员权限")
        self.setMinimumSize(400, 350)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 成员信息
        info_label = QLabel("成员: 孩子A (普通成员)")
        info_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(info_label)
        
        # 权限选项
        perm_group = QGroupBox("权限设置")
        perm_layout = QVBoxLayout(perm_group)
        
        self.add_transaction_check = QCheckBox("允许添加交易")
        self.add_transaction_check.setChecked(True)
        perm_layout.addWidget(self.add_transaction_check)
        
        self.need_approval_check = QCheckBox("添加交易需审批")
        self.need_approval_check.setChecked(True)
        perm_layout.addWidget(self.need_approval_check)
        
        self.view_budget_check = QCheckBox("允许查看预算")
        self.view_budget_check.setChecked(False)
        perm_layout.addWidget(self.view_budget_check)
        
        self.manage_budget_check = QCheckBox("允许管理预算")
        self.manage_budget_check.setChecked(False)
        perm_layout.addWidget(self.manage_budget_check)
        
        self.approve_check = QCheckBox("允许审批交易")
        self.approve_check.setChecked(False)
        perm_layout.addWidget(self.approve_check)
        
        self.view_analytics_check = QCheckBox("允许查看数据分析")
        self.view_analytics_check.setChecked(False)
        perm_layout.addWidget(self.view_analytics_check)
        
        layout.addWidget(perm_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.setMinimumWidth(80)
        self.ok_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)


class RejectDialog(QDialog):
    """拒绝原因对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("拒绝交易")
        self.setMinimumSize(400, 200)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 原因标签
        reason_label = QLabel("请输入拒绝原因：")
        reason_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(reason_label)
        
        # 原因输入
        self.reason_edit = QTextEdit()
        self.reason_edit.setMaximumHeight(80)
        self.reason_edit.setPlaceholderText("请输入拒绝原因（可选）")
        layout.addWidget(self.reason_edit)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.ok_btn = QPushButton("确定拒绝")
        self.ok_btn.setMinimumWidth(100)
        self.ok_btn.setStyleSheet("background-color: #F44336;")
        self.ok_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.ok_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)


class TransactionDetailDialog(QDialog):
    """交易详情对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("交易详情")
        self.setMinimumSize(450, 400)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 交易信息
        info_group = QGroupBox("交易信息")
        info_layout = QFormLayout(info_group)
        
        # 模拟数据
        info_layout.addRow("交易ID:", QLabel("101"))
        info_layout.addRow("交易日期:", QLabel("2026-04-28 14:30:00"))
        info_layout.addRow("申请人:", QLabel("孩子A"))
        info_layout.addRow("交易类型:", QLabel("支出"))
        info_layout.addRow("金额:", QLabel("¥500.00"))
        info_layout.addRow("分类:", QLabel("教育"))
        info_layout.addRow("描述:", QLabel("购买学习用品"))
        info_layout.addRow("申请时间:", QLabel("2026-04-28 14:30:00"))
        
        layout.addWidget(info_group)
        
        # 审批选项
        approve_group = QGroupBox("审批操作")
        approve_layout = QVBoxLayout(approve_group)
        
        # 备注
        notes_label = QLabel("审批备注（可选）：")
        approve_layout.addWidget(notes_label)
        
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        self.notes_edit.setPlaceholderText("请输入审批备注")
        approve_layout.addWidget(self.notes_edit)
        
        layout.addWidget(approve_group)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.approve_btn = QPushButton("批准")
        self.approve_btn.setMinimumWidth(100)
        self.approve_btn.setStyleSheet("background-color: #4CAF50;")
        self.approve_btn.clicked.connect(self._on_approve)
        
        self.reject_btn = QPushButton("拒绝")
        self.reject_btn.setMinimumWidth(100)
        self.reject_btn.setStyleSheet("background-color: #F44336;")
        self.reject_btn.clicked.connect(self._on_reject)
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.setMinimumWidth(80)
        self.close_btn.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.approve_btn)
        button_layout.addWidget(self.reject_btn)
        button_layout.addWidget(self.close_btn)
        
        layout.addLayout(button_layout)
    
    def _on_approve(self):
        """批准"""
        reply = QMessageBox.question(
            self,
            "确认批准",
            "确定要批准这笔交易吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
    
    def _on_reject(self):
        """拒绝"""
        reply = QMessageBox.question(
            self,
            "确认拒绝",
            "确定要拒绝这笔交易吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.accept()
