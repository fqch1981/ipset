#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
程序名称: ip_config
作者: 冯启昌(rnin)
电子邮箱: fqch1981@163.com
本程序使用《GNU通用公共许可证（GPL）》

网络配置核心业务逻辑类
兼容 Python 2.7 和 Python 3.x
"""

from __future__ import print_function
import os
import sys
import subprocess
try:
    from datetime import datetime
except ImportError:
    import datetime


class NetworkConfig:
    """网络配置管理类"""

    def __init__(self):
        self.os_type = self._get_os_type()

    def _get_os_type(self):
        """获取操作系统类型"""
        if sys.platform == "win32":
            return "windows"
        try:
            with open("/etc/os-release") as f:
                c = f.read().lower()
            if "centos" in c or "rhel" in c:
                return "centos"
            elif "ubuntu" in c or "debian" in c:
                return "ubuntu"
            elif "kylin" in c:
                return "kylin"
            elif "uniontech" in c or "uos" in c:
                return "uos"
        except:
            pass
        return "unknown"

    def get_interfaces(self):
        """获取所有网卡列表"""
        ifaces = []
        if self.os_type == "windows":
            # Windows 下返回模拟数据
            ifaces = ["Ethernet", "Wi-Fi"]
        else:
            try:
                out = subprocess.check_output(["ip", "link"], stderr=subprocess.PIPE)
                if sys.version_info[0] >= 3:
                    out = out.decode('utf-8')
                for line in out.splitlines():
                    if ":" in line and "LOOPBACK" not in line:
                        dev = line.split(":")[1].strip()
                        if dev != "lo":
                            ifaces.append(dev)
            except:
                pass
        return sorted(ifaces)

    def get_interface_info(self, iface):
        """获取网卡完整配置信息"""
        info = {
            "ip": "–",
            "netmask": "–",
            "gateway": "–",
            "dns": [],
            "dhcp": False
        }
        if self.os_type == "windows":
            # Windows 下返回模拟数据
            return {
                "ip": "192.168.1.100",
                "netmask": "255.255.255.0",
                "gateway": "192.168.1.1",
                "dns": ["114.114.114.114"],
                "dhcp": True
            }

        try:
            # 获取IP和子网掩码
            out = subprocess.check_output(["ip", "addr", "show", iface], stderr=subprocess.PIPE)
            if sys.version_info[0] >= 3:
                out = out.decode('utf-8')
            for line in out.splitlines():
                if "inet " in line and "127.0.0.1" not in line:
                    parts = line.strip().split()
                    if len(parts) >= 2:
                        ip_info = parts[1]
                        info["ip"] = ip_info.split("/")[0]
                        prefix = int(ip_info.split("/")[1]) if "/" in ip_info else 24
                        info["netmask"] = self._prefix_to_mask(prefix)
            # 获取网关
            out = subprocess.check_output(["ip", "route", "show", "dev", iface], stderr=subprocess.PIPE)
            if sys.version_info[0] >= 3:
                out = out.decode('utf-8')
            for line in out.splitlines():
                if "default" in line:
                    parts = line.strip().split()
                    for i, p in enumerate(parts):
                        if p == "via" and i + 1 < len(parts):
                            info["gateway"] = parts[i + 1]
                            break
            # 获取DNS
            try:
                with open("/etc/resolv.conf", "r") as f:
                    for line in f:
                        if line.startswith("nameserver"):
                            dns = line.strip().split()[1]
                            if dns not in info["dns"]:
                                info["dns"].append(dns)
            except:
                pass
        except:
            pass
        return info

    def _prefix_to_mask(self, prefix):
        """将前缀位数转换为子网掩码"""
        mask_map = {
            8: "255.0.0.0",
            16: "255.255.0.0",
            24: "255.255.255.0",
            32: "255.255.255.255"
        }
        if prefix in mask_map:
            return mask_map[prefix]
        # 计算其他前缀
        mask = 0xffffffff << (32 - prefix) & 0xffffffff
        return ".".join([str((mask >> (8 * i)) & 0xff) for i in range(3, -1, -1)])

    def _mask_to_prefix(self, mask):
        """将子网掩码转换为前缀位数"""
        parts = mask.split(".")
        binary = ""
        for part in parts:
            binary += format(int(part), "08b")
        return binary.count("1")

    def config_temp(self, iface, ips=None, gateway=None, dns_list=None, netmask=None):
        """临时配置网络"""
        if self.os_type == "windows":
            print("Windows 下不支持配置功能，仅用于测试")
            return True

        try:
            subprocess.run(["ip", "addr", "flush", "dev", iface], check=True)
            if ips:
                for ip in ips:
                    if "/" not in ip and netmask:
                        prefix = self._mask_to_prefix(netmask)
                        ip = f"{ip}/{prefix}"
                    elif "/" not in ip:
                        ip = f"{ip}/24"
                    subprocess.run(["ip", "addr", "add", ip, "dev", iface], check=True)
            if gateway:
                subprocess.run(["ip", "route", "replace", "default", "via", gateway, "dev", iface], check=True)
            if dns_list:
                with open("/etc/resolv.conf", "w") as f:
                    for d in dns_list:
                        f.write(f"nameserver {d}\n")
            return True
        except:
            return False

    def config_perm(self, iface, ips=None, gateway=None, dns_list=None, netmask=None):
        """永久配置网络"""
        if self.os_type == "windows":
            print("Windows 下不支持配置功能，仅用于测试")
            return True

        try:
            if self.os_type in ["centos"]:
                path = f"/etc/sysconfig/network-scripts/ifcfg-{iface}"
                lines = [
                    "TYPE=Ethernet",
                    f"NAME={iface}",
                    f"DEVICE={iface}",
                    "ONBOOT=yes"
                ]
                if not ips:
                    lines.append("BOOTPROTO=dhcp")
                else:
                    lines.append("BOOTPROTO=none")
                    ip_part = ips[0].split("/") if "/" in ips[0] else ips[0]
                    lines.append(f"IPADDR={ip_part[0] if '/' in ip_part else ip_part}")
                    if "/" in ip_part:
                        lines.append(f"PREFIX={ip_part[1]}")
                    elif netmask:
                        lines.append(f"NETMASK={netmask}")
                    if gateway:
                        lines.append(f"GATEWAY={gateway}")
                    for i, d in enumerate(dns_list[:2]):
                        lines.append(f"DNS{i+1}={d}")
                with open(path, "w") as f:
                    f.write("\n".join(lines) + "\n")
                subprocess.run(["systemctl", "restart", "NetworkManager"], check=False)
            else:
                os.makedirs("/etc/netplan", exist_ok=True)
                yaml = "/etc/netplan/01-ipconfig.yaml"
                lines = [
                    "network:",
                    "  ethernets:",
                    f"    {iface}:"
                ]
                if not ips:
                    lines.append("      dhcp4: true")
                else:
                    formatted_ips = []
                    for ip in ips:
                        if "/" not in ip and netmask:
                            prefix = self._mask_to_prefix(netmask)
                            ip = f"{ip}/{prefix}"
                        elif "/" not in ip:
                            ip = f"{ip}/24"
                        formatted_ips.append(ip)
                    lines.append(f"      addresses: [{', '.join(formatted_ips)}]")
                    if gateway:
                        lines.append(f"      gateway4: {gateway}")
                    lines.append("      nameservers:")
                    lines.append(f"        addresses: [{', '.join(dns_list)}]")
                lines.append("  version: 2")
                with open(yaml, "w") as f:
                    f.write("\n".join(lines) + "\n")
                subprocess.run(["chmod", "600", yaml], check=True)
                subprocess.run(["netplan", "apply"], check=True)
            return True
        except:
            return False

    def ping_test(self, host="www.baidu.com", count=3, size=32):
        """
        Ping 测试

        Args:
            host: 目标主机
            count: ping包个数，默认3个
            size: ping包大小（字节），默认32字节

        Returns:
            dict: 包含详细信息的字典
            {
                "success": True/False,
                "host": 主机地址,
                "count": 发送包数,
                "size": 包大小,
                "transmitted": 发送成功数,
                "received": 接收数,
                "lost": 丢失数,
                "loss_rate": 丢包率(%),
                "min_time": 最小延迟(ms),
                "max_time": 最大延迟(ms),
                "avg_time": 平均延迟(ms),
                "details": 详细输出
            }
        """
        result = {
            "success": False,
            "host": host,
            "count": count,
            "size": size,
            "transmitted": 0,
            "received": 0,
            "lost": 0,
            "loss_rate": 0,
            "min_time": 0,
            "max_time": 0,
            "avg_time": 0,
            "details": ""
        }

        try:
            if self.os_type == "windows":
                cmd = ["ping", "-n", str(count), "-l", str(size), host]
                output = subprocess.check_output(cmd, stderr=subprocess.PIPE)
                if sys.version_info[0] >= 3:
                    output = output.decode('utf-8')
                result["details"] = output

                # 解析Windows ping输出
                lines = output.split('\n')
                for line in lines:
                    if "Packets: Sent" in line:
                        parts = line.split(',')
                        result["transmitted"] = int(parts[0].split('=')[1].strip())
                        result["received"] = int(parts[1].split('=')[1].strip())
                        result["lost"] = int(parts[2].split('=')[1].strip().split('(')[0].strip())
                        result["loss_rate"] = int(parts[2].split('(')[1].split('%')[0].strip())
                    elif "Minimum =" in line or "Minimum=" in line:
                        # 格式: Minimum = Xms, Maximum = Yms, Average = Zms
                        import re
                        match = re.search(r'Minimum\s*=\s*(\d+)ms?, Maximum\s*=\s*(\d+)ms?, Average\s*=\s*(\d+)ms?', line)
                        if match:
                            result["min_time"] = int(match.group(1))
                            result["max_time"] = int(match.group(2))
                            result["avg_time"] = int(match.group(3))

                result["success"] = result["received"] > 0
            else:
                cmd = ["ping", "-c", str(count), "-s", str(size), "-W", "2", host]
                output = subprocess.check_output(cmd, stderr=subprocess.PIPE)
                if sys.version_info[0] >= 3:
                    output = output.decode('utf-8')
                result["details"] = output

                # 解析Linux ping输出
                lines = output.split('\n')
                for line in lines:
                    if "packets transmitted" in line:
                        # 格式: 3 packets transmitted, 3 received, 0% packet loss
                        import re
                        match = re.search(r'(\d+)\s+packets\s+transmitted,\s+(\d+)\s+received,\s+(\d+)%\s+packet\s+loss', line)
                        if match:
                            result["transmitted"] = int(match.group(1))
                            result["received"] = int(match.group(2))
                            result["lost"] = result["transmitted"] - result["received"]
                            result["loss_rate"] = int(match.group(3))
                    elif "rtt min/avg/max/mdev" in line:
                        # 格式: rtt min=avg/max/mdev = 1.234/5.678/9.012/1.234 ms
                        import re
                        match = re.search(r'rtt\s+min/avg/max/mdev\s*=\s*([\d.]+)/([\d.]+)/([\d.]+)/[\d.]+\s+ms', line)
                        if match:
                            result["min_time"] = round(float(match.group(1)), 2)
                            result["max_time"] = round(float(match.group(3)), 2)
                            result["avg_time"] = round(float(match.group(2)), 2)

                result["success"] = result["received"] > 0
        except subprocess.CalledProcessError as e:
            if sys.version_info[0] >= 3:
                output = e.output.decode('utf-8') if isinstance(e.output, bytes) else e.output
            else:
                output = e.output
            result["details"] = str(output) if output else str(e)
            result["success"] = False
        except Exception as e:
            result["details"] = str(e)
            result["success"] = False

        return result

    def check_network(self):
        """网络检测"""
        res = {}
        ifaces = self.get_interfaces()
        res["ip"] = self.get_interface_info(ifaces[0])["ip"] if ifaces else "none"
        res["ping_gw"] = self.ping_test("114.114.114.114")
        res["ping_dns"] = self.ping_test("www.baidu.com")
        return res


class ConfigManager:
    """配置管理类"""

    def __init__(self):
        self.config_dir = "/etc/ip_config"
        self.log_dir = "/var/log/ip_config"

    def save_log(self, iface, data):
        """保存配置日志"""
        os.makedirs(self.log_dir, exist_ok=True)
        if sys.version_info[0] >= 3:
            fn = "{}/ip_config_{}.log".format(self.log_dir, datetime.now().strftime('%Y%m%d_%H%M%S'))
        else:
            fn = "{}/ip_config_{}.log".format(self.log_dir, datetime.now().strftime('%Y%m%d_%H%M%S'))
        with open(fn, "w") as f:
            f.write("[{}] {}\n{}\n".format(datetime.now(), iface, data))
        return fn

    def export_config(self, iface, dhcp, ips, gateway, dns_list):
        """导出配置"""
        os.makedirs(self.config_dir, exist_ok=True)
        if sys.version_info[0] >= 3:
            fn = "{}/{}_{}.json".format(self.config_dir, iface, datetime.now().strftime('%Y%m%d_%H%M%S'))
        else:
            fn = "{}/{}_{}.json".format(self.config_dir, iface, datetime.now().strftime('%Y%m%d_%H%M%S'))
        data = {
            "interface": iface,
            "dhcp": dhcp,
            "ips": ips,
            "gateway": gateway,
            "dns": dns_list
        }
        import json
        with open(fn, "w") as f:
            if sys.version_info[0] >= 3:
                json.dump(data, f, indent=2, ensure_ascii=False)
            else:
                json.dump(data, f, indent=2, encoding='utf-8')
        return fn

    def import_config(self, fn):
        """导入配置"""
        import json
        try:
            if sys.version_info[0] >= 3:
                with open(fn, "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                with open(fn, "r") as f:
                    return json.load(f)
        except:
            return None
