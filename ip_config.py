#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
程序名称: ip_config
作者: 冯启昌(rnin)
电子邮箱: fqch1981@163.com
本程序使用《GNU通用公共许可证（GPL）》

Linux IP 配置工具 - 主程序入口
兼容 Python 2.7 和 Python 3.x
"""

from __future__ import print_function
import os
import sys
try:
    import shutil
except ImportError:
    # Python 2.7 fallback
    import shutil

# ==================== 网络连接检测 ====================
def check_internet_connection():
    """检测是否有网络连接"""
    if sys.platform == "win32":
        return True  # Windows 环境假设有网络，主要用于开发
    
    try:
        import socket
        # 尝试连接公共 DNS 服务器
        socket.setdefaulttimeout(3)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return True
    except:
        return False

# ==================== Python 版本检查 ====================
def check_python_version():
    """检查 Python 版本并提示升级"""
    has_internet = check_internet_connection()
    
    # 检查 Python 版本是否低于 2.7
    if sys.version_info < (2, 7):
        print("=" * 70)
        print("  错误：Python 版本过低")
        print("=" * 70)
        print("当前 Python 版本: %s.%s.%s" % (sys.version_info[0], sys.version_info[1], sys.version_info[2]))
        print("本程序最低要求 Python 2.7 或更高版本")
        print("")
        
        if not has_internet:
            print("当前系统没有连接互联网，无法在线升级 Python")
            print("建议:")
            print("  1. 使用离线安装包（包含 Python 3.11）")
            print("  2. 使用系统包管理器安装 Python 2.7 或 3.x")
            print("")
            print("=" * 70)
            print("  安装程序已终止")
            print("=" * 70)
            sys.exit(1)
        else:
            print("如何升级：")
            print("  CentOS/RHEL:  sudo yum install python2.7 或 python3")
            print("  Ubuntu/Debian: sudo apt install python2.7 或 python3")
            print("")
            print("=" * 70)
            try:
                input_str = input("按回车键退出...")
                sys.exit(1)
            except (EOFError, KeyboardInterrupt):
                print("\n已退出")
                sys.exit(1)
    
    # Python 2.7 版本提示
    elif sys.version_info < (3, 0):
        print("=" * 70)
        print("  警告：检测到 Python 2.7 版本")
        print("=" * 70)
        print("本程序支持 Python 2.7，但强烈建议升级到 Python 3.11")
        print("")
        
        if has_internet:
            print("Python 3.11 的优势：")
            print("  - 更快的执行速度（比 2.7 快 2-3 倍）")
            print("  - 更好的错误提示")
            print("  - 更完善的标准库")
            print("  - 长期支持和安全更新")
            print("")
            print("如何升级：")
            print("  CentOS/RHEL:  sudo yum install python3.11")
            print("  Ubuntu/Debian: sudo apt install python3.11")
            print("")
            try:
                input_str = input("是否继续使用 Python 2.7 运行? (y/n): ")
                if input_str.lower() != 'y':
                    print("已退出")
                    sys.exit(0)
            except (EOFError, KeyboardInterrupt):
                print("\n已退出")
                sys.exit(0)
        else:
            print("当前系统没有连接互联网，无法在线下载 Python 3.11")
            print("建议使用离线安装包（包含 Python 3.11 安装文件）")
            print("")
            try:
                input_str = input("是否继续使用 Python 2.7 运行? (y/n): ")
                if input_str.lower() != 'y':
                    print("已退出")
                    sys.exit(0)
            except (EOFError, KeyboardInterrupt):
                print("\n已退出")
                sys.exit(0)
    # Python 3.x 版本提示
    elif sys.version_info < (3, 11) and has_internet:
        print("提示：当前 Python 版本为 %s.%s，建议升级到 Python 3.11" % (sys.version_info[0], sys.version_info[1]))
    
    return True


# ==================== 多语言 ====================
def get_lang_from_args():
    """从命令行参数获取语言设置"""
    for i, arg in enumerate(sys.argv):
        if arg in ["-l", "--lang"] and i + 1 < len(sys.argv):
            lang = sys.argv[i + 1].lower()
            if lang in ["en", "en_us"]:
                return "en"
            elif lang in ["zh", "zh_cn"]:
                return "zh_CN"
    return None

LANG = get_lang_from_args() or ("zh_CN" if os.environ.get("LANG", "").startswith("zh") else "zh_CN")

TEXT = {
    "zh_CN": {
        "title": "Linux 智能IP配置工具",
        "root_required": "请使用 root 权限运行！示例：sudo python3 ip_config.py",
        "desktop_detected": "检测到桌面环境，启动图形界面",
        "cli_mode": "无桌面环境，启动命令行界面",
        "iface": "网卡",
        "current_ip": "当前配置",
        "dhcp": "DHCP自动获取",
        "ip_addr": "IP地址",
        "netmask": "子网掩码",
        "gateway": "网关",
        "dns": "DNS",
        "permanent": "永久保存",
        "apply": "应用配置",
        "success": "配置成功！",
        "fail": "配置失败，请检查参数",
        "input_error": "输入错误",
        "log_saved": "配置日志已保存：",
        "export": "导出配置",
        "import": "导入配置",
        "ping": "Ping测试",
        "export_success": "导出成功：",
        "import_success": "导入成功",
        "import_fail": "导入失败",
        "pinging": "正在Ping：",
        "ping_ok": "连通正常",
        "ping_fail": "连通失败",
        "net_check": "网络检测",
        "checking": "正在检测网络...",
        "uninstall": "卸载程序",
        "confirm_uninstall": "确认卸载? (输入 'yes' 确认): ",
        "cancel_uninstall": "取消卸载",
        "uninstall_complete": "卸载完成！"
    },
    "en": {
        "title": "Linux IP Config Tool",
        "root_required": "Run as root! Example: sudo python3 ip_config.py",
        "desktop_detected": "Desktop detected, launching GUI...",
        "cli_mode": "No desktop, running CLI mode...",
        "iface": "Interface",
        "current_ip": "Current Config",
        "dhcp": "DHCP",
        "ip_addr": "IP Address",
        "netmask": "Subnet Mask",
        "gateway": "Gateway",
        "dns": "DNS",
        "permanent": "Permanent",
        "apply": "Apply",
        "success": "Config Success!",
        "fail": "Config Failed!",
        "input_error": "Input Error",
        "log_saved": "Log saved to:",
        "export": "Export Config",
        "import": "Import Config",
        "ping": "Ping Test",
        "export_success": "Exported to:",
        "import_success": "Import Success",
        "import_fail": "Import Fail",
        "pinging": "Pinging:",
        "ping_ok": "Ping OK",
        "ping_fail": "Ping Fail",
        "net_check": "Network Check",
        "checking": "Checking network...",
        "uninstall": "Uninstall",
        "confirm_uninstall": "Confirm uninstall? (Type 'yes' to confirm): ",
        "cancel_uninstall": "Cancel uninstall",
        "uninstall_complete": "Uninstall complete!"
    }
}
T = TEXT[LANG]


# ==================== 桌面环境检测 ====================
def has_desktop():
    """检测是否有桌面环境"""
    if sys.platform == "win32":
        return True
    if os.environ.get("DISPLAY"):
        return True
    for p in ["/usr/bin/gnome-session", "/usr/bin/startdde", "/usr/bin/mate-session"]:
        if os.path.exists(p):
            return True
    return False


# ==================== CLI 界面 ====================
def cli():
    """命令行界面"""
    from network_config import NetworkConfig, ConfigManager

    os.system("clear")
    print("===== " + T["title"] + " =====")
    print("")
    print("作者：冯启昌(rnin) 15006353849(微信)")
    print("Python 版本: {}.{}.{}".format(sys.version_info[0], sys.version_info[1], sys.version_info[2]))
    print("")
    network = NetworkConfig()
    manager = ConfigManager()

    ifaces = network.get_interfaces()
    if not ifaces:
        print(T["input_error"])
        return

    for i, dev in enumerate(ifaces):
        info = network.get_interface_info(dev)
        print("{}. {}".format(i+1, dev))
        print("   {}: {}".format(T['ip_addr'], info['ip']))
        print("   {}: {}".format(T['netmask'], info['netmask']))
        print("   {}: {}".format(T['gateway'], info['gateway']))
        print("   DNS: {}".format(', '.join(info['dns']) if info['dns'] else '–'))
        print()

    try:
        idx = int(input("\n{} >> ".format(T['iface']))) - 1
        iface = ifaces[idx]
    except:
        print(T["input_error"])
        return

    while True:
        print("\n1. " + T["ip_addr"])
        print("2. " + T["export"])
        print("3. " + T["import"])
        print("4. " + T["ping"])
        print("5. " + T["net_check"])
        print("9. " + T["uninstall"])
        print("0. Exit")
        c = input(">> ").strip()

        if c == "1":
            dhcp = input("{} (y/n): ".format(T['dhcp'])).lower() == "y"
            ips, gw, dns, netmask = None, None, [], None
            if not dhcp:
                ip_str = input("{}: ".format(T['ip_addr'])).strip()
                netmask = input("{} (如 255.255.255.0): ".format(T['netmask'])).strip() or "255.255.255.0"
                ips = [ip_str]
                gw = input("{}: ".format(T['gateway'])).strip() or None
                dns = [x.strip() for x in input("{}: ".format(T['dns'])).split(",") if x.strip()]
            perm = input("{} (y/n): ".format(T['permanent'])).lower() == "y"
            ok = network.config_perm(iface, ips, gw, dns, netmask) if perm else network.config_temp(iface, ips, gw, dns, netmask)
            manager.save_log(iface, str({"dhcp": dhcp, "ips": ips, "gateway": gw, "dns": dns, "netmask": netmask}))
            print(T["success"] if ok else T["fail"])

        elif c == "2":
            fn = manager.export_config(iface, False, [], "", [])
            print(T["export_success"], fn)

        elif c == "3":
            fn = input("Config file path: ").strip()
            cfg = manager.import_config(fn)
            if cfg:
                print(T["import_success"])
            else:
                print(T["import_fail"])

        elif c == "4":
            host = input("Ping host: ") or "www.baidu.com"
            try:
                count = int(input("包个数 (默认32): ") or "32")
            except ValueError:
                count = 32
            try:
                size = int(input("包大小/字节 (默认32): ") or "32")
            except ValueError:
                size = 32

            print("\n" + "=" * 60)
            print("正在 Ping {}...".format(host))
            print("包大小: {} 字节, 包个数: {} 个".format(size, count))
            print("=" * 60)
            print("测试中，请稍候...\n")

            result = network.ping_test(host, count=count, size=size)

            print("\n" + "=" * 60)
            if result["success"]:
                print("✓ Ping 测试成功")
                print("=" * 60)
                print("目标主机: {}".format(result['host']))
                print("包大小: {} 字节".format(result['size']))
                print("发送包数: {}".format(result['transmitted']))
                print("接收包数: {}".format(result['received']))
                print("丢失包数: {}".format(result['lost']))
                print("丢包率: {}%".format(result['loss_rate']))
                print("最小延迟: {} ms".format(result['min_time']))
                print("最大延迟: {} ms".format(result['max_time']))
                print("平均延迟: {} ms".format(result['avg_time']))

                if result['received'] == result['transmitted']:
                    print("\n网络连接良好！")
                elif result['loss_rate'] < 20:
                    print("\n网络连接正常，有少量丢包。")
                else:
                    print("\n网络连接不稳定，丢包率较高！")

                if result.get("details"):
                    print("\n详细信息:")
                    print(result['details'])
            else:
                print("✗ Ping 测试失败")
                print("=" * 60)
                print("目标主机: {}".format(result['host']))
                print("无法连接到目标主机")

                if result.get("details"):
                    print("\n错误信息:")
                    print(result['details'])
            print("=" * 60 + "\n")

        elif c == "5":
            print(T["checking"])
            info = network.check_network()
            print(info)

        elif c == "9":
            uninstall_program()

        elif c == "0":
            break


# ==================== 卸载功能 ====================
def uninstall_program():
    """卸载程序"""
    import subprocess
    
    print("\n" + "=" * 70)
    print("  卸载程序")
    print("=" * 70)
    
    # 检查是否为 root 用户
    if sys.platform != "win32":
        try:
            if os.getuid() != 0:
                print("错误：需要 root 权限才能卸载程序")
                print("请使用: sudo python3 ip_config.py")
                return
        except AttributeError:
            pass
    
    INSTALL_DIR = "/opt/ipset"
    SERVICE_FILE = "/etc/systemd/system/ipset-gui.service"
    DESKTOP_FILE = "/usr/share/applications/IP_config.desktop"
    BIN_FILE = "/usr/local/bin/IP_config"
    BIN_LINK = "/usr/local/bin/ipset"
    
    # 检查程序是否已安装
    if not os.path.exists(INSTALL_DIR):
        print("程序未安装或已被卸载")
        return
    
    print("\n以下文件和目录将被删除：")
    print("  1. 程序目录: " + INSTALL_DIR)
    print("  2. 配置目录: /etc/ip_config")
    print("  3. 日志目录: /var/log/ip_config")
    print("  4. 服务文件: " + SERVICE_FILE)
    print("  5. 桌面启动器: " + DESKTOP_FILE)
    print("  6. 命令行工具: " + BIN_FILE)
    print("  7. 命令行链接: " + BIN_LINK)
    
    # 检查是否有其他进程正在使用
    print("\n正在检查是否有其他程序正在使用...")
    try:
        # 检查是否有进程在运行
        result = subprocess.Popen(["pgrep", "-f", "ip_config.py"], 
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err = result.communicate()
        if sys.version_info[0] >= 3 and isinstance(out, bytes):
            out = out.decode('utf-8')
        
        if out.strip():
            print("警告：检测到以下进程正在运行 ip_config.py：")
            print(out.strip())
            print("\n这些进程将在卸载后被终止")
    except:
        pass
    
    # 检查桌面快捷方式
    desktop_shortcuts = []
    try:
        for user_home in os.listdir("/home"):
            desktop_path = os.path.join("/home", user_home, "Desktop", "IP_config.desktop")
            if os.path.exists(desktop_path):
                desktop_shortcuts.append(desktop_path)
        
        if desktop_shortcuts:
            print("\n以下桌面快捷方式将被删除：")
            for ds in desktop_shortcuts:
                print("  " + ds)
    except:
        pass
    
    print("\n" + "=" * 70)
    try:
        confirm = input(T["confirm_uninstall"]).strip()
        if confirm.lower() != 'yes':
            print(T["cancel_uninstall"])
            return
    except (EOFError, KeyboardInterrupt):
        print("\n" + T["cancel_uninstall"])
        return
    
    print("\n开始卸载...")
    
    # 停止并禁用服务
    if os.path.exists(SERVICE_FILE):
        try:
            subprocess.call(["systemctl", "stop", "ipset-gui.service"], 
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.call(["systemctl", "disable", "ipset-gui.service"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            subprocess.call(["systemctl", "daemon-reload"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print("已停止并禁用服务")
        except:
            pass
        
        try:
            os.remove(SERVICE_FILE)
            print("已删除服务文件")
        except:
            pass
    
    # 终止相关进程
    try:
        subprocess.call(["pkill", "-f", "ip_config.py"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print("已终止相关进程")
    except:
        pass
    
    # 删除桌面启动器
    if os.path.exists(DESKTOP_FILE):
        try:
            os.remove(DESKTOP_FILE)
            print("已删除桌面启动器")
        except:
            pass
    
    # 删除桌面快捷方式
    for ds in desktop_shortcuts:
        try:
            os.remove(ds)
            print("已删除桌面快捷方式: " + ds)
        except:
            pass
    
    # 删除命令行工具
    if os.path.exists(BIN_FILE):
        try:
            os.remove(BIN_FILE)
            print("已删除命令行工具")
        except:
            pass
    
    if os.path.exists(BIN_LINK):
        try:
            os.remove(BIN_LINK)
            print("已删除命令行链接")
        except:
            pass
    
    # 删除程序目录
    if os.path.exists(INSTALL_DIR):
        try:
            shutil.rmtree(INSTALL_DIR)
            print("已删除程序目录")
        except:
            print("警告：无法删除程序目录，请手动删除: " + INSTALL_DIR)
    
    # 删除配置目录
    if os.path.exists("/etc/ip_config"):
        try:
            shutil.rmtree("/etc/ip_config")
            print("已删除配置目录")
        except:
            print("警告：无法删除配置目录，请手动删除: /etc/ip_config")
    
    # 删除日志目录
    if os.path.exists("/var/log/ip_config"):
        try:
            shutil.rmtree("/var/log/ip_config")
            print("已删除日志目录")
        except:
            print("警告：无法删除日志目录，请手动删除: /var/log/ip_config")
    
    print("\n" + "=" * 70)
    print("  " + T["uninstall_complete"])
    print("=" * 70)
    print("\n注意：Python 解释器未被卸载")
    print("如需完全清理，请手动卸载 Python（仅当没有其他程序使用时）")
    print("=" * 70 + "\n")


# ==================== GUI 界面 ====================
def gui():
    """图形界面"""
    try:
        from window.gui_window import GUIWindow
        from PySide6.QtWidgets import QApplication
    except ImportError as e:
        print(f"导入错误: {e}")
        print("正在尝试单独导入 PySide6...")
        try:
            import PySide6
            print(f"PySide6 版本: {PySide6.__version__}")
            print(f"PySide6 路径: {PySide6.__file__}")
        except ImportError:
            print("PySide6 未安装，请运行: pip install PySide6")
        try:
            from window import gui_window
            print(f"gui_window 模块路径: {gui_window.__file__}")
        except ImportError as e2:
            print(f"无法导入 gui_window: {e2}")
        print("Switching to CLI mode...")
        cli()
        return
    except Exception as e:
        print(f"GUI 启动错误: {e}")
        import traceback
        traceback.print_exc()
        print("Switching to CLI mode...")
        cli()
        return

    app = QApplication(sys.argv)
    window = GUIWindow(T)
    window.show()
    sys.exit(app.exec())


# ==================== 入口 ====================
if __name__ == "__main__":
    # 检查 Python 版本
    check_python_version()

    # 显示语言选项提示
    if "-h" in sys.argv or "--help" in sys.argv:
        print("Usage: sudo python ip_config.py [-l|--lang en|zh]")
        print("  -l, --lang en  Use English")
        print("  -l, --lang zh  Use Chinese (default)")
        sys.exit(0)

    # Windows 下跳过 root 检查
    if sys.platform != "win32":
        try:
            if os.getuid() != 0:
                print(T["root_required"])
                sys.exit(1)
        except AttributeError:
            # Windows 下 os.getuid() 不存在
            pass

    if has_desktop():
        print(T["desktop_detected"])
        gui()
    else:
        print(T["cli_mode"])
        cli()
