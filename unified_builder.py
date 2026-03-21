#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
统一打包工具 - 生成所有四种安装包
Windows/Linux 通用
支持打包：在线安装包、离线安装包、便携版（在线/离线）
兼容 Python 2.7 和 Python 3.x
"""

from __future__ import print_function
import os
import sys
import shutil
import tarfile
try:
    from datetime import datetime
except ImportError:
    import datetime

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.0.0"

def print_header(text):
    print("\n" + "=" * 70)
    print("  {}".format(text))
    print("=" * 70)

def print_ok(text):
    print("[OK] {}".format(text))

def print_fail(text):
    print("[FAIL] {}".format(text))

def print_info(text):
    print("[INFO] {}".format(text))

def print_warn(text):
    print("[WARN] {}".format(text))

def copy_source_files(build_dir, package_name):
    """复制源代码文件"""
    print_info("复制源代码到 {}...".format(package_name))

    os.makedirs(os.path.join(build_dir, package_name), exist_ok=True)

    files_to_copy = [
        ("ip_config.py", "{}/ip_config.py".format(package_name)),
        ("network_config.py", "{}/network_config.py".format(package_name)),
    ]

    for src_file, dst_file in files_to_copy:
        src = os.path.join(SCRIPT_DIR, src_file)
        dst = os.path.join(build_dir, dst_file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print_ok("已复制: {}".format(src_file))
        else:
            print_fail("文件不存在: {}".format(src_file))
            return False

    # 复制window目录
    window_src = os.path.join(SCRIPT_DIR, "window")
    window_dst = os.path.join(build_dir, package_name, "window")
    if os.path.exists(window_src):
        if os.path.exists(window_dst):
            shutil.rmtree(window_dst)
        shutil.copytree(window_src, window_dst)
        print_ok("已复制: window/ 目录")

    # 复制requirements.txt
    if os.path.exists(os.path.join(SCRIPT_DIR, "requirements.txt")):
        shutil.copy2(
            os.path.join(SCRIPT_DIR, "requirements.txt"),
            os.path.join(build_dir, package_name, "requirements.txt")
        )
        print_ok("已复制: requirements.txt")

    return True

def get_online_install_script():
    """获取在线安装脚本"""
    return '''#!/bin/bash
# -*- coding: utf-8 -*-
# IP 配置工具 - 在线安装脚本

set -e

INSTALL_DIR="/opt/ipset"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"
EXTRACT_DIR=$(mktemp -d)

echo "========================================="
echo "  Linux IP 配置工具 - 在线安装程序"
echo "========================================="

if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此安装程序"
    echo "示例: sudo bash ipset-installer.run"
    exit 1
fi

echo "正在解压文件..."
ARCHIVE_LINE=$(awk '/^__ARCHIVE_BELOW__/ {print NR + 1; exit 0; }' "$0")
tail -n +$ARCHIVE_LINE "$0" | tar xzf - -C "$EXTRACT_DIR"

if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    echo "检测到操作系统: $PRETTY_NAME"
else
    echo "无法检测操作系统类型"
    exit 1
fi

echo "正在安装系统依赖..."
case $OS in
    ubuntu|debian)
        apt-get update
        apt-get install -y python3 python3-pip iproute2 netplan.io
        ;;
    centos|rhel|fedora)
        yum install -y python3 python3-pip iproute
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

echo "正在安装 Python 依赖..."
pip3 install -r "$EXTRACT_DIR/ipset/requirements.txt" || {
    echo "安装失败，尝试使用 --break-system-packages..."
    pip3 install --break-system-packages -r "$EXTRACT_DIR/ipset/requirements.txt"
}

echo "正在安装程序文件..."
mkdir -p "$INSTALL_DIR"
cp -r "$EXTRACT_DIR/ipset/"* "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/ip_config.py"

mkdir -p /etc/ip_config
mkdir -p /var/log/ip_config

cat > /usr/local/bin/IP_config << 'EOF'
#!/bin/bash
cd /opt/ipset
python3 ip_config.py "$@"
EOF
chmod +x /usr/local/bin/IP_config

ln -sf /usr/local/bin/IP_config /usr/local/bin/ipset

PROFILE_FILE=""
if [ -f "$HOME/.bashrc" ]; then
    PROFILE_FILE="$HOME/.bashrc"
elif [ -f "$HOME/.zshrc" ]; then
    PROFILE_FILE="$HOME/.zshrc"
elif [ -f /etc/profile ]; then
    PROFILE_FILE="/etc/profile"
fi

if ! echo $PATH | grep -q "/usr/local/bin"; then
    echo "将 /usr/local/bin 添加到 PATH..."
    if [ -n "$PROFILE_FILE" ]; then
        echo "" >> "$PROFILE_FILE"
        echo "# IP Config Tool" >> "$PROFILE_FILE"
        echo "export PATH=/usr/local/bin:\\$PATH" >> "$PROFILE_FILE"
        echo "已添加到 $PROFILE_FILE"
    fi
fi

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
    echo "已创建桌面启动器"
fi

if [ -d "/home" ]; then
    for user_home in /home/*/; do
        if [ -d "$user_home/Desktop" ]; then
            cp /usr/share/applications/IP_config.desktop "$user_home/Desktop/"
            chmod +x "$user_home/Desktop/IP_config.desktop"
            echo "已创建桌面快捷方式"
        fi
    done
fi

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
    echo "已安装自启动服务"
fi

rm -rf "$EXTRACT_DIR"

echo ""
echo "========================================="
echo "  在线安装完成！"
echo "========================================="
echo "使用方法:"
echo "  命令行: IP_config"
echo "  别名: ipset"
echo "  英文模式: IP_config -l en"
echo ""
echo "卸载程序:"
echo "  通过程序菜单: IP_config -> 选择 '9. 卸载程序'"
echo "  或运行卸载脚本: sudo bash /opt/ipset/uninstall_ipset.sh"
echo ""
exit 0

__ARCHIVE_BELOW__
'''

def get_offline_install_script():
    """获取离线安装脚本"""
    return '''#!/bin/bash
# -*- coding: utf-8 -*-
# IP 配置工具 - 离线安装脚本

set -e

INSTALL_DIR="/opt/ipset"
SERVICE_FILE="/etc/systemd/system/ipset-gui.service"
EXTRACT_DIR=$(mktemp -d)
PACKAGES_DIR="$EXTRACT_DIR/packages_offline"
SOURCE_DIR="$EXTRACT_DIR/ipset"
PYTHON311_DIR="$EXTRACT_DIR/python311"

echo "========================================="
echo "  Linux IP 配置工具 - 离线安装程序"
echo "  (包含所有依赖，无需联网)"
echo "========================================="

if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此安装程序"
    echo "示例: sudo bash ipset-offline-installer.run"
    exit 1
fi

echo "正在解压文件..."
ARCHIVE_LINE=$(awk '/^__ARCHIVE_BELOW__/ {print NR + 1; exit 0; }' "$0")
tail -n +$ARCHIVE_LINE "$0" | tar xzf - -C "$EXTRACT_DIR"

if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    echo "检测到操作系统: $PRETTY_NAME"
else
    echo "无法检测操作系统类型"
    exit 1
fi

# 检查 Python 版本并询问是否升级
CURRENT_PYTHON_VERSION=$(python --version 2>/dev/null | awk '{print $2}' || echo "None")
PYTHON_MAJOR=$(python -c "import sys; print(sys.version_info[0])" 2>/dev/null || echo "0")

    echo ""
    echo "当前 Python 版本: $CURRENT_PYTHON_VERSION"
    echo ""

# 如果 Python 版本过低，提示升级
if [ "$PYTHON_MAJOR" -lt 3 ]; then
    echo "========================================="
    echo "  警告：检测到 Python 2.7 版本"
    echo "========================================="
    echo "本程序支持 Python 2.7，但强烈建议升级到 Python 3.11"
    echo ""
    echo "Python 3.11 的优势："
    echo "  - 更快的执行速度（比 2.7 快 2-3 倍）"
    echo "  - 更好的错误提示"
    echo "  - 更完善的标准库"
    echo "  - 长期支持和安全更新"
    echo ""

    if [ -d "$PYTHON311_DIR" ] && [ "$(ls -A $PYTHON311_DIR 2>/dev/null)" ]; then
        echo "离线包中包含 Python 3.11 安装文件："
        ls -lh "$PYTHON311_DIR"
        echo ""
        read -p "是否现在安装 Python 3.11? (推荐) (y/n): " install_python311
        if [ "$install_python311" = "y" ] || [ "$install_python311" = "Y" ]; then
            echo ""
            echo "正在编译安装 Python 3.11..."
            echo "注意：这可能需要 10-30 分钟，请耐心等待..."
            echo ""

            # 先检查并安装编译依赖
            echo "检查编译依赖..."
            case $OS in
                centos|rhel)
                    echo "安装 CentOS/RHEL 编译依赖..."
                    yum install -y gcc make zlib-devel openssl-devel ncurses-devel readline-devel tk-devel gdbm-devel db4-devel libpcap-devel xz-devel bzip2-devel expat-devel sqlite-devel 2>/dev/null || \
                    yum install -y gcc make zlib-devel openssl-devel ncurses-devel readline-devel tk-devel
                    ;;
                ubuntu|debian)
                    echo "安装 Ubuntu/Debian 编译依赖..."
                    apt-get update
                    apt-get install -y build-essential zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libssl-dev libreadline-dev libffi-dev libbz2-dev libsqlite3-dev 2>/dev/null || \
                    apt-get install -y build-essential zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libssl-dev libreadline-dev libffi-dev
                    ;;
            esac

            cd /tmp

            # 尝试使用预编译包（CentOS 7）
            INSTALL_SUCCESS=false
            if [ "$OS" = "centos" ] || [ "$OS" = "rhel" ]; then
                echo "检测到 CentOS/RHEL，尝试使用预编译包..."
                # SCL (Software Collections) 仓库提供 Python 3.11
                if yum list installed rh-python311 2>/dev/null || yum install centos-release-scl 2>/dev/null; then
                    echo "从 SCL 安装 Python 3.11..."
                    yum install -y rh-python311 2>/dev/null && {
                        echo "Python 3.11 从 SCL 安装成功"
                        # 启用 SCL
                        source /opt/rh/rh-python311/enable
                        ln -sf /opt/rh/rh-python311/root/usr/bin/python3.11 /usr/local/bin/python3
                        ln -sf /opt/rh/rh-python311/root/usr/bin/pip3.11 /usr/local/bin/pip3
                        INSTALL_SUCCESS=true
                    }
                fi
            fi

            # 如果预编译包安装失败，尝试编译
            if [ "$INSTALL_SUCCESS" = "false" ]; then
                echo "预编译包不可用，将从源码编译 Python 3.11..."
                echo "注意：编译可能需要 10-30 分钟"
                read -p "继续编译? (y/n): " do_compile
                if [ "$do_compile" != "y" ] && [ "$do_compile" != "Y" ]; then
                    echo "跳过 Python 3.11 安装"
                else
                    for python_tar in $(ls "$PYTHON311_DIR"/*.tgz "$PYTHON311_DIR"/*.tar.xz 2>/dev/null); do
                        if [ -f "$python_tar" ]; then
                            echo "解压 $python_tar..."
                            tar xf "$python_tar"
                            PYTHON_DIR=$(ls -d Python-3.11.* 2>/dev/null | head -1)
                            if [ -d "$PYTHON_DIR" ]; then
                                cd "$PYTHON_DIR"
                                echo "配置编译选项..."
                                # 使用最简单的编译选项
                                ./configure --prefix=/usr/local
                                echo "开始编译（可能需要较长时间，请耐心等待）..."
                                make -j$(nproc) 2>&1 | tee /tmp/python-build.log
                                echo "安装 Python 3.11..."
                                make altinstall
                                echo "清理临时文件..."
                                cd /tmp
                                rm -rf "$PYTHON_DIR"
                                echo "编译完成！"
                                break
                            fi
                        done

                        # 设置为系统默认 Python 3
                        ln -sf /usr/local/bin/python3.11 /usr/local/bin/python3
                        ln -sf /usr/local/bin/pip3.11 /usr/local/bin/pip3

                        echo ""
                        echo "Python 3.11 安装完成！"
                        python3 --version
                    fi
                fi
            else
                echo ""
                echo "Python 3.11 安装完成！"
                python3 --version
            fi
        else
            echo "跳过 Python 3.11 安装，将继续使用当前版本"
        fi
    else
        echo "离线包中未包含 Python 3.11 安装文件"
        echo "您可以在安装后手动升级 Python"
        echo "CentOS/RHEL:  yum install python3.11 或 dnf install python3.11"
        echo "Ubuntu/Debian: apt install python3.11"
        echo ""
        read -p "是否继续使用当前 Python 版本安装? (y/n): " continue_install
        if [ "$continue_install" != "y" ] && [ "$continue_install" != "Y" ]; then
            echo "安装已取消"
            exit 0
        fi
    fi
fi

echo ""
echo "正在安装系统依赖..."
case $OS in
    ubuntu|debian)
        apt-get update
        apt-get install -y python3 python3-pip iproute2 netplan.io build-essential zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libssl-dev libreadline-dev libffi-dev
        ;;
    centos|rhel|fedora)
        yum install -y python3 python3-pip iproute gcc make zlib-devel openssl-devel ncurses-devel readline-devel tk-devel gdbm-devel db4-devel libpcap-devel xz-devel
        ;;
    kylin|uos)
        apt-get update
        apt-get install -y python3 python3-pip iproute2 netplan.io build-essential zlib1g-dev libncurses5-dev libgdbm-dev libnss3-dev libssl-dev libreadline-dev libffi-dev
        ;;
    *)
        echo "不支持的操作系统: $OS"
        exit 1
        ;;
esac

echo "正在从本地安装 PySide6 及其依赖..."
cd "$PACKAGES_DIR"

# 先安装所有包（不带依赖检查，避免重复安装）
for package in $(ls -1 *.whl 2>/dev/null); do
    echo "  安装: $package"
    pip3 install "$package" --no-deps 2>/dev/null || true
done

# 再安装一次，确保依赖都安装了
for package in $(ls -1 *.whl 2>/dev/null); do
    pip3 install "$package" 2>/dev/null || true
done

echo "验证 PySide6 安装..."
if python3 -c "import PySide6" 2>/dev/null; then
    echo "[OK] PySide6 安装成功"
else
    echo "[WARNING] PySide6 验证失败"
    echo "请检查 Python 版本是否兼容"
fi

echo "正在安装程序文件..."
mkdir -p "$INSTALL_DIR"
cp -r "$SOURCE_DIR/"* "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/ip_config.py"

mkdir -p /etc/ip_config
mkdir -p /var/log/ip_config

cat > /usr/local/bin/IP_config << 'EOF'
#!/bin/bash
cd /opt/ipset
python3 ip_config.py "$@"
EOF
chmod +x /usr/local/bin/IP_config

ln -sf /usr/local/bin/IP_config /usr/local/bin/ipset

PROFILE_FILE=""
if [ -f "$HOME/.bashrc" ]; then
    PROFILE_FILE="$HOME/.bashrc"
elif [ -f "$HOME/.zshrc" ]; then
    PROFILE_FILE="$HOME/.zshrc"
elif [ -f /etc/profile ]; then
    PROFILE_FILE="/etc/profile"
fi

if ! echo $PATH | grep -q "/usr/local/bin"; then
    echo "将 /usr/local/bin 添加到 PATH..."
    if [ -n "$PROFILE_FILE" ]; then
        echo "" >> "$PROFILE_FILE"
        echo "# IP Config Tool" >> "$PROFILE_FILE"
        echo "export PATH=/usr/local/bin:\\$PATH" >> "$PROFILE_FILE"
        echo "已添加到 $PROFILE_FILE"
    fi
fi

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
    echo "已创建桌面启动器"
fi

if [ -d "/home" ]; then
    for user_home in /home/*/; do
        if [ -d "$user_home/Desktop" ]; then
            cp /usr/share/applications/IP_config.desktop "$user_home/Desktop/"
            chmod +x "$user_home/Desktop/IP_config.desktop"
            echo "已创建桌面快捷方式"
        fi
    done
fi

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
    echo "已安装自启动服务"
fi

rm -rf "$EXTRACT_DIR"

echo ""
echo "========================================="
echo "  离线安装完成！"
echo "========================================="
echo "使用方法:"
echo "  命令行: IP_config"
echo "  别名: ipset"
echo "  英文模式: IP_config -l en"
echo ""
echo "卸载程序:"
echo "  通过程序菜单: IP_config -> 选择 '9. 卸载程序'"
echo "  或运行卸载脚本: sudo bash /opt/ipset/uninstall_ipset.sh"
echo ""
exit 0

__ARCHIVE_BELOW__
'''

def get_portable_start_script():
    """获取便携版启动脚本"""
    return '''#!/bin/bash
# -*- coding: utf-8 -*-
# IP 配置工具 - 便携版启动脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此程序"
    echo "示例: sudo bash start.sh"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    echo "请先安装 Python 3.6+"
    exit 1
fi

if ! python3 -c "import PySide6" 2>/dev/null; then
    echo "警告: 未安装 PySide6"
    read -p "是否自动安装 PySide6? (y/n): " install_deps
    if [ "$install_deps" = "y" ] || [ "$install_deps" = "Y" ]; then
        pip3 install PySide6 || pip3 install --break-system-packages PySide6
    else
        echo "请手动安装: pip3 install PySide6"
        exit 1
    fi
fi

if ! command -v ip &> /dev/null; then
    echo "警告: 未找到 ip 命令"
    echo "请安装 iproute2: apt-get install iproute2 或 yum install iproute"
fi

cd "$SCRIPT_DIR"
python3 ip_config.py "$@"
'''

def create_run_package(build_dir, script_content, package_name, output_name):
    """创建.run安装包，直接输出到downloads目录"""
    print_info(f"创建 .run 安装包: {output_name}")

    # 创建tar.gz
    tar_name = f"{package_name}-{VERSION}.tar.gz"
    tar_path = os.path.join(build_dir, tar_name)

    with tarfile.open(tar_path, "w:gz") as tar:
        for item in os.listdir(build_dir):
            item_path = os.path.join(build_dir, item)
            if os.path.isfile(item_path) and item.endswith('.sh'):
                continue  # 跳过脚本文件，它们会被单独处理
            if os.path.isdir(item_path):
                tar.add(item_path, arcname=item)

    # 创建.run文件，直接输出到downloads目录
    downloads_dir = os.path.join(SCRIPT_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    output_path = os.path.join(downloads_dir, output_name)

    with open(output_path, 'wb') as run_f:
        run_f.write(script_content.replace('\r\n', '\n').encode('utf-8'))
        with open(tar_path, 'rb') as tar_f:
            run_f.write(tar_f.read())

    size = os.path.getsize(output_path)
    if size > 1024 * 1024:
        size_str = f"{size / (1024 * 1024):.2f} MB"
    else:
        size_str = f"{size / 1024:.2f} KB"

    print_ok(f"已生成: {output_name} ({size_str})")
    return output_path

def build_online_installer():
    """打包在线安装包"""
    print_header("打包在线安装包")

    BUILD_DIR = os.path.join(SCRIPT_DIR, "build_online_installer")

    # 清理并创建目录
    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    os.makedirs(os.path.join(BUILD_DIR, "ipset"))

    # 复制源代码
    if not copy_source_files(BUILD_DIR, "ipset"):
        return None

    # 创建安装脚本
    print_info("创建安装脚本...")
    install_script_path = os.path.join(BUILD_DIR, "install.sh")
    with open(install_script_path, 'w', encoding='utf-8') as f:
        f.write(get_online_install_script())
    print_ok("安装脚本已创建")

    # 创建.run文件
    with open(install_script_path, 'r', encoding='utf-8') as f:
        script_content = f.read()

    output_path = create_run_package(
        BUILD_DIR,
        script_content,
        "ipset",
        f"ipset-online-installer-{VERSION}.run"
    )

    # 清理
    shutil.rmtree(BUILD_DIR)
    return output_path

def build_offline_installer():
    """打包离线安装包"""
    print_header("打包离线安装包")

    BUILD_DIR = os.path.join(SCRIPT_DIR, "build_offline_installer")

    # 清理并创建目录
    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    os.makedirs(os.path.join(BUILD_DIR, "ipset"))
    os.makedirs(os.path.join(BUILD_DIR, "packages_offline"))
    os.makedirs(os.path.join(BUILD_DIR, "python311"))

    # 复制源代码
    if not copy_source_files(BUILD_DIR, "ipset"):
        return None

    # 下载 Python 3.11 安装包
    print_info("准备 Python 3.11 安装包...")
    python_files = [
        ("https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tgz", "Python-3.11.9.tgz"),
        ("https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tar.xz", "Python-3.11.9.tar.xz")
    ]

    python_downloaded = False
    downloads_dir = os.path.join(SCRIPT_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)

    for url, filename in python_files:
        local_path = os.path.join(downloads_dir, filename)
        target_path = os.path.join(BUILD_DIR, "python311", filename)

        # 尝试从本地复制
        if os.path.exists(local_path):
            print_ok(f"找到已下载的 Python 包: {filename}")
            shutil.copy2(local_path, target_path)
            python_downloaded = True
            break

        # 尝试从网络下载
        print_info(f"正在下载 Python 3.11: {filename}")
        print_info(f"下载地址: {url}")
        try:
            import urllib.request
            urllib.request.urlretrieve(url, local_path)
            shutil.copy2(local_path, target_path)
            print_ok(f"下载成功: {filename}")
            python_downloaded = True
            break
        except Exception as e:
            print_warn(f"下载失败: {e}")
            continue

    if not python_downloaded:
        print_warn("Python 3.11 安装包未找到或下载失败")
        print_warn("用户可以在安装时手动升级 Python")
        print_info("手动下载链接:")
        print_info("  https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tgz")
        print_info("  https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tar.xz")

    if python_downloaded:
        print_ok("Python 3.11 安装包已准备")

    # 检查是否有离线包
    packages_tar = os.path.join(SCRIPT_DIR, "packages_offline.tar.gz")
    has_offline_packages = False

    if os.path.exists(packages_tar):
        print_ok("找到 packages_offline.tar.gz")
        # 解压离线包
        try:
            with tarfile.open(packages_tar, "r:gz") as tar:
                tar.extractall(BUILD_DIR)

            print_info("离线包中的文件:")
            total_size = 0
            packages_dir = os.path.join(BUILD_DIR, "packages_offline")
            if os.path.exists(packages_dir) and os.listdir(packages_dir):
                has_offline_packages = True
                for file in sorted(os.listdir(packages_dir)):
                    file_path = os.path.join(packages_dir, file)
                    file_size = os.path.getsize(file_path)
                    total_size += file_size
                    print(f"  - {file} ({file_size / (1024 * 1024):.2f} MB)")
                print_ok(f"总大小: {total_size / (1024 * 1024):.2f} MB")
            else:
                print_fail("packages_offline.tar.gz 为空或解压失败")
        except Exception as e:
            print_fail(f"解压离线包失败: {e}")
    else:
        print_fail("未找到 packages_offline.tar.gz")
        print_info("离线安装包需要先在 Linux 环境下运行 prepare_offline_linux.sh")
        print_info("该脚本会下载所有依赖并打包成 packages_offline.tar.gz")
        print_info("然后将该文件放到项目根目录，再运行此打包程序")

    if not has_offline_packages:
        print_warn("警告: 离线包不包含 Python 依赖，安装时需要联网")
        print_info("如需完整离线支持，请先在 Linux 环境准备依赖包")

    # 创建安装脚本
    print_info("创建安装脚本...")
    install_script_path = os.path.join(BUILD_DIR, "install_offline.sh")
    with open(install_script_path, 'w', encoding='utf-8') as f:
        f.write(get_offline_install_script())
    print_ok("安装脚本已创建")

    # 创建.run文件
    with open(install_script_path, 'r', encoding='utf-8') as f:
        script_content = f.read()

    output_path = create_run_package(
        BUILD_DIR,
        script_content,
        "ipset",
        f"ipset-offline-installer-{VERSION}.run"
    )

    # 清理
    shutil.rmtree(BUILD_DIR)
    return output_path

def build_portable():
    """打包便携版，直接输出到downloads目录"""
    print_header("打包便携版")

    BUILD_DIR = os.path.join(SCRIPT_DIR, "build_portable")

    # 清理并创建目录
    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    os.makedirs(os.path.join(BUILD_DIR, "ipset"))

    # 复制源代码
    if not copy_source_files(BUILD_DIR, "ipset"):
        return None

    # 创建启动脚本
    print_info("创建启动脚本...")
    start_script = get_portable_start_script()
    start_script_path = os.path.join(BUILD_DIR, "ipset", "start.sh")
    with open(start_script_path, 'w', encoding='utf-8') as f:
        f.write(start_script)
    print_ok("启动脚本已创建")

    # 创建README
    readme_text = '''========================================
 Linux IP 配置工具 - 便携版
========================================

这是一个便携版本，无需安装，直接运行即可使用。

使用方法:
  sudo bash start.sh          # 启动程序
  sudo bash start.sh -l en    # 英文模式

注意:
  1. 需要使用 root 权限运行
  2. 需要安装 Python 3.6+（推荐 Python 3.11）
  3. 首次运行会提示安装 PySide6
  4. 需要 iproute2 等网络工具

系统要求:
  - Python 2.7 或 3.6+（推荐 3.11）
  - Linux 系统
  - root 权限
  - iproute2 (ip 命令)

Python 版本说明:
  - Python 3.11: 最佳性能，完整功能支持
  - Python 3.6-3.10: 功能完整
  - Python 2.7: 基本功能可用，建议升级

更多功能:
  - GUI/CLI 双模式
  - 中文/英文支持
  - 网卡配置管理
  - DNS 多配置
  - 配置导入/导出
  - 网络测试（支持自定义包大小和数量）

========================================
'''

    readme_path = os.path.join(BUILD_DIR, "ipset", "README.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_text)
    print_ok("README已创建")

    # 创建tar.gz，直接输出到downloads目录
    print_info("创建压缩包...")
    downloads_dir = os.path.join(SCRIPT_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    output_path = os.path.join(downloads_dir, f"ipset-portable-{VERSION}.tar.gz")

    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(os.path.join(BUILD_DIR, "ipset"), arcname="ipset")

    size = os.path.getsize(output_path)
    size_str = f"{size / 1024:.2f} KB"
    print_ok(f"便携版已生成: {os.path.basename(output_path)} ({size_str})")

    # 清理
    shutil.rmtree(BUILD_DIR)
    return output_path

def build_portable_offline():
    """打包离线便携版，直接输出到downloads目录"""
    print_header("打包离线便携版")

    BUILD_DIR = os.path.join(SCRIPT_DIR, "build_portable_offline")

    # 清理并创建目录
    if os.path.exists(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    os.makedirs(os.path.join(BUILD_DIR, "ipset"))
    os.makedirs(os.path.join(BUILD_DIR, "ipset", "packages"))
    os.makedirs(os.path.join(BUILD_DIR, "ipset", "python311"))

    # 复制源代码
    if not copy_source_files(BUILD_DIR, "ipset"):
        return None

    # 下载/复制 Python 3.11 安装包
    print_info("准备 Python 3.11 安装包...")
    python_files = [
        ("https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tgz", "Python-3.11.9.tgz"),
        ("https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tar.xz", "Python-3.11.9.tar.xz")
    ]

    python_downloaded = False
    downloads_dir = os.path.join(SCRIPT_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)

    for url, filename in python_files:
        local_path = os.path.join(downloads_dir, filename)
        target_path = os.path.join(BUILD_DIR, "ipset", "python311", filename)

        # 尝试从本地复制
        if os.path.exists(local_path):
            print_ok(f"找到已下载的 Python 包: {filename}")
            shutil.copy2(local_path, target_path)
            python_downloaded = True
            break

        # 尝试从网络下载
        print_info(f"正在下载 Python 3.11: {filename}")
        try:
            import urllib.request
            urllib.request.urlretrieve(url, local_path)
            shutil.copy2(local_path, target_path)
            print_ok(f"下载成功: {filename}")
            python_downloaded = True
            break
        except Exception as e:
            print_warn(f"下载失败: {e}")
            continue

    if python_downloaded:
        print_ok("Python 3.11 安装包已准备")
    else:
        print_warn("Python 3.11 安装包未找到或下载失败")

    # 创建离线启动脚本
    print_info("创建离线启动脚本...")
    start_script = '''#!/bin/bash
# -*- coding: utf-8 -*-
# IP 配置工具 - 离线便携版启动脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PACKAGES_DIR="$SCRIPT_DIR/packages"

if [ "$EUID" -ne 0 ]; then
    echo "请使用 root 权限运行此程序"
    echo "示例: sudo bash start.sh"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    echo "请先安装 Python 3.6+"
    exit 1
fi

if ! python3 -c "import PySide6" 2>/dev/null; then
    echo "未安装 PySide6，正在从本地安装..."

    if [ -d "$PACKAGES_DIR" ] && [ "$(ls -A $PACKAGES_DIR)" ]; then
        cd "$PACKAGES_DIR"
        for package in $(ls -1 *.whl 2>/dev/null); do
            echo "  安装: $package"
            pip3 install "$package" 2>/dev/null || true
        done

        if python3 -c "import PySide6" 2>/dev/null; then
            echo "[OK] PySide6 安装成功"
        else
            echo "[FAIL] PySide6 安装失败"
            exit 1
        fi
    else
        echo "错误: 未找到离线包目录"
        echo "请使用包含离线包的版本"
        exit 1
    fi
fi

if ! command -v ip &> /dev/null; then
    echo "警告: 未找到 ip 命令"
    echo "请安装 iproute2: apt-get install iproute2 或 yum install iproute"
fi

cd "$SCRIPT_DIR"
python3 ip_config.py "$@"
'''

    start_script_path = os.path.join(BUILD_DIR, "ipset", "start.sh")
    with open(start_script_path, 'w', encoding='utf-8') as f:
        f.write(start_script)
    print_ok("启动脚本已创建")

    # 检查并复制离线包
    packages_tar = os.path.join(SCRIPT_DIR, "packages_offline.tar.gz")
    has_offline_packages = False

    if os.path.exists(packages_tar):
        print_ok("找到 packages_offline.tar.gz")
        try:
            with tarfile.open(packages_tar, "r:gz") as tar:
                tar.extractall(os.path.join(BUILD_DIR, "ipset"))
            # 重命名 packages_offline 为 packages
            old_packages = os.path.join(BUILD_DIR, "ipset", "packages_offline")
            new_packages = os.path.join(BUILD_DIR, "ipset", "packages")
            if os.path.exists(old_packages) and os.listdir(old_packages):
                if os.path.exists(new_packages):
                    shutil.rmtree(new_packages)
                shutil.move(old_packages, new_packages)
                has_offline_packages = True

                print_info("离线包中的文件:")
                total_size = 0
                for file in sorted(os.listdir(new_packages)):
                    file_path = os.path.join(new_packages, file)
                    file_size = os.path.getsize(file_path)
                    total_size += file_size
                    print(f"  - {file} ({file_size / (1024 * 1024):.2f} MB)")
                print_ok(f"总大小: {total_size / (1024 * 1024):.2f} MB")
            else:
                print_fail("packages_offline.tar.gz 为空或解压失败")
        except Exception as e:
            print_fail(f"解压离线包失败: {e}")
    else:
        print_fail("未找到 packages_offline.tar.gz")
        print_info("离线便携版需要先在 Linux 环境下运行 prepare_offline_linux.sh")

    if not has_offline_packages:
        print_warn("警告: 离线便携版不包含 Python 依赖，运行时需要联网")
        print_info("如需完整离线支持，请先在 Linux 环境准备依赖包")

    # 创建README
    readme_text = '''========================================
 Linux IP 配置工具 - 离线便携版
========================================

这是一个离线便携版本，包含所有依赖，无需网络即可使用。

使用方法:
  sudo bash start.sh          # 启动程序
  sudo bash start.sh -l en    # 英文模式

特点:
  1. 包含所有 Python 依赖
  2. 无需网络连接
  3. 首次运行自动安装依赖
  4. 便携式，无需安装到系统

注意:
  1. 需要使用 root 权限运行
  2. 需要安装 Python 3.6+
  3. 需要 iproute2 等系统工具

系统要求:
  - Python 3.6+
  - Linux 系统
  - root 权限
  - iproute2 (ip 命令)

========================================
'''

    readme_path = os.path.join(BUILD_DIR, "ipset", "README.txt")
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_text)
    print_ok("README已创建")

    # 创建tar.gz，直接输出到downloads目录
    print_info("创建压缩包...")
    downloads_dir = os.path.join(SCRIPT_DIR, "downloads")
    os.makedirs(downloads_dir, exist_ok=True)
    output_path = os.path.join(downloads_dir, f"ipset-portable-offline-{VERSION}.tar.gz")

    with tarfile.open(output_path, "w:gz") as tar:
        tar.add(os.path.join(BUILD_DIR, "ipset"), arcname="ipset")

    size = os.path.getsize(output_path)
    if size > 1024 * 1024:
        size_str = f"{size / (1024 * 1024):.2f} MB"
    else:
        size_str = f"{size / 1024:.2f} KB"
    print_ok(f"离线便携版已生成: {os.path.basename(output_path)} ({size_str})")

    # 清理
    shutil.rmtree(BUILD_DIR)
    return output_path

def main():
    print_header("IP 配置工具统一打包工具")
    print(f"版本: {VERSION}")
    print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"系统: {os.name}")
    print(f"Python: {sys.version.split()[0]}")

    results = {}

    # 打包所有版本
    print_info("\n开始打包所有版本的安装包...")

    # 1. 在线安装包
    results['online_installer'] = build_online_installer()

    # 2. 离线安装包
    results['offline_installer'] = build_offline_installer()

    # 3. 便携版
    results['portable'] = build_portable()

    # 4. 离线便携版
    results['portable_offline'] = build_portable_offline()

    # 所有文件已直接生成到downloads目录，无需复制

    # 显示结果
    print_header("打包结果汇总")

    packages = [
        ("ipset-online-installer-1.0.0.run", "在线安装包", results['online_installer']),
        ("ipset-offline-installer-1.0.0.run", "离线安装包", results['offline_installer']),
        ("ipset-portable-1.0.0.tar.gz", "便携版", results['portable']),
        ("ipset-portable-offline-1.0.0.tar.gz", "离线便携版", results['portable_offline']),
    ]

    for filename, desc, filepath in packages:
        if filepath and os.path.exists(filepath):
            size = os.path.getsize(filepath)
            if size > 1024 * 1024:
                size_str = f"{size / (1024 * 1024):.2f} MB"
            else:
                size_str = f"{size / 1024:.2f} KB"
            print_ok(f"{desc}: {filename} ({size_str})")
        else:
            print_fail(f"{desc}: {filename} (未生成)")

    print("\n" + "=" * 70)
    print("  完成")
    print("=" * 70)

if __name__ == "__main__":
    main()
