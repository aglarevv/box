# -*- coding: utf-8 -*-
"""
SQL模板管理模块
功能：管理SQL查询模板，支持查看、修改、保存到数据库/文件
"""

import json
import os
from typing import Dict, Any, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SQLTemplateManager:
    """SQL模板管理器"""
    
    # 默认SQL模板
    DEFAULT_TEMPLATES = {
        'version': {
            'name': '数据库版本',
            'sql': 'SELECT * FROM v$version',
            'description': '查询Oracle数据库版本信息'
        },
        'createtime': {
            'name': '创建时间',
            'sql': 'SELECT created FROM v$database',
            'description': '查询数据库创建时间'
        },
        'database_overview': {
            'name': '数据库概览',
            'sql': 'SELECT name, dbid, db_unique_name, created, platform_name, log_mode FROM v$database',
            'description': '查询数据库基本信息'
        },
        'instance_info': {
            'name': '实例信息',
            'sql': 'SELECT instance_number, instance_name, host_name, version, startup_time, status FROM v$instance',
            'description': '查询实例信息'
        },
        'memory_usage': {
            'name': '内存使用',
            'sql': 'SELECT name, value FROM v$parameter WHERE name IN (\'%sga%\', \'%pga%\')',
            'description': '查询SGA和PGA内存配置'
        },
        'cpu_usage': {
            'name': 'CPU使用率',
            'sql': 'SELECT (SELECT value FROM v$parameter WHERE name = \'cpu_count\') as cpu_cores FROM dual',
            'description': '查询CPU核心数'
        },
        'db_size': {
            'name': '表空间使用',
            'sql': 'SELECT tablespace_name, ROUND(SUM(bytes)/1024/1024/1024, 2) as total_gb FROM dba_data_files GROUP BY tablespace_name',
            'description': '查询表空间使用情况'
        },
        'lock_info': {
            'name': '锁等待',
            'sql': 'SELECT * FROM v$lock WHERE block > 0',
            'description': '查询死锁和锁等待'
        },
        'tbtop10': {
            'name': '大表TOP10',
            'sql': 'SELECT owner, segment_name, ROUND(bytes/1024/1024, 2) as size_mb FROM (SELECT owner, segment_name, bytes FROM dba_segments WHERE segment_type = \'TABLE\' ORDER BY bytes DESC) WHERE ROWNUM <= 10',
            'description': '查询占用空间最大的10个表'
        }
    }
    
    def __init__(self, storage_path: str = None):
        """
        初始化SQL模板管理器
        
        Args:
            storage_path: SQL模板存储文件路径（JSON格式）
                         如果为None，则使用默认路径
        """
        if storage_path is None:
            # 使用默认路径：项目的data目录下
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            storage_path = os.path.join(base_dir, 'data', 'sql_templates.json')
        
        self.storage_path = storage_path
        self.templates = {}
        self._ensure_storage_dir()
        self._load_templates()
    
    def _ensure_storage_dir(self):
        """确保存储目录存在"""
        storage_dir = os.path.dirname(self.storage_path)
        if storage_dir and not os.path.exists(storage_dir):
            os.makedirs(storage_dir, exist_ok=True)
            logger.info(f"创建存储目录: {storage_dir}")
    
    def _load_templates(self):
        """从文件加载模板，如果文件不存在则使用默认模板"""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.templates = json.load(f)
                logger.info(f"✓ SQL模板已加载: {self.storage_path}")
            except Exception as e:
                logger.error(f"✗ 加载模板失败: {e}，使用默认模板")
                self.templates = self.DEFAULT_TEMPLATES.copy()
        else:
            self.templates = self.DEFAULT_TEMPLATES.copy()
            self._save_templates()
    
    def _save_templates(self):
        """保存模板到文件"""
        try:
            self._ensure_storage_dir()
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.templates, f, ensure_ascii=False, indent=2)
            logger.info(f"✓ 模板已保存到: {self.storage_path}")
            return True
        except Exception as e:
            logger.error(f"✗ 保存模板失败: {e}")
            return False
    
    def get_all_templates(self) -> Dict[str, Any]:
        """获取所有模板"""
        return self.templates
    
    def get_template(self, template_key: str) -> Dict[str, Any]:
        """
        获取单个模板
        
        Args:
            template_key: 模板键
        
        Returns:
            模板字典或None
        """
        return self.templates.get(template_key)
    
    def get_template_sql(self, template_key: str) -> str:
        """获取模板的SQL语句"""
        template = self.templates.get(template_key)
        if template and 'sql' in template:
            return template['sql']
        return None
    
    def update_template(self, template_key: str, sql: str = None, 
                       name: str = None, description: str = None) -> bool:
        """
        更新模板
        
        Args:
            template_key: 模板键
            sql: 新的SQL语句（可选）
            name: 新的模板名称（可选）
            description: 新的模板描述（可选）
        
        Returns:
            True：更新成功
            False：模板不存在或更新失败
        """
        if template_key not in self.templates:
            logger.warning(f"模板不存在: {template_key}")
            return False
        
        try:
            if sql:
                self.templates[template_key]['sql'] = sql
            if name:
                self.templates[template_key]['name'] = name
            if description:
                self.templates[template_key]['description'] = description
            
            # 记录更新时间
            self.templates[template_key]['last_updated'] = datetime.now().isoformat()
            
            self._save_templates()
            logger.info(f"✓ 模板已更新: {template_key}")
            return True
            
        except Exception as e:
            logger.error(f"✗ 更新模板失败: {e}")
            return False
    
    def add_template(self, template_key: str, sql: str, 
                    name: str = None, description: str = None) -> bool:
        """
        添加新模板
        
        Args:
            template_key: 新模板的键
            sql: SQL语句
            name: 模板名称
            description: 模板描述
        
        Returns:
            True：添加成功
            False：模板键已存在或添加失败
        """
        if template_key in self.templates:
            logger.warning(f"模板已存在: {template_key}")
            return False
        
        try:
            self.templates[template_key] = {
                'name': name or template_key,
                'sql': sql,
                'description': description or '',
                'created_at': datetime.now().isoformat()
            }
            
            self._save_templates()
            logger.info(f"✓ 新模板已添加: {template_key}")
            return True
            
        except Exception as e:
            logger.error(f"✗ 添加模板失败: {e}")
            return False
    
    def delete_template(self, template_key: str) -> bool:
        """
        删除模板
        
        Args:
            template_key: 模板键
        
        Returns:
            True：删除成功
            False：模板不存在或删除失败
        """
        if template_key not in self.templates:
            logger.warning(f"模板不存在: {template_key}")
            return False
        
        try:
            del self.templates[template_key]
            self._save_templates()
            logger.info(f"✓ 模板已删除: {template_key}")
            return True
            
        except Exception as e:
            logger.error(f"✗ 删除模板失败: {e}")
            return False
    
    def reset_to_defaults(self) -> bool:
        """重置所有模板为默认值"""
        try:
            self.templates = self.DEFAULT_TEMPLATES.copy()
            self._save_templates()
            logger.info("✓ 所有模板已重置为默认值")
            return True
        except Exception as e:
            logger.error(f"✗ 重置模板失败: {e}")
            return False
    
    def get_template_list(self) -> List[Dict[str, Any]]:
        """
        获取模板列表（用于网页显示）
        
        Returns:
            包含模板元数据的列表
        """
        template_list = []
        for key, template in self.templates.items():
            template_list.append({
                'key': key,
                'name': template.get('name', key),
                'description': template.get('description', ''),
                'sql': template.get('sql', ''),
                'created_at': template.get('created_at'),
                'last_updated': template.get('last_updated')
            })
        return template_list
    
    def validate_sql(self, sql: str) -> bool:
        """
        验证SQL语句的安全性（基础检查）
        
        Args:
            sql: 要验证的SQL语句
        
        Returns:
            True：SQL安全
            False：SQL包含危险操作
        """
        dangerous_keywords = ['DROP', 'DELETE', 'TRUNCATE', 'ALTER', 'CREATE']
        sql_upper = sql.upper().strip()
        
        for keyword in dangerous_keywords:
            if sql_upper.startswith(keyword):
                logger.warning(f"SQL包含危险操作: {keyword}")
                return False
        
        return True
