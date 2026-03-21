# ============================================================================》
# Excel 读取工具模块
# 功能：读取 Excel 文件、提取数据、清洗表头、过滤空列
# 适配大文件：支持最大 2000 列的大型 Excel 表格
# ============================================================================》

import os
from openpyxl import load_workbook
from config import ALLOWED_EXTENSIONS

# 适配大列数的配置
MAX_COLUMNS = 2000  # 支持最大列数（可根据需求调整）


def get_excel_sheet_names(file_path):
    """
    获取 Excel 文件中所有 sheet 的名称
    
    参数：
        file_path (str): Excel 文件的绝对路径
        
    返回值：
        list: 所有 sheet 名称列表
        
    异常：
        FileNotFoundError: 文件不存在时抛出
        ValueError: 文件格式不正确时抛出
    """
    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")
    
    # 获取文件扩展名并转换为小写
    file_ext = os.path.splitext(file_path)[1].lower()
    
    # 仅支持 .xlsx 格式
    if file_ext != ".xlsx":
        raise ValueError(f"仅支持.xlsx格式，当前格式：{file_ext}")
    
    # 使用只读模式打开 Excel 文件（提高性能）
    wb = load_workbook(file_path, read_only=True, data_only=True)
    sheet_names = wb.sheetnames
    wb.close()
    
    return sheet_names


def clean_headers(headers):
    """
    清洗表头：处理空值、重复值、特殊字符
    
    处理规则：
    1. 空表头 → col_{序号}
    2. 特殊字符 → 下划线替换
    3. 重复表头 → 尾部添加 _{计数}
    
    参数：
        headers (list): 原始表头列表
        
    返回值：
        list: 清洗后的表头列表
    """
    cleaned = []
    
    # 第一步：处理空值和特殊字符
    for idx, h in enumerate(headers):
        # 判断是否为空或空字符串
        if h is None or str(h).strip() == "":
            cleaned.append(f"col_{idx+1}")
        else:
            # 去除空格、替换特殊字符为下划线
            clean_h = str(h).strip().replace(" ", "_").replace("-", "_").replace("/", "_").replace("\\", "_")
            cleaned.append(clean_h)
    
    # 第二步：处理重复表头
    final_headers = []
    header_count = {}
    for h in cleaned:
        if h in header_count:
            # 重复表头：尾部添加 _{计数}
            header_count[h] += 1
            final_h = f"{h}_{header_count[h]}"
        else:
            header_count[h] = 1
            final_h = h
        final_headers.append(final_h)
    
    return final_headers


def filter_empty_columns(headers, data):
    """
    过滤全空列：移除所有行都无数据的列
    
    原理：
    1. 转置数据（按列遍历）
    2. 判断每列是否全空
    3. 保留非空列
    
    参数：
        headers (list): 表头列表
        data (list): 二维数据列表（行×列）
        
    返回值：
        tuple: (过滤后的表头, 过滤后的数据, 排除的空列数)
    """
    # 处理空数据情况
    if not data or not headers:
        return headers, data, 0
    
    # 转置数据：将按行存储的数据转换为按列存储
    transposed_data = list(zip(*data))
    kept_columns = []  # 保留的列索引
    empty_col_count = 0  # 排除的空列计数
    
    # 遍历每一列，检查是否全空
    for col_idx, col_data in enumerate(transposed_data):
        # 判断该列是否所有值都是 None 或空字符串
        is_empty = all(cell is None or (isinstance(cell, str) and cell.strip() == "") for cell in col_data)
        if not is_empty:
            # 非空列：记录列索引
            kept_columns.append(col_idx)
        else:
            # 空列：计数
            empty_col_count += 1
    
    # 过滤表头和数据（只保留非空列）
    filtered_headers = [headers[idx] for idx in kept_columns]
    filtered_data = []
    for row in data:
        # 只保留指定列的数据
        filtered_row = [row[idx] for idx in kept_columns]
        filtered_data.append(filtered_row)
    
    return filtered_headers, filtered_data, empty_col_count


def allowed_file(filename):
    """
    校验文件是否为允许的格式
    
    参数：
        filename (str): 文件名
        
    返回值：
        bool: 是否为允许的格式
    """
    # 检查文件名是否包含扩展名
    if '.' not in filename:
        return False
    
    # 获取文件扩展名并校验是否在允许的列表中
    file_ext = filename.rsplit('.', 1)[1].lower()
    return file_ext in ALLOWED_EXTENSIONS


def read_excel_to_list(file_path, sheet_name_or_index=0):
    """
    读取 Excel 指定 sheet 的所有数据，并进行处理
    
    处理流程：
    1. 检查文件存在性
    2. 验证文件格式
    3. 加载 Excel 文件
    4. 获取指定 sheet 的数据
    5. 清洗表头
    6. 过滤空列
    
    参数：
        file_path (str): Excel 文件的绝对路径
        sheet_name_or_index (str|int): sheet 名称或索引，默认为 0（第一个 sheet）
        
    返回值：
        tuple: (清洗后的表头, 处理后的数据, 排除的空列数)
        
    异常：
        FileNotFoundError: 文件不存在时抛出
        ValueError: 文件格式不正确或 sheet 不存在时抛出
    """
    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")
    
    # 获取文件扩展名
    file_ext = os.path.splitext(file_path)[1].lower()
    
    # 仅支持 .xlsx 格式
    if file_ext != ".xlsx":
        raise ValueError(f"仅支持.xlsx格式，当前格式：{file_ext}")
    
    raw_headers = []
    data = []
    
    try:
        # 加载 Excel 文件（只读模式以提高性能）
        wb = load_workbook(file_path, read_only=True, data_only=True)
        
        # 获取指定的 sheet
        if isinstance(sheet_name_or_index, int):
            # 按索引获取（第 0 个 sheet）
            if sheet_name_or_index >= len(wb.sheetnames):
                raise ValueError(f"Sheet 索引超出范围：{sheet_name_or_index}")
            ws = wb[wb.sheetnames[sheet_name_or_index]]
        else:
            # 按名称获取
            if sheet_name_or_index not in wb.sheetnames:
                raise ValueError(f"Sheet '{sheet_name_or_index}' 不存在，可用的 sheet：{wb.sheetnames}")
            ws = wb[sheet_name_or_index]
        
        # 逐行读取数据
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if row_idx == 1:
                # 第一行为表头
                raw_headers = list(row[:MAX_COLUMNS])
            else:
                # 其他行为数据
                data.append(list(row[:MAX_COLUMNS]))
        
        wb.close()
        
    except Exception as e:
        raise ValueError(f"读取 Excel 失败：{str(e)}")
    
    # 清洗表头
    headers = clean_headers(raw_headers)
    
    # 过滤空列
    headers, data, empty_col_count = filter_empty_columns(headers, data)
    
    return headers, data, empty_col_count
