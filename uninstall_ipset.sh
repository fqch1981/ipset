#!/bin/bash
# -*- coding: utf-8 -*-
#
# 程序名称: ip_config
# 作者: 冯启昌(rnin)
# 电子邮箱: fqch1981@163.com
# 本程序使用《GNU通用公共许可证（GPL）》
#
# Linux IP 配置工具 - 卸载脚本


set -e

echo "========================================="
echo "  卸载 Linux IP 配置工具"
echo "========================================="

# 检查 root 权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此脚本"
    echo "示例: sudo bash uninstall_ipset.sh"
    exit 1
fi

INSTALL_DIR="/opt/ipset"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"
DESKTOP_FILE="/usr/share/applications/IP_config.desktop"
BIN_FILE="/usr/local/bin/IP_config"
BIN_LINK="/usr/local/bin/ipset"

# 检查程序是否已安装
if [ ! -d "$INSTALL_DIR" ]; then
    echo "程序未安装或已被卸载"
    exit 0
fi

echo ""
echo "以下文件和目录将被删除："
echo "  1. 程序目录: $INSTALL_DIR"
echo "  2. 配置目录: /etc/ip_config"
echo "  3. 日志目录: /var/log/ip_config"
echo "  4. 服务文件: $SERVICE_FILE"
echo "  5. 桌面启动器: $DESKTOP_FILE"
echo "  6. 命令行工具: $BIN_FILE"
echo "  7. 命令行链接: $BIN_LINK"

# 检查是否有其他进程正在使用
echo ""
echo "正在检查是否有其他程序正在使用..."
if pgrep -f "ip_config.py" > /dev/null 2>&1; then
    echo "警告：检测到以下进程正在运行 ip_config.py："
    pgrep -f "ip_config.py"
    echo ""
    echo "这些进程将在卸载后被终止"
fi

# 检查桌面快捷方式
DESKTOP_SHORTCUTS=""
if [ -d "/home" ]; then
    for user_home in /home/*/; do
        if [ -d "$user_home/Desktop" ]; then
            DESKTOP_FILE_USER="$user_home/Desktop/IP_config.desktop"
            if [ -f "$DESKTOP_FILE_USER" ]; then
                DESKTOP_SHORTCUTS="$DESKTOP_SHORTCUTS $DESKTOP_FILE_USER"
            fi
        fi
    done
    
    if [ -n "$DESKTOP_SHORTCUTS" ]; then
        echo ""
        echo "以下桌面快捷方式将被删除："
        for ds in $DESKTOP_SHORTCUTS; do
            echo "  $ds"
        done
    fi
fi

echo ""
echo "========================================="
read -p "确认卸载? (输入 'yes' 确认): " confirm
if [ "$confirm" != "yes" ]; then
    echo "取消卸载"
    exit 0
fi

echo ""
echo "开始卸载..."

# 停止并禁用服务
if [ -f "$SERVICE_FILE" ]; then
    echo "正在停止并禁用服务..."
    systemctl stop ipset-gui.service 2>/dev/null || true
    systemctl disable ipset-gui.service 2>/dev/null || true
    systemctl daemon-reload 2>/dev/null || true
    rm -f "$SERVICE_FILE"
    echo "已停止并禁用服务"
fi

# 终止相关进程
if pgrep -f "ip_config.py" > /dev/null 2>&1; then
    echo "正在终止相关进程..."
    pkill -f "ip_config.py" 2>/dev/null || true
    echo "已终止相关进程"
fi

# 删除桌面启动器
if [ -f "$DESKTOP_FILE" ]; then
    rm -f "$DESKTOP_FILE"
    echo "已删除桌面启动器"
fi

# 删除桌面快捷方式
for ds in $DESKTOP_SHORTCUTS; do
    rm -f "$ds"
    echo "已删除桌面快捷方式: $ds"
done

# 删除命令行工具
if [ -f "$BIN_FILE" ]; then
    rm -f "$BIN_FILE"
    echo "已删除命令行工具"
fi

if [ -f "$BIN_LINK" ]; then
    rm -f "$BIN_LINK"
    echo "已删除命令行链接"
fi

# 删除程序目录
if [ -d "$INSTALL_DIR" ]; then
    rm -rf "$INSTALL_DIR"
    echo "已删除程序目录"
fi

# 删除配置目录
if [ -d "/etc/ip_config" ]; then
    rm -rf "/etc/ip_config"
    echo "已删除配置目录"
fi

# 删除日志目录
if [ -d "/var/log/ip_config" ]; then
    rm -rf "/var/log/ip_config"
    echo "已删除日志目录"
fi

echo ""
echo "========================================="
echo "  卸载完成！"
echo "========================================="
echo ""
echo "注意：Python 解释器未被卸载"
echo "如需完全清理，请手动卸载 Python（仅当没有其他程序使用时）"
echo ""
echo "如需重新安装，请运行对应的安装脚本"
echo "========================================="
