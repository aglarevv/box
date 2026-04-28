# -*- coding: utf-8 -*-
"""
Oracle检查功能 - Flask路由
"""

from flask import Blueprint, request, jsonify, send_file, render_template
import logging
import os
from backend.modules.oracle_check import OracleInspector
from backend.license_manager import get_license_manager

logger = logging.getLogger(__name__)

# 创建蓝图
oracle_bp = Blueprint('oracle', __name__, url_prefix='/api/oracle')

# 全局检查器实例
_inspector = None

def get_inspector():
    """获取检查器实例（单例）"""
    global _inspector
    if _inspector is None:
        _inspector = OracleInspector()
    return _inspector


# ======================== 许可证信息接口 ========================

@oracle_bp.route('/license-info', methods=['GET'])
def get_license_info():
    """获取ToolBox许可证信息"""
    try:
        license_manager = get_license_manager()
        info = license_manager.get_license_info()
        
        return jsonify({
            'code': 'SUCCESS',
            'data': info
        })
    
    except Exception as e:
        logger.error(f"获取许可证信息失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


# ======================== 数据库检查接口 ========================

@oracle_bp.route('/test-connection', methods=['POST'])
def test_connection():
    """
    测试数据库连接
    
    请求体：
    {
        'host': '192.168.1.1',
        'port': 1521,
        'service_name': 'orcl',              
        'username': 'system',
        'password': 'oracle',
        'mode': 'sysdba'               # 可选
    }
    """
    try:
        db_info = request.json
        
        # 验证必要字段
        required_fields = ['host', 'port', 'service_name', 'username', 'password']
        missing_fields = [f for f in required_fields if f not in db_info]
        if missing_fields:
            return jsonify({
                'code': 'MISSING_FIELDS',
                'message': f'缺少必要字段: {", ".join(missing_fields)}'
            }), 400
        
        
        inspector = get_inspector()
        result = inspector.test_connection(db_info)
        
        if result['code'] == 'CONNECTION_OK':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"连接测试出错: {e}")
        return jsonify({
            'code': 'SERVER_ERROR',
            'message': f'服务器错误: {str(e)}'
        }), 500

@oracle_bp.route('/inspect', methods=['POST'])
def inspect_database():
    """
    执行数据库检查
    
    请求体：
    {
        'host': '192.168.1.1',
        'port': 1521,
        'service_name': 'orcl',
        'username': 'system',
        'password': 'oracle',
        'mode': 'sysdba',              # 可选
        'report_type': 'word'          # 可选：'word'或'excel'
    }
    """
    try:
        db_info = request.json
        report_type = db_info.pop('report_type', 'word')
        
        # 验证必要字段
        required_fields = ['host', 'port', 'service_name', 'username', 'password']
        missing_fields = [f for f in required_fields if f not in db_info]
        if missing_fields:
            return jsonify({
                'status': 'error',
                'code': 'MISSING_FIELDS',
                'message': f'缺少必要字段: {", ".join(missing_fields)}'
            }), 400
        
        
        inspector = get_inspector()
        result = inspector.inspect(db_info, report_type)
        
        if result['status'] == 'success':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"检查过程出错: {e}")
        return jsonify({
            'status': 'error',
            'code': 'CHECK_ERROR',
            'message': f'服务器错误: {str(e)}'
        }), 500


@oracle_bp.route('/download-report/<report_name>', methods=['GET'])
def download_report(report_name):
    """
    下载生成的报告文件
    
    Args:
        report_name: 报告文件名
    """
    try:
        # 防止路径遍历攻击
        if '..' in report_name or '/' in report_name or '\\' in report_name:
            return jsonify({'error': '非法的文件名'}), 400
        
        # 使用绝对路径
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        report_path = os.path.join(base_dir, 'backend', 'reports', report_name)
        
        logger.debug(f"尝试下载报告: {report_path}")
        
        if not os.path.exists(report_path):
            logger.error(f"报告文件不存在: {report_path}")
            return jsonify({'error': '文件不存在'}), 404
        
        return send_file(report_path, as_attachment=True)
    
    except Exception as e:
        logger.error(f"下载报告失败: {e}")
        return jsonify({'error': '下载失败'}), 500


# ======================== SQL模板管理接口 ========================

@oracle_bp.route('/templates', methods=['GET'])
def get_templates():
    """获取所有SQL模板"""
    try:
        inspector = get_inspector()
        templates = inspector.get_sql_templates()
        return jsonify({
            'code': 'SUCCESS',
            'data': templates
        })
    except Exception as e:
        logger.error(f"获取模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


@oracle_bp.route('/templates/<template_key>', methods=['GET'])
def get_template(template_key):
    """获取单个SQL模板"""
    try:
        inspector = get_inspector()
        template = inspector.sql_manager.get_template(template_key)
        
        if template:
            return jsonify({
                'code': 'SUCCESS',
                'data': template
            })
        else:
            return jsonify({
                'code': 'NOT_FOUND',
                'message': f'模板不存在: {template_key}'
            }), 404
    
    except Exception as e:
        logger.error(f"获取模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


@oracle_bp.route('/templates/<template_key>', methods=['PUT'])
def update_template(template_key):
    """
    更新SQL模板
    
    请求体：
    {
        'sql': '新的SQL语句',
        'name': '新的模板名称',
        'description': '新的模板描述'
    }
    """
    try:
        data = request.json
        inspector = get_inspector()
        
        result = inspector.update_sql_template(
            template_key,
            sql=data.get('sql'),
            name=data.get('name'),
            description=data.get('description')
        )
        
        if result['code'] == 'TEMPLATE_UPDATED':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"更新模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


@oracle_bp.route('/templates', methods=['POST'])
def add_template():
    """
    添加新SQL模板
    
    请求体：
    {
        'key': '模板键',
        'sql': 'SQL语句',
        'name': '模板名称',
        'description': '模板描述'
    }
    """
    try:
        data = request.json
        inspector = get_inspector()
        
        # 验证必要字段
        if 'key' not in data or 'sql' not in data:
            return jsonify({
                'code': 'MISSING_FIELDS',
                'message': '缺少必要字段: key, sql'
            }), 400
        
        result = inspector.add_sql_template(
            data['key'],
            data['sql'],
            name=data.get('name'),
            description=data.get('description')
        )
        
        if result['code'] == 'TEMPLATE_ADDED':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"添加模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


@oracle_bp.route('/templates/<template_key>', methods=['DELETE'])
def delete_template(template_key):
    """删除SQL模板"""
    try:
        inspector = get_inspector()
        result = inspector.delete_sql_template(template_key)
        
        if result['code'] == 'TEMPLATE_DELETED':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"删除模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


@oracle_bp.route('/templates/reset', methods=['POST'])
def reset_templates():
    """恢复所有模板为默认值"""
    try:
        inspector = get_inspector()
        result = inspector.reset_sql_templates()
        
        if result['code'] == 'TEMPLATES_RESET':
            return jsonify(result)
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"重置模板失败: {e}")
        return jsonify({
            'code': 'ERROR',
            'message': str(e)
        }), 500


# ======================== 前端页面 ========================

@oracle_bp.route('/page', methods=['GET'])
def oracle_page():
    """返回Oracle检查页面"""
    return render_template('modules/oracle_check.html')


@oracle_bp.route('/templates-page', methods=['GET'])
def sql_templates_page():
    """返回SQL模板管理页面"""
    return render_template('modules/oracle_templates.html')
