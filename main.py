"""应用启动入口"""
import os
import shutil
import webbrowser
from threading import Timer
from config import HOST, PORT, DEBUG, UPLOAD_FOLDER
from app import create_app

def open_browser():
    """自动打开浏览器"""
    webbrowser.open_new(f'http://{HOST}:{PORT}/')

def clean_temp_folder():
    """清理临时上传目录"""
    if os.path.exists(UPLOAD_FOLDER):
        shutil.rmtree(UPLOAD_FOLDER)

if __name__ == '__main__':
    # 创建Flask应用
    app = create_app()
    
    # 延迟打开浏览器（1秒后）
    Timer(1, open_browser).start()
    
    # 启动Web服务
    try:
        app.run(host=HOST, port=PORT, debug=DEBUG, use_reloader=False, use_debugger=False)
    finally:
        # 程序退出时清理临时目录
        clean_temp_folder()