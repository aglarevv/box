"""Flask 应用初始化文件"""
import os
import logging
from flask import Flask
from config import SECRET_KEY, UPLOAD_FOLDER, MAX_CONTENT_LENGTH, HOST, PORT, DEBUG

def create_app():
    """工厂函数：创建并配置Flask应用"""
    
    # 获取脚本运行的绝对根目录
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # 初始化Flask应用（指定模板和静态文件目录 - 使用绝对路径以支持PyInstaller打包）
    TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    
    app = Flask(__name__, 
                template_folder=TEMPLATE_DIR, 
                static_folder=STATIC_DIR, 
                static_url_path='/static')
    
    # 应用配置
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
    app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
    app.config['BASE_DIR'] = BASE_DIR
    
    # 禁用Flask启动提示信息（生产环境）
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    app.logger.setLevel(logging.ERROR)
    
    # 注册蓝图
    from app.routes import main_bp
    app.register_blueprint(main_bp)
    
    return app
