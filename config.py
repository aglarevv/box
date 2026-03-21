# ============================================================================》
# 应用配置文件 - 集中管理所有可配置项
# 用于：Web 服务、文件上传、数据库等参数配置
# ============================================================================》

import os
import sys
import tempfile

# ======================== Web 服务配置 ========================
HOST = "127.0.0.1"  # 服务监听地址
PORT = 5000         # 服务监听端口
SECRET_KEY = "excel2sqlite_tool_2026"  # Flask 会话密钥
DEBUG = False       # 调试模式（打包后设为 False）

# ======================== 文件上传配置 ========================
# 根据环境选择上传目录
def _get_upload_folder():
    """获取上传文件夹路径，处理权限问题"""
    # 默认: 相对路径
    default_folder = "temp_uploads"
    
    # 尝试在应用目录创建
    try:
        os.makedirs(default_folder, exist_ok=True)
        return default_folder
    except PermissionError:
        # 如果权限不足，使用系统临时目录
        temp_dir = os.path.join(tempfile.gettempdir(), "toolbox_uploads")
        try:
            os.makedirs(temp_dir, exist_ok=True)
            return temp_dir
        except Exception:
            # 最后的回退：使用系统临时目录
            return tempfile.gettempdir()

UPLOAD_FOLDER = _get_upload_folder()
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 上传文件大小限制（16MB）
ALLOWED_EXTENSIONS = {"xlsx"}   # 允许的文件扩展名

# ======================== 文件清理配置 ========================
CLEAN_UP_AFTER_CONVERT = True  # 转换后自动删除临时文件
