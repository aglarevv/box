# Excel读取模块：适配大表+过滤全空列
import os
from openpyxl import load_workbook
from config import ALLOWED_EXTENSIONS

# 适配大列数的配置
MAX_COLUMNS = 2000  # 支持最大列数（可根据需求调整）

def get_excel_sheet_names(file_path):
    """获取Excel所有sheet名称"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")
    
    file_ext = os.path.splitext(file_path)[1].lower()
    
    if file_ext != ".xlsx":
        raise ValueError(f"仅支持.xlsx格式，当前格式：{file_ext}")
    
    wb = load_workbook(file_path, read_only=True, data_only=True)
    sheet_names = wb.sheetnames
    wb.close()
    
    return sheet_names

def clean_headers(headers):
    """清洗表头：处理空值/重复值/特殊字符"""
    cleaned = []
    for idx, h in enumerate(headers):
        if h is None or str(h).strip() == "":
            cleaned.append(f"col_{idx+1}")
        else:
            clean_h = str(h).strip().replace(" ", "_").replace("-", "_").replace("/", "_").replace("\\", "_")
            cleaned.append(clean_h)
    
    # 处理重复表头
    final_headers = []
    header_count = {}
    for h in cleaned:
        if h in header_count:
            header_count[h] += 1
            final_h = f"{h}_{header_count[h]}"
        else:
            header_count[h] = 1
            final_h = h
        final_headers.append(final_h)
    
    return final_headers

# ===== 新增：过滤全空列 =====
def filter_empty_columns(headers, data):
    """
    过滤全空列：移除所有行都无数据的列
    :param headers: 表头列表
    :param data: 数据列表（二维）
    :return: (过滤后的表头, 过滤后的数据, 排除的空列数)
    """
    if not data or not headers:
        return headers, data, 0
    
    # 转置数据：按列遍历（原数据是按行存储，转置后按列存储）
    transposed_data = list(zip(*data))
    kept_columns = []  # 保留的列索引
    empty_col_count = 0  # 排除的空列数
    
    # 遍历每一列，检查是否全空
    for col_idx, col_data in enumerate(transposed_data):
        # 判断该列是否所有值都是None/空字符串
        is_empty = all(cell is None or (isinstance(cell, str) and cell.strip() == "") for cell in col_data)
        if not is_empty:
            kept_columns.append(col_idx)
        else:
            empty_col_count += 1
    
    # 过滤表头和数据（只保留非空列）
    filtered_headers = [headers[idx] for idx in kept_columns]
    filtered_data = []
    for row in data:
        filtered_row = [row[idx] for idx in kept_columns]
        filtered_data.append(filtered_row)
    
    return filtered_headers, filtered_data, empty_col_count

def allowed_file(filename):
    """校验文件格式"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def read_excel_to_list(file_path, sheet_name_or_index=0):
    """
    读取Excel指定sheet（适配大列数+过滤空列）
    :param file_path: Excel文件路径
    :param sheet_name_or_index: sheet名称/索引
    :return: (清洗后的表头, 处理后的数据, 排除的空列数)
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")
    
    file_ext = os.path.splitext(file_path)[1].lower()
    raw_headers = []
    data = []

    if file_ext == ".xlsx":
        # 关闭read_only限制，适配大列数
        wb = load_workbook(file_path, data_only=True, read_only=False)
        # 定位目标sheet
        if isinstance(sheet_name_or_index, int):
            sheet = wb.worksheets[min(sheet_name_or_index, len(wb.worksheets)-1)]
        else:
            sheet = wb[sheet_name_or_index] if sheet_name_or_index in wb.sheetnames else wb.worksheets[0]
        
        # 强制读取所有列（直到MAX_COLUMNS）
        sheet_max_col = min(sheet.max_column, MAX_COLUMNS)
        # 读取表头（第一行，所有列）
        raw_headers = [sheet.cell(row=1, column=col).value for col in range(1, sheet_max_col + 1)]
        header_cols = len(raw_headers)
        
        # 读取数据行（逐行读取所有列）
        for row_idx in range(2, sheet.max_row + 1):
            row_data = [sheet.cell(row=row_idx, column=col).value for col in range(1, sheet_max_col + 1)]
            # 过滤纯空行
            if all(cell is None for cell in row_data):
                continue
            # 严格对齐列数
            if len(row_data) > header_cols:
                row_data = row_data[:header_cols]
            elif len(row_data) < header_cols:
                row_data += [None] * (header_cols - len(row_data))
            data.append(row_data)
        wb.close()

    elif file_ext == ".xls":
        # 适配xlrd读取大列数
        wb = xlrd.open_workbook(file_path, encoding_override="utf-8")
        if isinstance(sheet_name_or_index, int):
            sheet = wb.sheet_by_index(min(sheet_name_or_index, wb.nsheets-1))
        else:
            sheet = wb.sheet_by_name(sheet_name_or_index) if sheet_name_or_index in wb.sheet_names() else wb.sheet_by_index(0)
        
        # 强制读取所有列
        sheet_max_col = min(sheet.ncols, MAX_COLUMNS)
        raw_headers = [sheet.cell_value(0, col) for col in range(sheet_max_col)]
        header_cols = len(raw_headers)
        
        # 读取数据行
        for row_idx in range(1, sheet.nrows):
            row_data = [sheet.cell_value(row_idx, col) for col in range(sheet_max_col)]
            if all(cell is None for cell in row_data):
                continue
            # 严格对齐列数
            if len(row_data) > header_cols:
                row_data = row_data[:header_cols]
            elif len(row_data) < header_cols:
                row_data += [None] * (header_cols - len(row_data))
            data.append(row_data)
        wb.close()

    else:
        raise ValueError(f"不支持的文件格式：{file_ext}")

    if not raw_headers:
        raise ValueError("Excel文件无表头")
    if not data:
        raise ValueError("Excel文件无有效数据")
    
    # 清洗表头
    cleaned_headers = clean_headers(raw_headers)
    # 过滤全空列
    filtered_headers, filtered_data, empty_col_count = filter_empty_columns(cleaned_headers, data)
    
    return filtered_headers, filtered_data, empty_col_count