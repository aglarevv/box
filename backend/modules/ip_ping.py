# ============================================================================》
# IP 网络诊断工具模块
# 功能：IP 提取、IP 验证、Ping 检测、结果统计（跨平台支持）
# 特点：支持 Windows/Linux/macOS、大规模批量 Ping、IP 去重、防颠倒
# ============================================================================》

import re
import subprocess
import sys
import os
import platform
from datetime import datetime


def extract_ips_from_file(file_path):
    """
    从文件中提取所有有效的 IP 地址
    
    提取规则：
    1. 逐行处理文件（避免跨行字符混合导致 IP 颠倒）
    2. 每行先过滤无效内容，只保留数字和点
    3. 精准匹配 xxx.xxx.xxx.xxx 格式（严格 IP 校验）
    4. 自动去重
    
    参数：
        file_path (str): 文件的绝对路径（支持 .txt 等格式）
        
    返回值：
        list: 有效的 IP 地址列表
        
    异常：
        FileNotFoundError: 文件不存在时抛出
        Exception: 文件读取出错时抛出
    """
    # IP 正则表达式（严格校验）
    # 匹配规则：数字.数字.数字.数字，每段 1-3 位，且值不超过 255
    ip_pattern = re.compile(
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)'
    )
    
    seen_ips = set()  # 用于去重
    valid_ips = []    # 保存提取到的有效 IP
    
    try:
        # 以 UTF-8 编码打开文件
        with open(file_path, 'r', encoding='utf-8') as f:
            # 逐行读取，避免跨行拼接导致的数字乱序
            lines = f.readlines()
            print(f"📄 读取到 {len(lines)} 行内容，开始逐行提取 IP...")
            
            for line_num, line in enumerate(lines, 1):
                # 每行预处理：只保留数字和点，去除其他所有字符
                clean_line = re.sub(r'[^0-9\.]', '', line.strip())
                
                # 跳过空行
                if not clean_line:
                    continue
                
                # 从当前行提取所有匹配的 IP
                line_ips = ip_pattern.findall(clean_line)
                
                for ip in line_ips:
                    # 去重 + 确保 IP 是 4 段（双重校验）
                    if ip not in seen_ips and len(ip.split('.')) == 4:
                        seen_ips.add(ip)
                        valid_ips.append(ip)
                        # 可选：打印每行提取的 IP（方便调试）
                        # print(f"  行{line_num}提取到 IP：{ip}")
        
        return valid_ips
    
    except FileNotFoundError:
        # 文件不存在
        print(f"❌ 错误：文件 {file_path} 不存在！")
        sys.exit(1)
    except Exception as e:
        # 其他读取错误
        print(f"❌ 读取/处理文件出错：{e}")
        sys.exit(1)


def ping_ip(ip, timeout=1):
    """
    执行 Ping 命令检测指定 IP 是否在线（跨平台支持）
    
    支持平台：
    - Windows：使用 ping -n 1 -w {timeout*1000} {ip}
    - Linux/macOS：使用 ping -c 1 -W {timeout*1000} {ip}
    
    参数：
        ip (str): 要 Ping 的 IP 地址
        timeout (int): Ping 超时时间（秒），默认 1 秒
        
    返回值：
        bool: 是否在线（返回码为 0）
    """
    try:
        # 获取操作系统类型
        system = platform.system()
        
        # 根据不同的操作系统使用不同的 ping 命令
        if system == "Windows":
            # Windows ping 命令
            # -n 1：发送 1 个数据包
            # -w {timeout*1000}：超时时间（毫秒）
            cmd = ['ping', '-n', '1', '-w', str(timeout * 1000), ip]
        else:
            # Linux 和 macOS ping 命令
            # -c 1：发送 1 个数据包
            # -W {timeout*1000}：超时时间（毫秒）
            cmd = ['ping', '-c', '1', '-W', str(timeout * 1000), ip]
        
        # 执行 ping 命令
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout + 2  # 给予额外 2 秒以处理超时
        )
        
        # 返回码为 0 表示成功（在线）
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        # Ping 命令超时（认为离线）
        return False
    except Exception as e:
        # Ping 命令执行出错
        print(f"⚠️  ping {ip} 时出错：{e}")
        return False


def write_result_to_file(result_file, online_ips, offline_ips):
    """
    将 Ping 结果写入文件
    
    输出格式：
    1. 两列排版（在线 IP | 离线 IP）
    2. 自动对齐
    3. 包含统计信息
    4. 记录生成时间戳
    
    参数：
        result_file (str): 结果文件的保存路径
        online_ips (list): 在线 IP 列表
        offline_ips (list): 离线 IP 列表
        
    返回值：
        无
    """
    # 计算列宽（自适应）
    max_ip_len = max(
        max(len(ip) for ip in online_ips) if online_ips else 0,
        max(len(ip) for ip in offline_ips) if offline_ips else 0
    )
    # 最少 15 个字符的列宽
    max_ip_len = max(max_ip_len, 15)
    
    # 打开文件写入
    with open(result_file, 'w', encoding='utf-8') as f:
        # 写入标题
        f.write(f"批量 Ping 结果报告（逐行提取+防 IP 颠倒） | 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("-" * (max_ip_len * 2 + 10) + "\n")
        f.write(f"{'在线 IP':<{max_ip_len}} | {'离线 IP':<{max_ip_len}}\n")
        f.write("-" * (max_ip_len * 2 + 10) + "\n")
        
        # 逐行写入对应的在线/离线 IP
        max_row = max(len(online_ips), len(offline_ips))
        for i in range(max_row):
            # 获取对应行的 IP（不足行用空字符串填充）
            online_ip = online_ips[i] if i < len(online_ips) else ""
            offline_ip = offline_ips[i] if i < len(offline_ips) else ""
            # 按列宽对齐写入
            f.write(f"{online_ip:<{max_ip_len}} | {offline_ip:<{max_ip_len}}\n")
        
        # 写入分隔线
        f.write("-" * (max_ip_len * 2 + 10) + "\n")
        
        # 写入统计信息
        total_ips = len(online_ips) + len(offline_ips)
        f.write(
            f"总计：唯一有效 IP 数 {total_ips} 个 | "
            f"在线 {len(online_ips)} 个 | "
            f"离线 {len(offline_ips)} 个\n"
        )
