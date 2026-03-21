# ============================================================================》
# Flask 应用初始化文件
# 功能：创建并配置 Flask 应用实例
# ============================================================================》

import os
import sys
import logging
from flask import Flask
from config import SECRET_KEY, UPLOAD_FOLDER, MAX_CONTENT_LENGTH, HOST, PORT, DEBUG


def create_app():
    """
    工厂函数：创建并配置 Flask 应用
    
    支持：
    - 源代码运行（本地开发）
    - PyInstaller 打包运行（onefile 模式）
    
    返回值：
        Flask: 配置完成的 Flask 应用实例
    """
    
    # ======================== 目录配置 ========================
    # 检测是否使用 PyInstaller 打包
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的环境
        BASE_DIR = sys._MEIPASS
    else:
        # 源代码运行环境
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 指定模板和静态文件目录（使用绝对路径以支持 PyInstaller 打包）
    TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    
    # ======================== Flask 应用初始化 ========================
    app = Flask(__name__, 
                template_folder=TEMPLATE_DIR,  # 模板目录
                static_folder=STATIC_DIR,      # 静态文件目录
                static_url_path='/static')     # 静态文件 URL 前缀
    
    # ======================== 应用配置 ========================
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
    app.config['BASE_DIR'] = BASE_DIR
    
    # ======================== 日志配置 ========================
    # 禁用 Flask 启动提示信息（生产环境）
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    app.logger.setLevel(logging.ERROR)
    
    # ======================== 注册蓝图 ========================
    from app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
