# ============================================================================》
# 应用路由模块
# 功能：处理所有 HTTP 请求、渲染页面、提供 API 接口
# ============================================================================》

import os
import sys
import re
import subprocess
import platform
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, send_file, current_app

# 添加项目根目录到 Python 路径（支持导入后端模块）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入后端模块
from backend.modules.excel_reader import allowed_file, read_excel_to_list, get_excel_sheet_names
from backend.modules.sqlite_writer import write_to_sqlite
from backend.modules.ip_ping import extract_ips_from_file, ping_ip, write_result_to_file
from backend.modules.excel_sorter import sort_excel_file, sort_pasted_data, parse_pasted_data
from backend.modules.port_parser import process_port_data
from backend.modules.hj import process_arp_data
from backend.modules.hj import process_arp_data

# ======================== 蓝图创建 ========================
main_bp = Blueprint('main', __name__)  # 主蓝图（处理所有业务逻辑）


# ======================== 首页路由 ========================

@main_bp.route('/')
def index():
    """
    首页路由
    
    返回值：
        str: 渲染后的 HTML 页面（首页）
    """
    return render_template('index.html', page='home')


@main_bp.route('/department/<dept_type>')
def department(dept_type):
    """
    部门/关于页面路由
    
    参数：
        dept_type (str): 部门类型
        
    返回值：
        str: 渲染后的 HTML 页面
    """
    # 只有鸽子屋显示关于作者信息
    if dept_type == 'pigeon':
        dept = {
            'name': '关于',
            'image': 'pigeon.webp',
            'members': [
                {
                    'name': 'Aglarevv',
                    'title': '开发者 & 创意设计师',
                    'info': '一位热爱数据和程序设计的开发者。本工具是为了简化Excel到SQLite的数据转换流程而创建的。'
                }
            ]
        }
        return render_template('index.html', page='department', dept=dept, dept_type=dept_type)
    else:
        # 其他类型返回首页
        return redirect(url_for('main.index'))


@main_bp.route('/excel-to-sqlite', methods=['GET', 'POST'])
def excel_to_sqlite():
    """
    Excel 转 SQLite 功能页面
    
    GET：显示转换页面
    POST：处理文件上传和转换
    
    流程：
    1. 接收 Excel 文件、Sheet 名称、表名、输出数据库文件名
    2. 验证文件格式
    3. 读取 Excel 数据
    4. 写入 SQLite 数据库
    5. 提供下载链接
    
    返回值：
        str: 渲染后的 HTML 页面
    """
    sqlite_file = ""
    is_success = False
    file_path = ""
    empty_col_count = 0

    if request.method == 'POST':
        try:
            # 获取表单数据
            file = request.files['excel_file']
            sheet_name = request.form['sheet_name'].strip()
            table_name = request.form['table_name'].strip()
            sqlite_file = request.form['sqlite_file'].strip()

            # ======================== 数据验证 ========================
            # 检查文件是否有效
            if not file or not allowed_file(file.filename):
                flash('请选择有效的 Excel 文件', 'error')
                return redirect(url_for('main.excel_to_sqlite'))
            
            # 检查 sheet 是否已选择
            if not sheet_name:
                flash('请选择 Sheet', 'error')
                return redirect(url_for('main.excel_to_sqlite'))
            
            # 检查数据库文件名是否以 .db 结尾
            if not sqlite_file.endswith('.db'):
                flash('文件名必须以 .db 结尾', 'error')
                return redirect(url_for('main.excel_to_sqlite'))

            # ======================== 文件处理 ========================
            # 保存上传的文件到临时目录
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)

            # 读取 Excel 数据并过滤空列
            headers, data, empty_col_count = read_excel_to_list(file_path, sheet_name_or_index=sheet_name)

            # 写入 SQLite 数据库
            sqlite_abs_path = os.path.join(current_app.config['BASE_DIR'], sqlite_file)
            write_to_sqlite(sqlite_abs_path, table_name, headers, data)

            # ======================== 成功提示 ========================
            # 转换成功后显示统计信息
            if len(headers) > 26 or empty_col_count > 0:
                msg = f"转换完成！原表共 {len(headers)+empty_col_count} 列，已过滤 {empty_col_count} 个空列，保留 {len(headers)} 列"
                flash(msg, 'info')
            else:
                flash('转换完成！', 'success')
            
            is_success = True

        except ValueError as e:
            # 捕获表名冲突错误
            flash(str(e), 'error')
        except Exception as e:
            # 捕获其他错误
            flash(f'转换失败：{str(e)}', 'error')
        finally:
            # 清理临时文件（如果转换失败）
            if not is_success and os.path.exists(file_path):
                os.remove(file_path)

    # 返回模块化模板
    return render_template('modules/excel_convert.html', sqlite_file=sqlite_file)


