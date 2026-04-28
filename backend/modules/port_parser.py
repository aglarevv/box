# ============================================================================》
# 端口信息解析工具模块
# 功能：解析交换机端口信息，提取端口状态、VLAN、MAC地址
# ============================================================================》

import re
import io
from backend.modules.excel_reader import allowed_file


# 正则表达式
PORT_PATTERN = re.compile(r'^([A-Za-z]+\d+[\/\d]*)\s+.*?\s+(connected|notconnect|disabled)\s+([\w\/]+)\s+')
MAC_PATTERN = re.compile(r'^\s*(\d+|All)\s+([0-9a-fA-F]{4}\.[0-9a-fA-F]{4}\.[0-9a-fA-F]{4})\s+\w+\s+([A-Za-z]+\d+[\/\d]*|CPU)')


def format_vlan(vlan_raw):
    """
    格式化VLAN显示格式
    1. unassigned / 未分配 → 空白
    2. trunk → trunk allowed vlan all
    3. 纯数字 → access vlan 数字
    4. 其他 → 空白
    """
    # 未分配VLAN，返回空字符串
    if vlan_raw.lower() == 'unassigned':
        return ''
    # Trunk模式
    elif vlan_raw == 'trunk':
        return 'trunk allowed vlan all'
    # 纯数字VLAN（access模式）
    elif vlan_raw.isdigit():
        return f'access vlan {vlan_raw}'
    # 其他情况（如routed）统一空白
    else:
        return ''


def parse_port_info_from_text(text_content):
    """从文本内容解析端口基础信息"""
    port_data = {}
    lines = text_content.split('\n')

    for line in lines:
        line = line.strip()
        if not line or line.startswith(("Port", "----", "Vlan", "cn_zd", "Mac Address")):
            continue

        port_match = PORT_PATTERN.match(line)
        if port_match:
            port_name = port_match.group(1)
            status_raw = port_match.group(2)
            vlan = port_match.group(3)
            # 状态转换
            status = "在用" if status_raw == "connected" else "未用"
            port_data[port_name] = {"status": status, "vlan": vlan}

    return port_data


def parse_mac_info_from_text(text_content):
    """从文本内容解析MAC地址，支持单端口多个MAC（自动去重）"""
    mac_mapping = {}
    lines = text_content.split('\n')

    for line in lines:
        line = line.strip()
        mac_match = MAC_PATTERN.match(line)
        if mac_match:
            vlan_num, mac_addr, port_name = mac_match.groups()
            if vlan_num != "All" and port_name != "CPU":
                if port_name not in mac_mapping:
                    mac_mapping[port_name] = []
                if mac_addr not in mac_mapping[port_name]:
                    mac_mapping[port_name].append(mac_addr)

    return mac_mapping


def parse_port_info_from_file(file_path):
    """从文件解析端口信息"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return parse_port_info_from_text(content)
    except Exception as e:
        raise ValueError(f"文件读取失败：{str(e)}")


def parse_mac_info_from_file(file_path):
    """从文件解析MAC信息"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return parse_mac_info_from_text(content)
    except Exception as e:
        raise ValueError(f"文件读取失败：{str(e)}")


def generate_port_data(port_data, mac_mapping, selected_columns):
    """
    根据用户选择的列生成最终数据

    参数：
        port_data: 端口基础信息字典
        mac_mapping: MAC地址映射字典
        selected_columns: 用户选择的列列表

    返回值：
        headers: 表头列表
        data: 数据列表
    """
    headers = []
    data = []

    # 定义所有可能的列
    column_definitions = {
        'port': '端口',
        'status': '状态',
        'mac': 'MAC地址',
        'vlan': 'VLAN信息'
    }

    # 根据选择生成表头
    for col in selected_columns:
        if col in column_definitions:
            headers.append(column_definitions[col])

    # 生成数据行
    for port, info in port_data.items():
        row = []

        for col in selected_columns:
            if col == 'port':
                row.append(port)
            elif col == 'status':
                row.append(info["status"])
            elif col == 'mac':
                mac_list = mac_mapping.get(port, [])
                mac_str = ", ".join(mac_list) if mac_list else ""
                row.append(mac_str)
            elif col == 'vlan':
                vlan_formatted = format_vlan(info["vlan"])
                row.append(vlan_formatted)

        data.append(row)

    return headers, data


def process_port_data(source_type, source_data, selected_columns):
    """
    处理端口数据的主函数

    参数：
        source_type: 'text' 或 'file'
        source_data: 文本内容或文件路径
        selected_columns: 选择的列

    返回值：
        headers, data: 表头和数据
    """
    if source_type == 'text':
        port_data = parse_port_info_from_text(source_data)
        mac_mapping = parse_mac_info_from_text(source_data)
    else:  # file
        port_data = parse_port_info_from_file(source_data)
        mac_mapping = parse_mac_info_from_file(source_data)

    return generate_port_data(port_data, mac_mapping, selected_columns)