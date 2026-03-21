#!/bin/bash
# -*- coding: utf-8 -*-
#
# 程序名称: ip_config
# 作者: 冯启昌(rnin)
# 电子邮箱: fqch1981@163.com
# 本程序使用《GNU通用公共许可证（GPL）》
#
# Linux IP 配置工具 - GUI 服务安装脚本


set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"

echo "========================================="
echo "  安装 GUI 自启动服务"
echo "========================================="

# 检查 root 权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此脚本"
    echo "示例: sudo bash install_service.sh"
    exit 1
fi

# 检查是否已安装
if [ ! -d "/opt/ipset" ]; then
    echo "错误: 程序未安装，请先运行 deploy.sh"
    exit 1
fi

# 创建 systemd 服务文件
cat > "$SERVICE_FILE" << 'EOF'
[Unit]
Description=IP Config Tool GUI Service
After=network.target graphical.target

[Service]
Type=simple
User=root
Environment=DISPLAY=:0
WorkingDirectory=/opt/ipset
ExecStart=/usr/bin/python3 /opt/ipset/ip_config.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 重新加载 systemd
echo "正在配置 systemd 服务..."
systemctl daemon-reload

# 启用服务（不立即启动，因为可能没有图形界面）
echo "正在启用服务..."
systemctl enable ipset-gui.service

echo "========================================="
echo "  服务安装完成！"
echo "========================================="
echo ""
echo "服务管理命令:"
echo "  启动服务: sudo systemctl start ipset-gui"
echo "  停止服务: sudo systemctl stop ipset-gui"
echo "  查看状态: sudo systemctl status ipset-gui"
echo "  禁用开机: sudo systemctl disable ipset-gui"
echo ""
echo "注意: GUI 服务需要图形界面环境才能正常显示"
echo "建议在系统登录后再手动启动服务"
EOF