@main_bp.route('/batch-ping')
def batch_ping():
    """
    批量 Ping 功能页面
    
    返回值：
        str: 渲染后的 HTML 页面（批量 Ping）
    """
    return render_template('modules/batch_ping.html')


@main_bp.route('/excel-sort', methods=['GET', 'POST'])
def excel_sort():
    """
    Excel 排序功能页面
    
    GET：显示排序页面
    POST：处理排序请求
    
    返回值：
        str: 渲染后的 HTML 页面
    """
    result = None
    headers = []
    data = []

    if request.method == 'POST':
        try:
            sort_type = request.form.get('sort_type')
            sort_columns = request.form.getlist('sort_columns')
            ascending = request.form.get('ascending', 'true') == 'true'

            # 转换列索引为整数
            sort_columns = [int(col) for col in sort_columns if col.isdigit()]

            if sort_type == 'upload':
                # 文件上传排序
                file = request.files.get('excel_file')
                sheet_name = request.form.get('sheet_name', '').strip()

                if not file or not allowed_file(file.filename):
                    flash('请选择有效的 Excel 文件', 'error')
                    return redirect(url_for('main.excel_sort'))

                if not sheet_name:
                    flash('请选择 Sheet', 'error')
                    return redirect(url_for('main.excel_sort'))

                # 保存临时文件
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)

                try:
                    headers, data = sort_excel_file(file_path, sheet_name, sort_columns, ascending)
                    result = 'success'
                finally:
                    if os.path.exists(file_path):
                        os.remove(file_path)

            elif sort_type == 'paste':
                # 粘贴内容排序
                pasted_data = request.form.get('pasted_data', '').strip()

                if not pasted_data:
                    flash('请输入要排序的数据', 'error')
                    return redirect(url_for('main.excel_sort'))

                result_data = sort_pasted_data(pasted_data, sort_columns, ascending)
                if result_data:
                    headers, data = result_data
                    result = 'success'
                else:
                    flash('数据格式不正确，请检查粘贴的内容', 'error')
                    return redirect(url_for('main.excel_sort'))

            else:
                flash('请选择排序方式', 'error')
                return redirect(url_for('main.excel_sort'))

        except Exception as e:
            flash(f'排序失败：{str(e)}', 'error')

    return render_template('modules/excel_sort.html', result=result, headers=headers, data=data)


@main_bp.route('/port-parser', methods=['GET', 'POST'])
def port_parser():
    """
    端口信息解析功能页面

    GET：显示解析页面
    POST：处理解析请求

    返回值：
        str: 渲染后的 HTML 页面
    """
    result = None
    headers = []
    data = []

    if request.method == 'POST':
        try:
            source_type = request.form.get('source_type')
            selected_columns = request.form.getlist('columns')

            if not selected_columns:
                flash('请至少选择一个数据列', 'error')
                return redirect(url_for('main.port_parser'))

            if source_type == 'text':
                # 直接输入文本
                text_content = request.form.get('text_content', '').strip()
                if not text_content:
                    flash('请输入端口信息文本', 'error')
                    return redirect(url_for('main.port_parser'))

                headers, data = process_port_data('text', text_content, selected_columns)
                result = 'success'

            elif source_type == 'file':
                # 文件上传
                file = request.files.get('port_file')
                if not file or not file.filename.endswith('.txt'):
                    flash('请选择有效的TXT文件', 'error')
                    return redirect(url_for('main.port_parser'))

                # 保存临时文件
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)

                try:
                    headers, data = process_port_data('file', file_path, selected_columns)
                    result = 'success'
                finally:
                    if os.path.exists(file_path):
                        os.remove(file_path)

            else:
                flash('请选择数据来源方式', 'error')
                return redirect(url_for('main.port_parser'))

        except Exception as e:
            flash(f'解析失败：{str(e)}', 'error')

    return render_template('modules/port_parser.html', result=result, headers=headers, data=data)


