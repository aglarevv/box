# SQLite写入模块：适配大列数场景
import sqlite3
import os

def table_exists(conn, table_name):
    """检查表是否已存在"""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table_name,)
    )
    result = cursor.fetchone()
    cursor.close()
    return result is not None

def create_table_and_insert(conn, table_name, headers, data):
    """创建表并插入数据（适配多列）"""
    cursor = conn.cursor()

    # 检查表是否已存在
    if table_exists(conn, table_name):
        raise ValueError(f"表'{table_name}'已存在，表名不能重复。请更改表名或删除已存在的表。")

    # 生成建表语句（兼容大列数）
    columns_def = ", ".join([f"`{h}` TEXT" for h in headers])
    create_sql = f"CREATE TABLE IF NOT EXISTS `{table_name}` ({columns_def})"
    cursor.execute(create_sql)

    # ===== 核心优化：分批次插入（避免大列数+大数据量导致参数超限）=====
    batch_size = 100  # 每批插入100行
    for i in range(0, len(data), batch_size):
        batch_data = data[i:i+batch_size]
        placeholders = ", ".join(["?"] * len(headers))
        insert_sql = f"INSERT INTO `{table_name}` VALUES ({placeholders})"
        cursor.executemany(insert_sql, batch_data)

    conn.commit()
    cursor.close()

def write_to_sqlite(sqlite_file, table_name, headers, data):
    """写入SQLite（适配大列数）"""
    conn = sqlite3.connect(sqlite_file)
    try:
        create_table_and_insert(conn, table_name, headers, data)
    finally:
        conn.close()
    
    if not os.path.exists(sqlite_file):
        raise RuntimeError(f"SQLite文件创建失败：{sqlite_file}")