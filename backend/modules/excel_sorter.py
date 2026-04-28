# ============================================================================》
# Excel 排序工具模块
# 功能：对 Excel 数据进行自然排序，支持多列排序
# ============================================================================》

import os
from natsort import natsorted, ns
from backend.modules.excel_reader import read_excel_to_list, allowed_file


def natural_sort_data(data, sort_columns, ascending=True):
    """
    对数据进行自然排序

    参数：
        data (list): 二维数据列表
        sort_columns (list): 排序列的索引列表
        ascending (bool): 是否升序

    返回值：
        list: 排序后的数据
    """
    if not sort_columns:
        return data

    def sort_key(row):
        key = []
        for col_idx in sort_columns:
            if col_idx < len(row):
                value = row[col_idx]
                # 将None转换为空字符串，便于排序
                if value is None:
                    value = ""
                # 转换为字符串进行自然排序
                key.append(str(value))
            else:
                key.append("")
        return tuple(key)

    # 使用natsort进行自然排序
    sorted_data = natsorted(data, key=sort_key, alg=ns.IGNORECASE)
    if not ascending:
        sorted_data.reverse()

    return sorted_data


def parse_pasted_data(pasted_text):
    """
    解析粘贴的文本数据为表格格式

    参数：
        pasted_text (str): 粘贴的文本

    返回值：
        tuple: (headers, data) 或 None
    """
    if not pasted_text.strip():
        return None

    lines = [line.strip() for line in pasted_text.split('\n') if line.strip()]

    if not lines:
        return None

    # 假设第一行是表头，后续是数据
    headers = [col.strip() for col in lines[0].split('\t')]
    data = []

    for line in lines[1:]:
        row = [col.strip() for col in line.split('\t')]
        # 确保行长度与表头一致
        while len(row) < len(headers):
            row.append("")
        row = row[:len(headers)]
        data.append(row)

    return headers, data


def sort_excel_file(file_path, sheet_name_or_index, sort_columns, ascending=True):
    """
    对Excel文件进行排序

    参数：
        file_path (str): 文件路径
        sheet_name_or_index: sheet名称或索引
        sort_columns (list): 排序列索引
        ascending (bool): 是否升序

    返回值：
        tuple: (headers, sorted_data)
    """
    headers, data, _ = read_excel_to_list(file_path, sheet_name_or_index)
    sorted_data = natural_sort_data(data, sort_columns, ascending)
    return headers, sorted_data


def sort_pasted_data(pasted_text, sort_columns, ascending=True):
    """
    对粘贴的数据进行排序

    参数：
        pasted_text (str): 粘贴的文本
        sort_columns (list): 排序列索引
        ascending (bool): 是否升序

    返回值：
        tuple: (headers, sorted_data) 或 None
    """
    parsed = parse_pasted_data(pasted_text)
    if parsed is None:
        return None

    headers, data = parsed
    sorted_data = natural_sort_data(data, sort_columns, ascending)
    return headers, sorted_data