@main_bp.route('/hj', methods=['GET', 'POST'])
def hj():
    """
    ARP 信息解析功能页面

    GET：显示解析页面
    POST：处理解析请求

    返回值：
        str: 渲染后的 HTML 页面
    """
    result = None
    headers = []
    data = []

    if request.method == 'POST':
        try:
            source_type = request.form.get('source_type')

            if source_type == 'text':
                # 直接输入文本
                text_content = request.form.get('text_content', '').strip()
                if not text_content:
                    flash('请输入 ARP 信息文本', 'error')
                    return redirect(url_for('main.hj'))

                headers, data = process_arp_data('text', text_content)
                result = 'success'

            elif source_type == 'file':
                # 文件上传
                file = request.files.get('arp_file')
                if not file or not file.filename.endswith('.txt'):
                    flash('请选择有效的TXT文件', 'error')
                    return redirect(url_for('main.hj'))

                # 保存临时文件
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)

                try:
                    headers, data = process_arp_data('file', file_path)
                    result = 'success'
                finally:
                    if os.path.exists(file_path):
                        os.remove(file_path)

            else:
                flash('请选择数据来源方式', 'error')
                return redirect(url_for('main.hj'))

        except Exception as e:
            flash(f'解析失败：{str(e)}', 'error')

    return render_template('modules/hj.html', result=result, headers=headers, data=data)


@main_bp.route('/download/<filename>')
def download_file(filename):
    """
    文件下载接口
    
    参数：
        filename (str): 要下载的文件名
        
    返回值：
        file: 下载文件流
    """
    try:
        # 拼接文件的绝对路径
        file_path = os.path.join(current_app.config['BASE_DIR'], filename)
        
        # 校验文件是否存在
        if not os.path.exists(file_path):
            flash(f'文件不存在：{filename}', 'error')
            return redirect(url_for('main.excel_to_sqlite'))
        
        # 发送文件给客户端
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )
    except Exception as e:
        flash(f'下载失败：{str(e)}', 'error')
        return redirect(url_for('main.excel_to_sqlite'))



# ======================== API 路由 ========================

@main_bp.route('/get-sheet-names', methods=['POST'])
def get_sheet_names():
    """
    获取 Excel 文件的 Sheet 列表（API 端点）
    
    请求体：
        excel_file (file): Excel 文件
        
    返回值：
        JSON: {"code": 0, "data": [sheet_names]} 或错误信息
    """
    try:
        # 获取上传的文件
        file = request.files['excel_file']
        if not file or not allowed_file(file.filename):
            return jsonify({"code": 1, "msg": "请选择有效的 Excel 文件"}), 400
        
        # 保存临时文件
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        
        try:
            # 获取 sheet 名称列表
            sheet_names = get_excel_sheet_names(file_path)
            return jsonify({"code": 0, "data": sheet_names}), 200
        finally:
            # 清理临时文件
            if os.path.exists(file_path):
                os.remove(file_path)
    
    except Exception as e:
        return jsonify({"code": 1, "msg": f"获取 sheet 失败：{str(e)}"}), 500


