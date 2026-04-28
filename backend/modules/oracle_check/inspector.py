# -*- coding: utf-8 -*-
"""
Oracle数据库检查器模块
功能：协调各个子模块，执行完整的数据库检查流程
"""

import logging
from typing import Dict, Any
from datetime import datetime

from .connector import DatabaseConnector
from .analyzer import ResultAnalyzer
from .reporter import ReportGenerator
from .sql_manager import SQLTemplateManager

logger = logging.getLogger(__name__)


class OracleInspector:
    """Oracle检查器 - 主要检查类"""
    
    def __init__(self, sql_template_path: str = None):
        """
        初始化检查器
        
        Args:
            sql_template_path: SQL模板文件路径
        """
        self.analyzer = ResultAnalyzer()
        self.reporter = ReportGenerator()
        self.sql_manager = SQLTemplateManager(sql_template_path)
        logger.info("✓ Oracle检查器已初始化")
    
    def inspect(self, db_info: Dict[str, Any], 
                report_type: str = 'word') -> Dict[str, Any]:
        """
        执行数据库检查
        
        Args:
            db_info: 数据库连接信息
            {
                'host': '192.168.1.1',
                'port': 1521,
                'service_name': 'orcl',
                'username': 'system',
                'password': 'oracle',
                'mode': 'sysdba'  # 可选：'normal'或'sysdba'
            }
            report_type: 报告类型（'word'或'excel'）
        
        Returns:
            检查结果字典
        """
        try:
            logger.info(f"开始数据库检查: {db_info.get('host')}:{db_info.get('port')}")
            
            # 1. 连接数据库
            connector = DatabaseConnector(
                host=db_info.get('host'),
                port=db_info.get('port', 1521),
                service_name=db_info.get('service_name'),
                username=db_info.get('username'),
                password=db_info.get('password'),
                mode=db_info.get('mode', 'normal')
            )
            
            if not connector.connect():
                return {
                    'status': 'error',
                    'message': f'数据库连接失败: {connector.connect_error}',
                    'code': 'CONNECTION_ERROR'
                }
            
            # 2. 执行SQL查询
            queries_result = self._execute_queries(connector)
            
            # 3. 分析结果
            stats = self.analyzer.analyze(queries_result)
            
            # 4. 生成报告
            report_name = None
            report_error = None
            if report_type == 'excel':
                report_name, success, report_error = self.reporter.generate_excel_report(
                    db_info, queries_result, stats
                )
            else:  # 默认 word
                report_name, success, report_error = self.reporter.generate_word_report(
                    db_info, queries_result, stats
                )
            
            # 5. 关闭连接
            connector.close()
            
            # 6. 返回结果
            return {
                'status': 'success',
                'message': '检查完成',
                'db_info': db_info,
                'stats': stats,
                'report': {
                    'name': report_name,
                    'type': report_type,
                    'error': report_error
                },
                'timestamp': datetime.now().isoformat(),
                'code': 'CHECK_SUCCESS'
            }
            
        except Exception as e:
            logger.error(f"✗ 检查过程出错: {e}")
            return {
                'status': 'error',
                'message': f'检查过程出错: {str(e)}',
                'code': 'CHECK_ERROR'
            }
    
    def _execute_queries(self, connector: DatabaseConnector) -> Dict[str, Any]:
        """
        执行所有SQL查询
        
        Args:
            connector: 数据库连接器
        
        Returns:
            查询结果字典
        """
        queries_result = {}
        templates = self.sql_manager.get_all_templates()
        
        for key, template in templates.items():
            try:
                sql = template.get('sql')
                if not sql:
                    logger.warning(f"模板 {key} 缺少SQL语句")
                    queries_result[key] = {'data': [], 'success': False, 'error': '缺少SQL语句'}
                    continue
                
                logger.info(f"执行查询: {key}")
                result, success, error = connector.execute_query(sql)
                
                queries_result[key] = {
                    'data': result or [],
                    'success': success,
                    'error': error
                }
                
                if not success:
                    logger.warning(f"查询 {key} 失败: {error}")
                
            except Exception as e:
                logger.error(f"执行查询 {key} 异常: {e}")
                queries_result[key] = {
                    'data': [],
                    'success': False,
                    'error': str(e)
                }
        
        return queries_result
    
    def test_connection(self, db_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        测试数据库连接
        
        Args:
            db_info: 数据库连接信息
        
        Returns:
            连接测试结果
        """
        connector = DatabaseConnector(
            host=db_info.get('host'),
            port=db_info.get('port', 1521),
            service_name=db_info.get('service_name'),
            username=db_info.get('username'),
            password=db_info.get('password'),
            mode=db_info.get('mode', 'normal')
        )
        
        if connector.connect():
            is_valid = connector.test_connection()
            connector.close()
            
            if is_valid:
                return {
                    'status': 'success',
                    'message': '✓ 连接测试成功',
                    'code': 'CONNECTION_OK'
                }
            else:
                return {
                    'status': 'error',
                    'message': '✗ 连接无效',
                    'code': 'CONNECTION_INVALID'
                }
        else:
            return {
                'status': 'error',
                'message': f'✗ 连接失败: {connector.connect_error}',
                'code': 'CONNECTION_ERROR'
            }
    
    def get_sql_templates(self) -> Dict[str, Any]:
        """获取所有SQL模板"""
        return self.sql_manager.get_template_list()
    
    def update_sql_template(self, template_key: str, 
                           sql: str = None,
                           name: str = None,
                           description: str = None) -> Dict[str, Any]:
        """更新SQL模板"""
        if self.sql_manager.update_template(template_key, sql, name, description):
            return {
                'status': 'success',
                'message': f'✓ 模板 {template_key} 已更新',
                'code': 'TEMPLATE_UPDATED'
            }
        else:
            return {
                'status': 'error',
                'message': f'✗ 更新模板失败: {template_key}',
                'code': 'TEMPLATE_UPDATE_FAILED'
            }
    
    def add_sql_template(self, template_key: str, sql: str,
                        name: str = None,
                        description: str = None) -> Dict[str, Any]:
        """添加SQL模板"""
        if self.sql_manager.add_template(template_key, sql, name, description):
            return {
                'status': 'success',
                'message': f'✓ 新模板已添加: {template_key}',
                'code': 'TEMPLATE_ADDED'
            }
        else:
            return {
                'status': 'error',
                'message': f'✗ 添加模板失败: {template_key}',
                'code': 'TEMPLATE_ADD_FAILED'
            }
    
    def delete_sql_template(self, template_key: str) -> Dict[str, Any]:
        """删除SQL模板"""
        if self.sql_manager.delete_template(template_key):
            return {
                'status': 'success',
                'message': f'✓ 模板已删除: {template_key}',
                'code': 'TEMPLATE_DELETED'
            }
        else:
            return {
                'status': 'error',
                'message': f'✗ 删除模板失败: {template_key}',
                'code': 'TEMPLATE_DELETE_FAILED'
            }
    
    def reset_sql_templates(self) -> Dict[str, Any]:
        """恢复所有模板为默认值"""
        if self.sql_manager.reset_to_defaults():
            return {
                'status': 'success',
                'message': '✓ 所有模板已重置为默认值',
                'code': 'TEMPLATES_RESET'
            }
        else:
            return {
                'status': 'error',
                'message': '✗ 重置模板失败',
                'code': 'TEMPLATES_RESET_FAILED'
            }
