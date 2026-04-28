# -*- coding: utf-8 -*-
"""
检查结果分析模块
功能：分析数据库检查结果，生成健康状态评估和告警信息
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ResultAnalyzer:
    """检查结果分析器"""
    
    # 告警阈值
    THRESHOLDS = {
        'tablespace_urgent': 95,      # 表空间紧急扩容阈值（%）
        'tablespace_warning': 85,     # 表空间需要关注阈值（%）
        'memory_warning': 90,         # 内存告警阈值（%）
        'cpu_warning': 85,            # CPU告警阈值（%）
        'disk_warning': 90            # 磁盘告警阈值（%）
    }
    
    def __init__(self):
        """初始化分析器"""
        self.stats = {}
    
    def analyze(self, queries_result: Dict) -> Dict[str, Any]:
        """
        分析检查结果
        
        Args:
            queries_result: 查询结果字典，格式为：
            {
                'version': {'data': [...], 'success': True},
                'instance_info': {'data': [...], 'success': True},
                ...
            }
        
        Returns:
            分析后的统计信息字典
        """
        stats = {
            'health_status': 'normal',      # normal, warning, critical
            'health_desc': '数据库运行状态良好',
            'health_color': '#28a745',      # 绿色
            'alarm_count': 0,
            'critical_alarm': 0,
            'warning_alarm': 0,
            'tablespace_count': 0,
            'urgent_expansion': 0,          # 紧急扩容数（>95%）
            'need_attention': 0,            # 需要关注数（>85%）
            'lock_count': 0,
            'top_tables': [],
            'alarms': []                    # 具体告警列表
        }
        
        try:
            # 1. 分析数据库版本信息
            version_data = queries_result.get('version', {}).get('data', [])
            if version_data:
                stats['db_version'] = str(version_data[0][0]) if version_data[0] else 'Unknown'
            
            # 2. 分析实例信息
            instance_data = queries_result.get('instance_info', {}).get('data', [])
            if instance_data and len(instance_data[0]) >= 6:
                stats['instance_name'] = instance_data[0][1]
                stats['host_name'] = instance_data[0][2]
                stats['startup_time'] = str(instance_data[0][4])
            
            # 3. 分析表空间使用情况
            db_size_data = queries_result.get('db_size', {}).get('data', [])
            if db_size_data:
                stats['tablespace_count'] = len(db_size_data)
                tablespaces = []
                
                for ts in db_size_data:
                    if len(ts) >= 2:
                        ts_name = ts[0]
                        ts_size = float(ts[1]) if ts[1] else 0
                        
                        # 这里简化处理，实际应该计算使用率
                        # 假设查询结果中有使用率信息
                        tablespaces.append({
                            'name': ts_name,
                            'size': ts_size
                        })
                
                # 统计需要扩容的表空间
                # 注：这里是示例逻辑，实际需要根据查询结果调整
                stats['tablespaces'] = tablespaces
            
            # 4. 分析锁等待
            lock_data = queries_result.get('lock_info', {}).get('data', [])
            if lock_data and len(lock_data) > 0:
                stats['lock_count'] = len(lock_data)
                stats['critical_alarm'] += 1
                stats['alarms'].append({
                    'level': 'critical',
                    'title': '发现死锁/锁等待',
                    'message': f'当前存在 {len(lock_data)} 个锁等待'
                })
            
            # 5. 分析大表TOP 10
            tbtop10_data = queries_result.get('tbtop10', {}).get('data', [])
            if tbtop10_data:
                stats['top_tables'] = []
                for table in tbtop10_data[:10]:
                    if len(table) >= 3:
                        stats['top_tables'].append({
                            'owner': table[0],
                            'name': table[1],
                            'size_mb': float(table[2]) if table[2] else 0
                        })
            
            # 6. 检查权限不足的查询
            for key, result in queries_result.items():
                if not result.get('success') and key != 'version':
                    stats['warning_alarm'] += 1
                    stats['alarms'].append({
                        'level': 'warning',
                        'title': f'查询失败: {key}',
                        'message': '可能是权限不足，请使用SYSDBA模式连接'
                    })
            
            # 7. 判断整体健康状态
            stats['alarm_count'] = stats['critical_alarm'] + stats['warning_alarm']
            
            if stats['critical_alarm'] > 0:
                stats['health_status'] = 'critical'
                stats['health_desc'] = '⚠️ 发现严重问题，需要立即处理'
                stats['health_color'] = '#dc3545'  # 红色
            elif stats['warning_alarm'] > 0:
                stats['health_status'] = 'warning'
                stats['health_desc'] = '⚠️ 发现告警，需要关注'
                stats['health_color'] = '#ffc107'  # 黄色
            else:
                stats['health_status'] = 'normal'
                stats['health_desc'] = '✓ 数据库运行状态良好'
                stats['health_color'] = '#28a745'  # 绿色
            
            return stats
            
        except Exception as e:
            logger.error(f"✗ 分析结果失败: {e}")
            stats['health_status'] = 'error'
            stats['health_desc'] = f'分析过程出错: {str(e)}'
            stats['health_color'] = '#6c757d'  # 灰色
            return stats
    
    def get_health_summary(self, stats: Dict) -> Dict[str, Any]:
        """
        获取健康状态摘要（用于卡片显示）
        
        Args:
            stats: 分析后的统计信息
        
        Returns:
            摘要信息
        """
        return {
            'status': stats.get('health_status'),
            'title': self._get_status_title(stats.get('health_status')),
            'description': stats.get('health_desc'),
            'color': stats.get('health_color'),
            'alarm_count': stats.get('alarm_count'),
            'critical_count': stats.get('critical_alarm')
        }
    
    @staticmethod
    def _get_status_title(status: str) -> str:
        """获取状态标题"""
        status_map = {
            'normal': '✓ 状态正常',
            'warning': '⚠️ 有告警',
            'critical': '🔴 严重告警',
            'error': '❌ 检查失败'
        }
        return status_map.get(status, '未知状态')