@main_bp.route('/get-sort-sheet-names', methods=['POST'])
def get_sort_sheet_names():
    """
    获取 Excel 文件的 Sheet 列表（用于排序页面）
    
    请求体：
        excel_file (file): Excel 文件
        
    返回值：
        JSON: {"code": 0, "data": [sheet_names]} 或错误信息
    """
    try:
        # 获取上传的文件
        file = request.files['excel_file']
        if not file or not allowed_file(file.filename):
            return jsonify({"code": 1, "msg": "请选择有效的 Excel 文件"}), 400
        
        # 保存临时文件
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        
        try:
            # 获取 sheet 名称列表
            sheet_names = get_excel_sheet_names(file_path)
            return jsonify({"code": 0, "data": sheet_names}), 200
        finally:
            # 清理临时文件
            if os.path.exists(file_path):
                os.remove(file_path)
    
    except Exception as e:
        return jsonify({"code": 1, "msg": f"获取 sheet 失败：{str(e)}"}), 500


@main_bp.route('/get-excel-headers', methods=['POST'])
def get_excel_headers():
    """
    获取 Excel 文件指定 sheet 的表头
    
    请求体：
        excel_file (file): Excel 文件
        sheet_name (str): sheet 名称
        
    返回值:
        JSON: {"code": 0, "data": [headers]} 或错误信息
    """
    try:
        file = request.files.get('excel_file')
        sheet_name = request.form.get('sheet_name', '').strip()

        if not file or not allowed_file(file.filename):
            return jsonify({"code": 1, "msg": "请选择有效的 Excel 文件"}), 400

        if not sheet_name:
            return jsonify({"code": 1, "msg": "请选择 Sheet"}), 400

        # 保存临时文件
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)

        try:
            headers, _, _ = read_excel_to_list(file_path, sheet_name)
            return jsonify({"code": 0, "data": headers}), 200
        finally:
            if os.path.exists(file_path):
                os.remove(file_path)

    except Exception as e:
        return jsonify({"code": 1, "msg": f"获取表头失败：{str(e)}"}), 500


# ============ Ping 功能 API ============

def extract_ips_from_text(text):
    """从文本中提取IP地址"""
    ip_pattern = re.compile(
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.'
        r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)'
    )
    seen_ips = set()
    valid_ips = []
    
    for line in text.split('\n'):
        clean_line = re.sub(r'[^0-9\.]', '', line.strip())
        if clean_line:
            line_ips = ip_pattern.findall(clean_line)
            for ip in line_ips:
                if ip not in seen_ips and len(ip.split('.')) == 4:
                    seen_ips.add(ip)
                    valid_ips.append(ip)
    
    return valid_ips


def ping_ip(ip, timeout=1):
    """
    执行ping命令，返回是否在线（跨平台支持）
    
    支持平台：
    - Windows：使用 ping -n 1 -w {timeout*1000} {ip}
    - Linux/macOS：使用 ping -c 1 -W {timeout*1000} {ip}
    """
    try:
        # 获取操作系统类型
        system = platform.system()
        
        # 根据不同的操作系统使用不同的 ping 命令
        if system == "Windows":
            # Windows ping 命令
            cmd = ['ping', '-n', '1', '-w', str(timeout * 1000), ip]
        else:
            # Linux 和 macOS ping 命令
            cmd = ['ping', '-c', '1', '-W', str(timeout * 1000), ip]
        
        # 执行 ping 命令
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout + 2
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        return False
    except Exception as e:
        return False


