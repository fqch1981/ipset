#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
程序名称: ip_config
作者: 冯启昌(rnin)
电子邮箱: fqch1981@163.com
本程序使用《GNU通用公共许可证（GPL）》

GUI 窗口类 - PySide6 实现
"""

import sys
import os
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QCheckBox, QComboBox,
    QMessageBox, QFileDialog, QGroupBox
)
from PySide6.QtCore import Qt, QTimer

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from network_config import NetworkConfig, ConfigManager


class GUIWindow(QMainWindow):
    """主 GUI 窗口"""

    def __init__(self, lang_dict):
        super().__init__()
        self.T = lang_dict
        self.network = NetworkConfig()
        self.manager = ConfigManager()
        self.dns_inputs = []
        self.init_ui()

    def init_ui(self):
        """初始化 UI"""
        self.setWindowTitle(self.T["title"])
        self.resize(700, 600)

        # 主窗口和布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)

        ifaces = self.network.get_interfaces()

        # 网卡选择区域
        self.iface_group = QGroupBox(self.T["iface"])
        iface_layout = QHBoxLayout()
        self.iface_combo = QComboBox()
        self.iface_combo.addItems(ifaces if ifaces else [""])
        self.iface_combo.setMinimumWidth(300)
        self.iface_combo.currentTextChanged.connect(self.refresh_info)
        iface_layout.addWidget(QLabel(self.T["iface"] + ":"))
        iface_layout.addWidget(self.iface_combo)
        self.iface_group.setLayout(iface_layout)
        main_layout.addWidget(self.iface_group)

        # 当前配置显示区域
        info_group = QGroupBox(self.T["current_ip"])
        info_layout = QVBoxLayout()
        self.info_label = QLabel()
        self.info_label.setStyleSheet("font-size: 14px; padding: 10px;")
        info_layout.addWidget(self.info_label)
        info_group.setLayout(info_layout)
        main_layout.addWidget(info_group)

        self.refresh_info()

        # 定时刷新
        self.timer = QTimer()
        self.timer.timeout.connect(self.refresh_info)
        self.timer.start(2000)

        # DHCP 复选框
        self.dhcp_check = QCheckBox(self.T["dhcp"])
        self.dhcp_check.setChecked(True)
        main_layout.addWidget(self.dhcp_check)

        # 静态IP配置区域
        static_group = QGroupBox("Static IP Config")
        static_layout = QVBoxLayout()

        # IP地址
        ip_layout = QHBoxLayout()
        ip_layout.addWidget(QLabel(self.T["ip_addr"] + ":"))
        self.e_ip = QLineEdit()
        self.e_ip.setMinimumWidth(400)
        ip_layout.addWidget(self.e_ip)
        static_layout.addLayout(ip_layout)

        # 子网掩码
        mask_layout = QHBoxLayout()
        mask_layout.addWidget(QLabel(self.T["netmask"] + ":"))
        self.e_mask = QLineEdit()
        self.e_mask.setMinimumWidth(400)
        self.e_mask.setText("255.255.255.0")
        mask_layout.addWidget(self.e_mask)
        static_layout.addLayout(mask_layout)

        # 网关
        gw_layout = QHBoxLayout()
        gw_layout.addWidget(QLabel(self.T["gateway"] + ":"))
        self.e_gw = QLineEdit()
        self.e_gw.setMinimumWidth(400)
        gw_layout.addWidget(self.e_gw)
        static_layout.addLayout(gw_layout)

        # DNS - 支持多个输入框
        dns_layout = QVBoxLayout()
        dns_label_layout = QHBoxLayout()
        dns_label_layout.addWidget(QLabel(self.T["dns"] + ":"))

        # 添加DNS按钮
        btn_add_dns = QPushButton("+")
        btn_add_dns.setMaximumWidth(40)
        btn_add_dns.clicked.connect(lambda: self.add_dns_field(self.dns_fields_layout))
        dns_label_layout.addWidget(btn_add_dns)

        dns_layout.addLayout(dns_label_layout)

        # DNS 输入框容器
        self.dns_fields_layout = QVBoxLayout()

        # 添加两个默认 DNS 输入框
        self.add_dns_field(self.dns_fields_layout, "114.114.114.114")
        self.add_dns_field(self.dns_fields_layout, "8.8.8.8")

        dns_layout.addLayout(self.dns_fields_layout)
        static_layout.addLayout(dns_layout)

        static_group.setLayout(static_layout)
        main_layout.addWidget(static_group)

        # 永久保存
        self.perm_check = QCheckBox(self.T["permanent"])
        self.perm_check.setChecked(True)
        main_layout.addWidget(self.perm_check)

        # DHCP 切换
        self.dhcp_check.stateChanged.connect(self.toggle_dhcp)
        self.toggle_dhcp(True)

        # 按钮区域
        btn_layout = QHBoxLayout()

        btn_apply = QPushButton(self.T["apply"])
        btn_apply.setMinimumHeight(40)
        btn_apply.clicked.connect(self.do_apply)
        btn_layout.addWidget(btn_apply)

        btn_export = QPushButton(self.T["export"])
        btn_export.setMinimumHeight(40)
        btn_export.clicked.connect(self.do_export)
        btn_layout.addWidget(btn_export)

        btn_import = QPushButton(self.T["import"])
        btn_import.setMinimumHeight(40)
        btn_import.clicked.connect(self.do_import)
        btn_layout.addWidget(btn_import)

        main_layout.addLayout(btn_layout)

        # 网络检测按钮区域
        net_layout = QHBoxLayout()

        btn_ping = QPushButton(self.T["ping"])
        btn_ping.setMinimumHeight(40)
        btn_ping.clicked.connect(self.do_ping)
        net_layout.addWidget(btn_ping)

        btn_net_check = QPushButton(self.T["net_check"])
        btn_net_check.setMinimumHeight(40)
        btn_net_check.clicked.connect(self.do_net_check)
        net_layout.addWidget(btn_net_check)

        main_layout.addLayout(net_layout)

        # 版权信息
        copyright_label = QLabel("作者：冯启昌  15006353849(微信)")
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copyright_label.setStyleSheet("font-size: 12px; color: #666; padding: 10px;")
        main_layout.addWidget(copyright_label)

    def refresh_info(self):
        """刷新网卡信息显示"""
        if self.iface_combo.currentText():
            info = self.network.get_interface_info(self.iface_combo.currentText())
            dns_text = ", ".join(info["dns"]) if info["dns"] else "–"
            text = f"{self.T['ip_addr']}: {info['ip']}\n{self.T['netmask']}: {info['netmask']}\n{self.T['gateway']}: {info['gateway']}\nDNS: {dns_text}"
            self.info_label.setText(text)
        else:
            self.info_label.setText("No interface")

    def toggle_dhcp(self, checked):
        """DHCP 切换处理"""
        enabled = not checked
        self.iface_group.setEnabled(enabled)
        self.e_ip.setEnabled(enabled)
        self.e_mask.setEnabled(enabled)
        self.e_gw.setEnabled(enabled)
        if not enabled:
            self.e_ip.setFocus()

    def add_dns_field(self, layout, default_value=""):
        """添加 DNS 输入框"""
        dns_input = QLineEdit()
        dns_input.setMinimumWidth(300)
        dns_input.setPlaceholderText("DNS Server Address")
        if default_value:
            dns_input.setText(default_value)

        # 添加删除按钮
        btn_remove = QPushButton("×")
        btn_remove.setMaximumWidth(40)
        btn_remove.clicked.connect(lambda: self.remove_dns_field(layout, dns_input, btn_remove))

        row_layout = QHBoxLayout()
        row_layout.addWidget(dns_input)
        row_layout.addWidget(btn_remove)

        layout.addLayout(row_layout)
        self.dns_inputs.append(dns_input)

    def remove_dns_field(self, layout, dns_input, btn_remove):
        """删除 DNS 输入框"""
        if len(self.dns_inputs) <= 1:
            QMessageBox.warning(self, "Warning", "At least one DNS is required")
            return
        self.dns_inputs.remove(dns_input)
        # 找到并移除这个布局
        for i in range(layout.count()):
            item = layout.itemAt(i)
            if item and isinstance(item.layout(), QHBoxLayout):
                if item.layout().itemAt(0).widget() == dns_input:
                    # 清理 widget
                    dns_input.deleteLater()
                    btn_remove.deleteLater()
                    # 移除布局
                    while item.layout().count():
                        item.layout().takeAt(0)
                    layout.removeItem(item)
                    break

    def do_apply(self):
        """应用配置"""
        dev = self.iface_combo.currentText()
        if not dev:
            QMessageBox.warning(self, self.T["input_error"], "Please select network interface")
            return

        dhcp = self.dhcp_check.isChecked()
        ips, gw, dns, netmask = None, None, [], None

        if not dhcp:
            ip_str = self.e_ip.text().strip()
            netmask = self.e_mask.text().strip() or "255.255.255.0"
            if not ip_str or not netmask:
                QMessageBox.warning(self, self.T["input_error"], "Please fill in IP and Netmask")
                return
            ips = [ip_str]
            gw = self.e_gw.text().strip() or None
            # 从所有 DNS 输入框获取值
            dns = [dns_input.text().strip() for dns_input in self.dns_inputs if dns_input.text().strip()]

        perm = self.perm_check.isChecked()
        ok = self.network.config_perm(dev, ips, gw, dns, netmask) if perm else self.network.config_temp(dev, ips, gw, dns, netmask)
        self.manager.save_log(dev, str({"dhcp": dhcp, "ips": ips, "gateway": gw, "dns": dns, "netmask": netmask}))

        if ok:
            QMessageBox.information(self, "Success", self.T["success"])
        else:
            QMessageBox.critical(self, "Error", self.T["fail"])

        self.refresh_info()

    def do_export(self):
        """导出配置"""
        dev = self.iface_combo.currentText()
        if not dev:
            QMessageBox.warning(self, self.T["input_error"], "Please select network interface")
            return

        dhcp = self.dhcp_check.isChecked()
        ip_str = self.e_ip.text().strip()
        netmask = self.e_mask.text().strip()
        ips = [ip_str] if not dhcp and ip_str else None
        gw = self.e_gw.text().strip() or None
        dns = [dns_input.text().strip() for dns_input in self.dns_inputs if dns_input.text().strip()]

        fn = self.manager.export_config(dev, dhcp, ips, gw, dns)
        QMessageBox.information(self, "Export", f"{self.T['export_success']}\n{fn}")

    def do_import(self):
        """导入配置"""
        from PySide6.QtWidgets import QInputDialog

        fn = QFileDialog.getOpenFileName(self, "Import Config", "", "JSON Files (*.json)")[0]
        if not fn:
            return

        cfg = self.manager.import_config(fn)
        if not cfg:
            QMessageBox.critical(self, "Error", self.T["import_fail"])
            return

        if cfg["interface"] in [self.iface_combo.itemText(i) for i in range(self.iface_combo.count())]:
            self.iface_combo.setCurrentText(cfg["interface"])
        self.dhcp_check.setChecked(cfg["dhcp"])

        if not cfg["dhcp"] and cfg["ips"]:
            self.e_ip.setText(cfg["ips"][0].split("/")[0] if "/" in cfg["ips"][0] else cfg["ips"][0])
            if cfg.get("netmask"):
                self.e_mask.setText(cfg["netmask"])
            elif "/" in cfg["ips"][0]:
                prefix = cfg["ips"][0].split("/")[1]
                mask = self.network._prefix_to_mask(int(prefix))
                self.e_mask.setText(mask)

        if cfg.get("gateway"):
            self.e_gw.setText(cfg["gateway"])
        if cfg.get("dns"):
            # 清空现有 DNS 输入框
            for dns_input in self.dns_inputs:
                dns_input.clear()
            # 填充导入的 DNS
            for i, dns_value in enumerate(cfg["dns"]):
                if i < len(self.dns_inputs):
                    self.dns_inputs[i].setText(dns_value)
                else:
                    # 如果导入的 DNS 比现有的多，添加新输入框
                    self.add_dns_field(self.dns_fields_layout, dns_value)

        QMessageBox.information(self, "Success", self.T["import_success"])

    def do_ping(self):
        """Ping 测试"""
        from PySide6.QtWidgets import QInputDialog, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QSpinBox, QPushButton, QTextEdit, QDialogButtonBox
        import re

        # 创建自定义对话框
        dialog = QDialog(self)
        dialog.setWindowTitle(self.T["ping"])
        dialog.resize(500, 400)

        layout = QVBoxLayout()

        # 主机地址输入
        host_layout = QHBoxLayout()
        host_layout.addWidget(QLabel("主机地址:"))
        host_input = QLineEdit("www.baidu.com")
        host_input.setMinimumWidth(300)
        host_layout.addWidget(host_input)
        layout.addLayout(host_layout)

        # 参数设置
        params_layout = QHBoxLayout()

        # 包大小
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("包大小(字节):"))
        size_spin = QSpinBox()
        size_spin.setMinimum(1)
        size_spin.setMaximum(65507)
        size_spin.setValue(32)
        size_spin.setSuffix(" bytes")
        size_layout.addWidget(size_spin)
        size_layout.addStretch()
        params_layout.addLayout(size_layout)

        # 包个数
        count_layout = QHBoxLayout()
        count_layout.addWidget(QLabel("包个数:"))
        count_spin = QSpinBox()
        count_spin.setMinimum(1)
        count_spin.setMaximum(1000)
        count_spin.setValue(32)
        count_spin.setSuffix(" 个")
        count_layout.addWidget(count_spin)
        count_layout.addStretch()
        params_layout.addLayout(count_layout)

        layout.addLayout(params_layout)

        # 执行按钮
        btn_test = QPushButton("开始测试")
        btn_test.setMinimumHeight(40)
        layout.addWidget(btn_test)

        # 结果显示区域
        result_text = QTextEdit()
        result_text.setReadOnly(True)
        result_text.setMaximumHeight(200)
        result_text.setPlaceholderText("测试结果将显示在这里...")
        layout.addWidget(result_text)

        # 对话框按钮
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.setLayout(layout)

        def on_test():
            host = host_input.text().strip()
            if not host:
                QMessageBox.warning(dialog, "警告", "请输入主机地址")
                return

            size = size_spin.value()
            count = count_spin.value()

            result_text.clear()
            result_text.append(f"正在 Ping {host}...")
            result_text.append(f"包大小: {size} 字节, 包个数: {count} 个")
            result_text.append("-" * 50)
            result_text.append("测试中，请稍候...")

            QApplication.processEvents()  # 刷新界面

            result = self.network.ping_test(host, count=count, size=size)

            result_text.clear()

            if result["success"]:
                result_text.append(f"✓ Ping 测试成功\n")
                result_text.append("-" * 50)
                result_text.append(f"目标主机: {result['host']}")
                result_text.append(f"包大小: {result['size']} 字节")
                result_text.append(f"发送包数: {result['transmitted']}")
                result_text.append(f"接收包数: {result['received']}")
                result_text.append(f"丢失包数: {result['lost']}")
                result_text.append(f"丢包率: {result['loss_rate']}%")
                result_text.append(f"最小延迟: {result['min_time']} ms")
                result_text.append(f"最大延迟: {result['max_time']} ms")
                result_text.append(f"平均延迟: {result['avg_time']} ms")

                if result['received'] == result['transmitted']:
                    result_text.append(f"\n网络连接良好！")
                elif result['loss_rate'] < 20:
                    result_text.append(f"\n网络连接正常，有少量丢包。")
                else:
                    result_text.append(f"\n网络连接不稳定，丢包率较高！")

                if result["details"]:
                    result_text.append(f"\n详细信息:\n{result['details']}")
            else:
                result_text.append(f"✗ Ping 测试失败\n")
                result_text.append("-" * 50)
                result_text.append(f"目标主机: {result['host']}")
                result_text.append(f"无法连接到目标主机")

                if result.get("details"):
                    result_text.append(f"\n错误信息:\n{result['details']}")

        btn_test.clicked.connect(on_test)
        dialog.exec()

    def do_net_check(self):
        """网络检测"""
        info = self.network.check_network()
        QMessageBox.information(self, self.T["net_check"], str(info))
