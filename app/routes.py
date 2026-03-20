"""应用路由模块"""
import os
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, send_file, current_app
from excel_reader import allowed_file, read_excel_to_list, get_excel_sheet_names
from sqlite_writer import write_to_sqlite

# 创建蓝图
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

# ============ 页面路由 ============

@main_bp.route('/')
def index():
    """首页"""
    return render_template('index.html', page='home')


@main_bp.route('/department/<dept_type>')
def department(dept_type):
    """关于作者页面"""
    # 只有鸽子屋显示关于作者
    if dept_type == 'pigeon':
        dept = {
            'name': '关于',
            'image': 'pigeon.webp',
            'members': [
                {
                    'name': 'Aglarevv',
                    'title': '开发者 & 创意设计师',
                    'info': '一位热爱数据和程序设计的开发者。本工具是为了简化Excel到SQLite的数据转换流程而创建的。我致力于创建高效、易用的数据处理工具，帮助用户节省时间和提高工作效率。在闲暇时间，我喜欢探索新的技术栈和开源项目。'
                }
            ]
        }
        return render_template('index.html', page='department', dept=dept, dept_type=dept_type)
    else:
        # 其他类型返回首页
        return redirect(url_for('main.index'))


@main_bp.route('/excel-to-sqlite', methods=['GET', 'POST'])
def excel_to_sqlite():
    """Excel转SQLite转换页面"""
    sqlite_file = ""
    is_success = False
    file_path = ""
    empty_col_count = 0

    if request.method == 'POST':
        try:
            file = request.files['excel_file']
            sheet_name = request.form['sheet_name'].strip()
            table_name = request.form['table_name'].strip()
            sqlite_file = request.form['sqlite_file'].strip()

            if not file or not allowed_file(file.filename):
                flash('请选择有效的Excel文件', 'error')
                return redirect(url_for('main.excel_to_sqlite'))
            if not sheet_name:
                flash('请选择Sheet', 'error')
                return redirect(url_for('main.excel_to_sqlite'))
            if not sqlite_file.endswith('.db'):
                flash('文件名必须以 .db 结尾', 'error')
                return redirect(url_for('main.excel_to_sqlite'))

            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)

            # 读取并过滤空列
            headers, data, empty_col_count = read_excel_to_list(file_path, sheet_name_or_index=sheet_name)

            sqlite_abs_path = os.path.join(current_app.config['BASE_DIR'], sqlite_file)
            write_to_sqlite(sqlite_abs_path, table_name, headers, data)

            # 转换成功后显示排除的空列数量提示
            if len(headers) > 26 or empty_col_count > 0:
                msg = f"转换完成！原表共{len(headers)+empty_col_count}列，已过滤{empty_col_count}个空列，保留{len(headers)}列"
                flash(msg, 'info')
            else:
                flash('转换完成！', 'success')
            
            is_success = True

        except ValueError as e:
            # 捕获表名冲突错误
            flash(str(e), 'error')
        except Exception as e:
            flash(f'转换失败：{str(e)}', 'error')
        finally:
            if not is_success and os.path.exists(file_path):
                os.remove(file_path)

    # 返回当前sqlite_file供下载链接使用
    return render_template('index.html', page='convert', sqlite_file=sqlite_file)


@main_bp.route('/download/<filename>')
def download_file(filename):
    """文件下载"""
    try:
        # 拼接文件的绝对路径
        file_path = os.path.join(current_app.config['BASE_DIR'], filename)
        # 校验文件是否存在
        if not os.path.exists(file_path):
            flash(f'文件不存在：{filename}', 'error')
            return redirect(url_for('main.excel_to_sqlite'))
        # 发送文件
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )
    except Exception as e:
        flash(f'下载失败：{str(e)}', 'error')
        return redirect(url_for('main.excel_to_sqlite'))


# ============ API 路由 ============

@main_bp.route('/get-sheet-names', methods=['POST'])
def get_sheet_names():
    """获取Excel sheet列表 (API 端点)"""
    try:
        file = request.files['excel_file']
        if not file or not allowed_file(file.filename):
            return jsonify({"code": 1, "msg": "请选择有效的Excel文件"}), 400
        
        # 保存临时文件
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        
        # 获取sheet名称列表
        sheet_names = get_excel_sheet_names(file_path)
        
        # 清理临时文件
        os.remove(file_path)
        
        return jsonify({"code": 0, "data": sheet_names}), 200
    except Exception as e:
        return jsonify({"code": 1, "msg": f"获取sheet失败：{str(e)}"}), 500

