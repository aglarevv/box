# 配置文件：集中管理所有可配置项，便于后续拓展
import os

# Web服务配置
HOST = "127.0.0.1"
PORT = 5000
SECRET_KEY = "excel2sqlite_tool_2026"
DEBUG = False  # 打包后设为False，减小体积

# 文件上传配置
UPLOAD_FOLDER = "temp_uploads"
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB上限
ALLOWED_EXTENSIONS = {"xlsx"}

# 临时文件清理：转换后自动删除上传的Excel
CLEAN_UP_AFTER_CONVERT = True

# 创建临时目录
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
