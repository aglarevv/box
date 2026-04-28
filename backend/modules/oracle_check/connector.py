# -*- coding: utf-8 -*-
"""
Oracle数据库连接模块
功能：建立和管理Oracle数据库连接，执行SQL查询
"""

import oracledb
from typing import Dict, Any, List, Tuple
import logging

# oracledb 2.0+ 默认使用Thin模式，不需要Oracle Instant Client
logger = logging.getLogger(__name__)


class DatabaseConnector:
    """Oracle数据库连接器"""
    
    def __init__(self, host: str, port: int, service_name: str, 
                 username: str, password: str, mode: str = 'normal'):
        """
        初始化数据库连接参数
        
        Args:
            host: 数据库主机IP
            port: Oracle端口（默认1521）
            service_name: Oracle服务名
            username: 连接用户名
            password: 连接密码
            mode: 连接模式（'normal'或'sysdba'）
        """
        self.host = host
        self.port = port
        self.service_name = service_name
        self.username = username
        self.password = password
        self.mode = mode
        self.connection = None
        self.connect_error = None
    
    def connect(self) -> bool:
        """
        建立数据库连接
        
        Returns:
            True：连接成功
            False：连接失败
        """
        try:
            # 使用 service_name 参数创建 DSN
            dsn = oracledb.makedsn(
                self.host, 
                self.port, 
                service_name=self.service_name
            )
            
            logger.debug(f"Generated DSN: {dsn}")
            
            if self.mode == 'sysdba':
                self.connection = oracledb.connect(
                    dsn=dsn,
                    user=self.username,
                    password=self.password,
                    mode=oracledb.SYSDBA
                )
            else:
                self.connection = oracledb.connect(
                    dsn=dsn,
                    user=self.username,
                    password=self.password
                )
            
            logger.info(f"✓ 数据库连接成功: {self.host}:{self.port}/{self.service_name}")
            return True
            
        except oracledb.DatabaseError as e:
            self.connect_error = str(e)
            logger.error(f"✗ 数据库连接失败: {e}")
            return False
        except Exception as e:
            self.connect_error = str(e)
            logger.error(f"✗ 未知错误: {e}")
            return False
    
    def execute_query(self, sql: str) -> Tuple[List, bool, str]:
        """
        执行SQL查询
        
        Args:
            sql: SQL语句
        
        Returns:
            (查询结果列表, 是否成功, 错误信息)
        """
        if not self.connection:
            return None, False, "数据库未连接"
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(sql)
            result = cursor.fetchall()
            cursor.close()
            return result, True, None
            
        except oracledb.ProgrammingError as e:
            error_msg = str(e)
            # 权限不足时允许继续但记录警告
            if 'insufficient privileges' in error_msg.lower():
                logger.warning(f"⚠️ 权限不足，部分数据无法获取: {e}")
                return [], True, "[权限不足] " + error_msg
            return None, False, error_msg
            
        except Exception as e:
            logger.error(f"✗ SQL执行失败: {e}")
            return None, False, str(e)
    
    def test_connection(self) -> bool:
        """
        测试数据库连接是否有效
        
        Returns:
            True：连接有效
            False：连接失败
        """
        if not self.connection:
            return False
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT 1 FROM dual")
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"连接测试失败: {e}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.connection:
            try:
                self.connection.close()
                logger.info("✓ 数据库连接已关闭")
            except Exception as e:
                logger.error(f"关闭连接失败: {e}")
