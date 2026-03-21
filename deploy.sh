#!/bin/bash
# -*- coding: utf-8 -*-
#
# 程序名称: ip_config
# 作者: 冯启昌(rnin)
# 电子邮箱: fqch1981@163.com
# 本程序使用《GNU通用公共许可证（GPL）》
#
# Linux IP 配置工具 - 部署脚本


set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="/opt/ipset"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"

echo "========================================="
echo "  Linux IP 配置工具 - 部署脚本"
echo "========================================="

# 检查 root 权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此脚本"
    echo "示例: sudo bash deploy.sh"
    exit 1
fi

# 检查操作系统
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    echo "检测到操作系统: $PRETTY_NAME"
else
    echo "无法检测操作系统类型"
    exit 1
fi

# 安装依赖
echo "正在安装系统依赖..."
case $OS in
    ubuntu|debian)
        apt-get update
        apt-get install -y python3 python3-pip iproute2 netplan.io
        ;;
    centos|rhel|fedora)
        yum install -y python3 python3-pip iproute netplan
        ;;
    kylin|uos)
        apt-get update
        apt-get install -y python3 python3-pip iproute2 netplan.io
        ;;
    *)
        echo "不支持的操作系统: $OS"
        exit 1
        ;;
esac

# 安装 Python 依赖
echo "正在安装 Python 依赖..."
pip3 install -r "$SCRIPT_DIR/requirements.txt" || {
    echo "安装失败，尝试使用 --break-system-packages..."
    pip3 install --break-system-packages -r "$SCRIPT_DIR/requirements.txt"
}

# 创建安装目录
echo "正在安装程序文件..."
mkdir -p "$INSTALL_DIR"

# 复制程序文件
cp -r "$SCRIPT_DIR/ip_config.py" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/network_config.py" "$INSTALL_DIR/"
cp -r "$SCRIPT_DIR/window" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/ip_config.py"

# 创建日志和配置目录
mkdir -p /etc/ip_config
mkdir -p /var/log/ip_config

# 创建启动脚本 - 支持直接输入 IP_config 运行
cat > /usr/local/bin/IP_config << 'EOF'
#!/bin/bash
cd /opt/ipset
python3 ip_config.py "$@"
EOF
chmod +x /usr/local/bin/IP_config

# 创建软链接 ipset 作为别名
ln -sf /usr/local/bin/IP_config /usr/local/bin/ipset

# 将安装路径添加到 PATH
PROFILE_FILE=""
if [ -f "$HOME/.bashrc" ]; then
    PROFILE_FILE="$HOME/.bashrc"
elif [ -f "$HOME/.zshrc" ]; then
    PROFILE_FILE="$HOME/.zshrc"
elif [ -f /etc/profile ]; then
    PROFILE_FILE="/etc/profile"
fi

# 检查 /usr/local/bin 是否在 PATH 中
if ! echo $PATH | grep -q "/usr/local/bin"; then
    echo "将 /usr/local/bin 添加到 PATH..."
    if [ -n "$PROFILE_FILE" ]; then
        echo "" >> "$PROFILE_FILE"
        echo "# IP Config Tool" >> "$PROFILE_FILE"
        echo "export PATH=/usr/local/bin:\$PATH" >> "$PROFILE_FILE"
        echo "已添加到 $PROFILE_FILE"
    fi
fi

# 创建桌面启动器
if [ -n "$XDG_DATA_DIRS" ] || [ -d "/usr/share/applications" ]; then
    cat > /usr/share/applications/IP_config.desktop << 'EOF'
[Desktop Entry]
Name=IP Config Tool
Name[zh_CN]=IP配置工具
GenericName=IP_config
Comment=Linux Network Configuration Tool
Comment[zh_CN]=Linux网络配置工具
Exec=/usr/local/bin/IP_config
Icon=network-wired
Terminal=true
Type=Application
Categories=Network;Settings;System;
Keywords=network;ip;config;配置;
StartupNotify=true
EOF
    echo "已创建桌面启动器: /usr/share/applications/IP_config.desktop"
fi

# 为所有用户创建桌面快捷方式
if [ -d "/home" ]; then
    for user_home in /home/*/; do
        if [ -d "$user_home/Desktop" ]; then
            cp /usr/share/applications/IP_config.desktop "$user_home/Desktop/"
            chmod +x "$user_home/Desktop/IP_config.desktop"
            echo "已为用户创建桌面快捷方式: $user_home/Desktop/IP_config.desktop"
        fi
    done
fi

echo "========================================="
echo "  部署完成！"
echo "========================================="
echo ""
echo "使用方法:"
echo "  命令行启动: IP_config"
echo "  或使用别名: ipset"
echo "  GUI 模式:   IP_config"
echo "  英文模式:   IP_config -l en"
echo "  或在桌面双击 IP_config 图标"
echo ""
echo "桌面快捷方式:"
echo "  桌面图标: 双击桌面上的 IP_config 图标"
echo "  应用菜单: 在网络/设置分类中找到 IP配置工具"
echo ""
echo "注意: 首次使用请打开新的终端或运行以下命令使 PATH 生效:"
echo "  source ~/.bashrc  或 source ~/.zshrc"
echo ""
echo "如需配置开机自启 GUI 服务，请运行:"
echo "  sudo bash install_service.sh"
echo ""
echo "桌面快捷方式位置:"
echo "  全局菜单: /usr/share/applications/IP_config.desktop"
echo "  用户桌面: ~/Desktop/IP_config.desktop (如果存在)"
echo ""
EOF
