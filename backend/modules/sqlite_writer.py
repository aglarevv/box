# ============================================================================》
# SQLite 数据库写入工具模块
# 功能：创建表、插入数据、优化大数据量写入
# 特点：支持大列数和大数据量场景
# ============================================================================》

import sqlite3
import os


def table_exists(conn, table_name):
    """
    检查指定表是否已存在于数据库中
    
    参数：
        conn (sqlite3.Connection): SQLite 数据库连接
        table_name (str): 要检查的表名
        
    返回值：
        bool: 表是否存在
    """
    cursor = conn.cursor()
    # 查询 sqlite_master 获取所有表
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    )
    result = cursor.fetchone()
    cursor.close()
    
    # 如果查询结果存在，表示表存在
    return result is not None


def create_table_and_insert(conn, table_name, headers, data):
    """
    创建数据表并将数据插入
    
    特点：
    1. 支持大列数（超过 1000 列）
    2. 分批插入，避免参数超限
    3. 使用反引号处理特殊字符的列名
    
    参数：
        conn (sqlite3.Connection): SQLite 数据库连接
        table_name (str): 要创建的表名
        headers (list): 表头列表（列名）
        data (list): 数据列表（二维列表）
        
    异常：
        ValueError: 表已存在时抛出
        
    返回值：
        无
    """
    cursor = conn.cursor()
    
    # 检查表是否已存在（防止表名重复）
    if table_exists(conn, table_name):
        raise ValueError(f"表'{table_name}'已存在，表名不能重复。请更改表名或删除已存在的表。")
    
    # 生成建表语句
    # 使用反引号保护列名，支持特殊字符和大列数
    columns_def = ", ".join([f"`{h}` TEXT" for h in headers])
    create_sql = f"CREATE TABLE IF NOT EXISTS `{table_name}` ({columns_def})"
    
    # 执行建表语句
    cursor.execute(create_sql)
    
    # ============ 核心优化：分批次插入 ============
    # 原因：SQLite 有参数限制（默认 999），大列数 + 大数据量会触发该限制
    # 解决：每批插入 100 行，避免单次操作的参数超限
    batch_size = 100
    
    for i in range(0, len(data), batch_size):
        # 获取当前批次的数据（最多 100 行）
        batch_data = data[i:i+batch_size]
        
        # 生成占位符字符串（?, ?, ?, ...）
        placeholders = ", ".join(["?"] * len(headers))
        
        # 生成 INSERT 语句
        insert_sql = f"INSERT INTO `{table_name}` VALUES ({placeholders})"
        
        # 批量执行插入
        cursor.executemany(insert_sql, batch_data)
    
    # 提交事务（一次性提交所有更改）
    conn.commit()
    cursor.close()


def write_to_sqlite(sqlite_file, table_name, headers, data):
    """
    将数据写入 SQLite 数据库文件
    
    流程：
    1. 建立数据库连接
    2. 创建表并插入数据
    3. 关闭连接
    4. 验证文件是否成功创建
    
    参数：
        sqlite_file (str): SQLite 数据库文件的绝对路径
        table_name (str): 表名
        headers (list): 表头列表
        data (list): 数据列表
        
    异常：
        RuntimeError: 文件创建失败时抛出
        ValueError: 表已存在时抛出
        
    返回值：
        无
    """
    # 建立数据库连接（如果文件不存在会自动创建）
    conn = sqlite3.connect(sqlite_file)
    
    try:
        # 创建表并插入数据
        create_table_and_insert(conn, table_name, headers, data)
    finally:
        # 确保连接总是被关闭
        conn.close()
    
    # 验证 SQLite 文件是否成功创建
    if not os.path.exists(sqlite_file):
        raise RuntimeError(f"SQLite 文件创建失败：{sqlite_file}")
