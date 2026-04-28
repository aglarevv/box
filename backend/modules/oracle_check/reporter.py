# -*- coding: utf-8 -*-
"""
报告生成模块
功能：生成Word和Excel格式的数据库检查报告
"""

import os
import logging
from typing import Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, reports_dir: str = None):
        """
        初始化报告生成器
        
        Args:
            reports_dir: 报告保存目录
        """
        if reports_dir is None:
            # __file__ = /backend/modules/oracle_check/reporter.py
            # 需要向上4级目录到项目根目录
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            reports_dir = os.path.join(base_dir, 'backend', 'reports')
        
        self.reports_dir = reports_dir
        os.makedirs(reports_dir, exist_ok=True)
        logger.info(f"✓ 报告保存目录: {self.reports_dir}")
    
    def generate_word_report(self, db_info: Dict, 
                            queries_result: Dict, 
                            stats: Dict) -> tuple:
        """
        生成Word格式报告
        
        Args:
            db_info: 数据库连接信息
            queries_result: SQL查询结果
            stats: 分析统计数据
        
        Returns:
            (报告文件名, 成功标志, 错误信息)
        """
        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            
            doc = Document()
            
            # 添加标题
            title = doc.add_heading('Oracle数据库健康检查报告', 0)
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # 基本信息
            doc.add_heading('报告信息', level=1)
            table = doc.add_table(rows=4, cols=2)
            table.rows[0].cells[0].text = '数据库主机'
            table.rows[0].cells[1].text = db_info.get('host', 'N/A')
            table.rows[1].cells[0].text = '数据库服务'
            table.rows[1].cells[1].text = db_info.get('service_name', 'N/A')
            table.rows[2].cells[0].text = '检查时间'
            table.rows[2].cells[1].text = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            table.rows[3].cells[0].text = '报告版本'
            table.rows[3].cells[1].text = 'v1.0'
            
            # 健康评估
            doc.add_heading('健康评估', level=1)
            status_para = doc.add_paragraph()
            status_para.add_run('整体状态: ').bold = True
            status_run = status_para.add_run(stats.get('health_status', 'Unknown'))
            status_run.font.color.rgb = RGBColor(255, 0, 0) if stats.get('health_status') == 'critical' else RGBColor(0, 0, 0)
            
            doc.add_paragraph(f'状态描述: {stats.get("health_desc", "N/A")}')
            doc.add_paragraph(f'告警数量: {stats.get("alarm_count", 0)}')
            
            # 表空间信息
            if stats.get('tablespaces'):
                doc.add_heading('表空间信息', level=1)
                ts_table = doc.add_table(rows=len(stats['tablespaces']) + 1, cols=2)
                ts_table.rows[0].cells[0].text = '表空间名'
                ts_table.rows[0].cells[1].text = '大小(GB)'
                for idx, ts in enumerate(stats['tablespaces'], start=1):
                    ts_table.rows[idx].cells[0].text = ts.get('name', 'N/A')
                    ts_table.rows[idx].cells[1].text = f"{ts.get('size', 0):.2f}"
            
            # 大表TOP 10
            if stats.get('top_tables'):
                doc.add_heading('大表TOP 10', level=1)
                tbl = doc.add_table(rows=len(stats['top_tables']) + 1, cols=3)
                tbl.rows[0].cells[0].text = '所有者'
                tbl.rows[0].cells[1].text = '表名'
                tbl.rows[0].cells[2].text = '大小(MB)'
                for idx, tbl_info in enumerate(stats['top_tables'], start=1):
                    tbl.rows[idx].cells[0].text = tbl_info.get('owner', 'N/A')
                    tbl.rows[idx].cells[1].text = tbl_info.get('name', 'N/A')
                    tbl.rows[idx].cells[2].text = f"{tbl_info.get('size_mb', 0):.2f}"
            
            # 保存报告
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            host = db_info.get('host', 'unknown').replace('.', '_')
            report_name = f"oracle_report_{host}_{timestamp}.docx"
            report_path = os.path.join(self.reports_dir, report_name)
            
            doc.save(report_path)
            logger.info(f"✓ Word报告已生成: {report_path}")
            return report_name, True, None
            
        except ImportError:
            error_msg = "缺少python-docx库，请运行: pip install python-docx"
            logger.error(f"✗ {error_msg}")
            return None, False, error_msg
        except Exception as e:
            error_msg = f"生成Word报告失败: {str(e)}"
            logger.error(f"✗ {error_msg}")
            return None, False, error_msg
    
    def generate_excel_report(self, db_info: Dict,
                             queries_result: Dict,
                             stats: Dict) -> tuple:
        """
        生成Excel格式报告
        
        Args:
            db_info: 数据库连接信息
            queries_result: SQL查询结果
            stats: 分析统计数据
        
        Returns:
            (报告文件名, 成功标志, 错误信息)
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            
            wb = Workbook()
            ws = wb.active
            ws.title = "检查报告"
            
            # 样式定义
            header_fill = PatternFill(start_color="0066CC", end_color="0066CC", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            # 标题
            ws['A1'] = 'Oracle数据库健康检查报告'
            ws['A1'].font = Font(bold=True, size=14)
            ws.merge_cells('A1:D1')
            
            # 基本信息
            ws['A3'] = '数据库信息'
            ws['A3'].font = Font(bold=True)
            ws['A4'] = '主机'
            ws['B4'] = db_info.get('host', 'N/A')
            ws['A5'] = '服务名'
            ws['B5'] = db_info.get('service_name', 'N/A')
            ws['A6'] = '检查时间'
            ws['B6'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # 健康评估
            ws['A8'] = '健康评估'
            ws['A8'].font = Font(bold=True)
            ws['A9'] = '状态'
            ws['B9'] = stats.get('health_status', 'Unknown')
            ws['A10'] = '状态描述'
            ws['B10'] = stats.get('health_desc', 'N/A')
            ws['A11'] = '告警数量'
            ws['B11'] = stats.get('alarm_count', 0)
            
            # 表空间信息
            if stats.get('tablespaces'):
                ws['A13'] = '表空间信息'
                ws['A13'].font = Font(bold=True)
                ws['A14'] = '表空间名'
                ws['B14'] = '大小(GB)'
                ws['A14'].fill = header_fill
                ws['A14'].font = header_font
                ws['B14'].fill = header_fill
                ws['B14'].font = header_font
                
                for idx, ts in enumerate(stats['tablespaces'], start=15):
                    ws[f'A{idx}'] = ts.get('name', 'N/A')
                    ws[f'B{idx}'] = ts.get('size', 0)
            
            # 保存报告
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            host = db_info.get('host', 'unknown').replace('.', '_')
            report_name = f"oracle_report_{host}_{timestamp}.xlsx"
            report_path = os.path.join(self.reports_dir, report_name)
            
            wb.save(report_path)
            logger.info(f"✓ Excel报告已生成: {report_path}")
            return report_name, True, None
            
        except ImportError:
            error_msg = "缺少openpyxl库，请运行: pip install openpyxl"
            logger.error(f"✗ {error_msg}")
            return None, False, error_msg
        except Exception as e:
            error_msg = f"生成Excel报告失败: {str(e)}"
            logger.error(f"✗ {error_msg}")
            return None, False, error_msg