@main_bp.route('/api/ping-ips', methods=['POST'])
def api_ping_ips():
    """批量Ping API - 处理IP列表并进行ping测试"""
    try:
        data = request.get_json()
        ip_input = data.get('ip_input', '').strip()
        timeout = int(data.get('timeout', 1))
        
        if not ip_input:
            return jsonify({"code": 1, "msg": "请输入IP地址"}), 400
        
        # 提取IP地址
        ips = extract_ips_from_text(ip_input)
        
        if not ips:
            return jsonify({"code": 1, "msg": "未找到有效的IP地址"}), 400
        
        # 执行ping测试
        online_ips = []
        offline_ips = []
        results = []
        
        for ip in ips:
            is_online = ping_ip(ip, timeout)
            if is_online:
                online_ips.append(ip)
            else:
                offline_ips.append(ip)
            
            results.append({
                'ip': ip,
                'status': '在线' if is_online else '离线',
                'is_online': is_online
            })
        
        return jsonify({
            "code": 0,
            "msg": "Ping完成",
            "data": {
                "total": len(ips),
                "online_count": len(online_ips),
                "offline_count": len(offline_ips),
                "results": results,
                "online_ips": online_ips,
                "offline_ips": offline_ips
            }
        }), 200
    
    except ValueError:
        return jsonify({"code": 1, "msg": "超时时间必须为数字"}), 400
    except Exception as e:
        return jsonify({"code": 1, "msg": f"执行ping失败：{str(e)}"}), 500


# ======================== 批量 Ping API 端点 ========================

@main_bp.route('/batch-ping-api', methods=['POST'])
def batch_ping_api():
    """
    批量 Ping API - 处理批量 Ping 请求
    
    支持两种输入模式：
    1. 文件上传：发送 multipart/form-data（含文件）
    2. 直接输入：发送 form 数据（含 IP 文本）
    
    请求体（文件）：
        ip_file (file): IP 地址文件
        timeout (int): 超时时间
        
    请求体（直接输入）：
        ip_text (str): IP 地址文本
        timeout (int): 超时时间
        
    返回值：
        JSON: {"code": 0, "ips": [...], "timeout": ...} 或错误信息
    """
    try:
        # 获取超时时间配置
        timeout = request.form.get('timeout', '1')
        try:
            timeout = int(timeout)
        except ValueError:
            timeout = 1
        
        ips = []
        
        # 方式 1: 文件上传
        if 'ip_file' in request.files:
            file = request.files['ip_file']
            if file and file.filename:
                file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
                file.save(file_path)
                
                try:
                    # 使用后端模块提取 IP
                    ips = extract_ips_from_file(file_path)
                finally:
                    # 清理临时文件
                    if os.path.exists(file_path):
                        os.remove(file_path)
        
        # 方式 2: 直接输入 IP 文本
        elif 'ip_text' in request.form:
            ip_text = request.form.get('ip_text', '').strip()
            if ip_text:
                # 使用正则表达式提取 IP
                ip_pattern = re.compile(
                    r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.'
                    r'(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.(?:25[0-5]|2[0-4]\d|[01]?\d\d?)'
                )
                seen_ips = set()
                for line in ip_text.split('\n'):
                    clean_line = re.sub(r'[^0-9\.]', '', line.strip())
                    if clean_line:
                        line_ips = ip_pattern.findall(clean_line)
                        for ip in line_ips:
                            if ip not in seen_ips:
                                seen_ips.add(ip)
                                ips.append(ip)
        
        # 检查是否提取到 IP
        if not ips:
            return jsonify({"code": 1, "msg": "没有找到有效的 IP 地址"}), 400
        
        return jsonify({
            "code": 0,
            "ips": ips,
            "timeout": timeout
        }), 200
    
    except Exception as e:
        return jsonify({"code": 1, "msg": f"处理失败：{str(e)}"}), 500


@main_bp.route('/ping-single', methods=['POST'])
def ping_single():
    """
    单个 IP Ping 检测 API - 对单个 IP 进行 Ping 检测
    
    请求体（JSON）：
        ip (str): IP 地址
        timeout (int): 超时时间（秒）
        
    返回值：
        JSON: {"online": true/false} 或错误信息
    """
    try:
        data = request.get_json()
        ip = data.get('ip', '').strip()
        timeout = int(data.get('timeout', 1))
        
        if not ip:
            return jsonify({"online": False}), 200
        
        # 执行 Ping 检测
        is_online = ping_ip(ip, timeout)
        
        return jsonify({"online": is_online}), 200
    
    except Exception as e:
        # 错误情况下，认为离线
        return jsonify({"online": False}), 200

