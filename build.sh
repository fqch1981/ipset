#!/bin/bash
# -*- coding: utf-8 -*-
#
# 程序名称: ip_config
# 作者: 冯启昌(rnin)
# 电子邮箱: fqch1981@163.com
# 本程序使用《GNU通用公共许可证（GPL）》
#
# Linux IP 配置工具 - 打包脚本
# 生成可直接运行的 .run 安装包


set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/build"
PACKAGE_NAME="ipset-installer"
VERSION="1.0.0"
PACKAGE_FILE="${PACKAGE_NAME}-${VERSION}.run"

echo "========================================="
echo "  开始打包 Linux IP 配置工具"
echo "========================================="

# 清理旧的构建目录
echo "清理构建目录..."
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

# 创建安装包目录结构
echo "创建目录结构..."
mkdir -p "$BUILD_DIR/ipset"
mkdir -p "$BUILD_DIR/scripts"

# 复制程序文件
echo "复制程序文件..."
cp "$SCRIPT_DIR/ip_config.py" "$BUILD_DIR/ipset/"
cp "$SCRIPT_DIR/network_config.py" "$BUILD_DIR/ipset/"
cp -r "$SCRIPT_DIR/window" "$BUILD_DIR/ipset/"
chmod +x "$BUILD_DIR/ipset/ip_config.py"

# 复制依赖文件
echo "复制依赖文件..."
cp "$SCRIPT_DIR/requirements.txt" "$BUILD_DIR/ipset/"

# 创建安装脚本
cat > "$BUILD_DIR/install.sh" << 'EOFSCRIPT'
#!/bin/bash
# -*- coding: utf-8 -*-
"""
IP 配置工具 - 安装脚本
"""

set -e

INSTALL_DIR="/opt/ipset"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"
EXTRACT_DIR=$(mktemp -d)

echo "========================================="
echo "  Linux IP 配置工具 - 安装程序"
echo "========================================="

# 检查 root 权限
if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此安装程序"
    echo "示例: sudo bash ipset-installer.run"
    exit 1
fi

# 解压文件
echo "正在解压文件..."
ARCHIVE_LINE=$(awk '/^__ARCHIVE_BELOW__/ {print NR + 1; exit 0; }' "$0")
tail -n +$ARCHIVE_LINE "$0" | tar xzf - -C "$EXTRACT_DIR"

# 进入解压目录
cd "$EXTRACT_DIR"

# 检测操作系统
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    echo "检测到操作系统: $PRETTY_NAME"
else
    echo "无法检测操作系统类型"
    exit 1
fi

# 安装系统依赖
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
pip3 install -r "$EXTRACT_DIR/ipset/requirements.txt" || {
    echo "安装失败，尝试使用 --break-system-packages..."
    pip3 install --break-system-packages -r "$EXTRACT_DIR/ipset/requirements.txt"
}

# 安装程序文件
echo "正在安装程序文件..."
mkdir -p "$INSTALL_DIR"
cp -r "$EXTRACT_DIR/ipset/"* "$INSTALL_DIR/"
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
if [ -d "/usr/share/applications" ]; then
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

# 询问是否安装自启动服务
echo ""
read -p "是否安装 GUI 自启动服务? (y/n): " install_service
if [ "$install_service" = "y" ] || [ "$install_service" = "Y" ]; then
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

    systemctl daemon-reload
    systemctl enable ipset-gui.service
    echo "已安装自启动服务（需要手动启动）"
fi

# 清理临时文件
echo "清理临时文件..."
rm -rf "$EXTRACT_DIR"

echo ""
echo "========================================="
echo "  安装完成！"
echo "========================================="
echo ""
echo "使用方法:"
echo "  命令行启动: IP_config"
echo "  或使用别名: ipset"
echo "  GUI 模式:   IP_config"
echo "  英文模式:   IP_config -l en"
echo "  或在桌面双击 IP_config 图标"
echo ""
echo "如果安装了自启动服务，可用以下命令管理:"
echo "  启动服务: sudo systemctl start ipset-gui"
echo "  查看状态: sudo systemctl status ipset-gui"
echo ""
echo "桌面快捷方式:"
echo "  桌面图标: 双击 IP_config 图标"
echo "  应用菜单: 在网络/设置分类中找到 IP配置工具"
echo ""
echo "注意: 首次使用请打开新的终端或运行以下命令使 PATH 生效:"
echo "  source ~/.bashrc  或 source ~/.zshrc"
echo ""
echo "祝您使用愉快！"
exit 0

__ARCHIVE_BELOW__
EOFSCRIPT

chmod +x "$BUILD_DIR/install.sh"

# 创建 tar.gz 压缩包
echo "创建压缩包..."
cd "$BUILD_DIR"
tar czf "${PACKAGE_NAME}-${VERSION}.tar.gz" ipset install.sh

# 创建 .run 安装包
echo "生成 .run 安装包..."
cat "$BUILD_DIR/install.sh" "$BUILD_DIR/${PACKAGE_NAME}-${VERSION}.tar.gz" > "$SCRIPT_DIR/$PACKAGE_FILE"
chmod +x "$SCRIPT_DIR/$PACKAGE_FILE"

# 清理临时文件
cd "$SCRIPT_DIR"
rm -rf "$BUILD_DIR"

echo ""
echo "========================================="
echo "  打包完成！"
echo "========================================="
echo ""
echo "生成的安装包: $PACKAGE_FILE"
echo "文件大小: $(du -h "$PACKAGE_FILE" | cut -f1)"
echo ""
echo "使用方法:"
echo "1. 将 $PACKAGE_FILE 上传到 Linux 服务器"
echo "2. 运行: sudo bash $PACKAGE_FILE"
echo "3. 程序将自动安装并配置"
echo ""
EOF
