# ============================================================================》
# 应用启动入口文件
# 功能：初始化 Flask 应用、打开浏览器、启动 Web 服务、清理临时文件
# 执行：python main.py 或打包后的 exe 文件
# ============================================================================》

import os
import shutil
import webbrowser
from threading import Timer
from config import HOST, PORT, DEBUG, UPLOAD_FOLDER
from app import create_app


def open_browser():
    """
    自动打开浏览器
    
    延迟 1 秒后打开浏览器，给后端服务充足的启动时间
    """
    webbrowser.open_new(f'http://{HOST}:{PORT}/')


def clean_temp_folder():
    """
    清理临时上传目录
    
    应用退出时删除所有临时文件，保持系统整洁
    """
    if os.path.exists(UPLOAD_FOLDER):
        shutil.rmtree(UPLOAD_FOLDER)


if __name__ == '__main__':
    # ======================== 应用初始化 ========================
    # 使用工厂函数创建 Flask 应用
    app = create_app()
    
    # ======================== 启动浏览器 ========================
    # 延迟 1 秒打开浏览器（给服务启动预留时间）
    Timer(1, open_browser).start()
    
    # ======================== 启动 Web 服务 ========================
    try:
        # 启动 Flask 开发或生产服务
        # use_reloader=False: 禁用自动重启（打包时必需）
        # use_debugger=False: 禁用调试器（生产环境）
        app.run(host=HOST, port=PORT, debug=DEBUG, use_reloader=False, use_debugger=False)
    finally:
        # ======================== 清理资源 ========================
        # 程序退出时自动清理临时目录
        clean_temp_folder()