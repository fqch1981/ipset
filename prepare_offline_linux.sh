#!/bin/bash
# -*- coding: utf-8 -*-
#
# 程序名称: ip_config
# 作者: 冯启昌(rnin)
# 电子邮箱: fqch1981@163.com
# 本程序使用《GNU通用公共许可证（GPL）》
#
# Linux 下准备离线包脚本
# 在有网络的 Linux 机器上运行此脚本，下载所有依赖


set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PACKAGES_DIR="$SCRIPT_DIR/packages_offline"
PYTHON311_DIR="$SCRIPT_DIR/downloads"

echo "========================================="
echo "  准备离线安装包"
echo "========================================="
echo ""

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "[FAIL] 未找到 python3，请先安装 Python 3.6+"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
echo "[OK] Python 版本: $PYTHON_VERSION"

# 检查 pip3
if ! command -v pip3 &> /dev/null; then
    echo "[FAIL] 未找到 pip3，请先安装"
    echo "  Ubuntu/Debian: apt-get install python3-pip"
    echo "  CentOS/RHEL: yum install python3-pip"
    exit 1
fi

# 清理旧目录
if [ -d "$PACKAGES_DIR" ]; then
    echo "[INFO] 清理旧的 packages_offline 目录..."
    rm -rf "$PACKAGES_DIR"
fi

# 创建包目录
mkdir -p "$PACKAGES_DIR"
mkdir -p "$PYTHON311_DIR"

# 下载 Python 3.11 安装包
echo ""
echo "[INFO] 正在下载 Python 3.11 安装包..."
PYTHON311_URL="https://www.python.org/ftp/python/3.11.9/Python-3.11.9.tgz"
PYTHON311_FILE="$PYTHON311_DIR/Python-3.11.9.tgz"

if [ ! -f "$PYTHON311_FILE" ]; then
    echo "  下载: Python-3.11.9.tgz (约 25 MB)"
    if wget -O "$PYTHON311_FILE" "$PYTHON311_URL" 2>&1; then
        echo "[OK] Python 3.11 下载成功"
    else
        echo "[WARN] Python 3.11 下载失败，将使用 curl 尝试..."
        if curl -L -o "$PYTHON311_FILE" "$PYTHON311_URL" 2>&1; then
            echo "[OK] Python 3.11 下载成功"
        else
            echo "[WARN] Python 3.11 自动下载失败"
            echo "  您可以稍后手动下载: $PYTHON311_URL"
            echo "  保存到: $PYTHON311_FILE"
            rm -f "$PYTHON311_FILE"
        fi
    fi
else
    echo "[OK] Python 3.11 文件已存在，跳过下载"
fi

# 显示 Python 3.11 文件信息
if [ -f "$PYTHON311_FILE" ]; then
    python_size=$(stat -c%s "$PYTHON311_FILE" 2>/dev/null)
    python_mb=$(echo "scale=2; $python_size / 1024 / 1024" | bc 2>/dev/null || echo "N/A")
    echo "[INFO] Python 3.11 安装包: $python_mb MB"
fi

# 下载 PySide6 及其依赖
echo ""
echo "[INFO] 正在下载 PySide6 及其依赖..."
echo "  这可能需要几分钟时间，取决于网络速度..."

if pip3 download PySide6 -d "$PACKAGES_DIR" 2>&1 | tee /tmp/pip_download.log; then
    echo ""
    echo "[OK] PySide6 下载成功"
else
    echo ""
    echo "[FAIL] PySide6 下载失败，请检查网络连接"
    echo "  查看详细日志: /tmp/pip_download.log"
    exit 1
fi

echo ""
echo "========================================="
echo "  下载完成"
echo "========================================="

# 检查下载的文件
if [ ! "$(ls -A $PACKAGES_DIR)" ]; then
    echo "[FAIL] packages_offline 目录为空"
    exit 1
fi

# 列出下载的包
echo ""
echo "[INFO] 下载的包:"
echo "----------------------------------------"
total_size=0
file_count=0
for file in "$PACKAGES_DIR"/*.whl; do
    if [ -f "$file" ]; then
        file_size=$(stat -f%z "$file" 2>/dev/null || stat -c%s "$file" 2>/dev/null)
        size_mb=$(echo "scale=2; $file_size / 1024 / 1024" | bc 2>/dev/null || echo "N/A")
        total_size=$((total_size + file_size))
        file_count=$((file_count + 1))
        filename=$(basename "$file")
        printf "  %-40s %10s MB\n" "$filename" "$size_mb"
    fi
done
echo "----------------------------------------"

if [ $total_size -gt 0 ]; then
    total_mb=$(echo "scale=2; $total_size / 1024 / 1024" | bc 2>/dev/null || echo "N/A")
    echo "  总计: $file_count 个文件, $total_mb MB"
fi

# 删除旧的压缩包
if [ -f "$SCRIPT_DIR/packages_offline.tar.gz" ]; then
    echo ""
    echo "[INFO] 删除旧的 packages_offline.tar.gz..."
    rm -f "$SCRIPT_DIR/packages_offline.tar.gz"
fi

# 打包
echo ""
echo "[INFO] 正在打包..."
cd "$SCRIPT_DIR"
if tar czf packages_offline.tar.gz packages_offline; then
    echo "[OK] 打包成功"
else
    echo "[FAIL] 打包失败"
    exit 1
fi

# 显示压缩包大小
if [ -f "$SCRIPT_DIR/packages_offline.tar.gz" ]; then
    tar_size=$(stat -f%z "$SCRIPT_DIR/packages_offline.tar.gz" 2>/dev/null || stat -c%s "$SCRIPT_DIR/packages_offline.tar.gz" 2>/dev/null)
    tar_mb=$(echo "scale=2; $tar_size / 1024 / 1024" | bc 2>/dev/null || echo "N/A")
    echo ""
    echo "[OK] 离线包已生成: packages_offline.tar.gz ($tar_mb MB)"
else
    echo "[FAIL] 压缩包未生成"
    exit 1
fi

echo ""
echo "========================================="
echo "  操作完成"
echo "========================================="
echo ""
echo "接下来的步骤:"
echo "  1. 将以下文件复制到 Windows 环境:"
echo "     - packages_offline.tar.gz"
if [ -f "$PYTHON311_FILE" ]; then
    echo "     - downloads/Python-3.11.9.tgz"
fi
echo ""
echo "  2. 放到项目根目录: c:\\Users\\fqch1\\Desktop\\IPset\\"
echo "  3. 运行 Windows 打包脚本: python unified_builder.py"
echo ""
echo "提示:"
echo "  - packages_offline.tar.gz 包含 PySide6 及其依赖"
echo "  - Python-3.11.9.tgz 可用于在目标机器上安装 Python 3.11"
echo "  - 这些文件可以在多个 Linux 发行版间通用"
echo ""
