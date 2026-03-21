# 🚀 快速参考指南

## 30 秒快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动应用
python main.py

# 浏览器自动打开 http://127.0.0.1:5000
```

## 常用命令

### 验证环境

```bash
# 检查跨平台兼容性（本地）
python check_compatibility.py

# 输出：✓ 所有检查通过
```

### 本地开发

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python main.py

# 退出应用：按 Ctrl+C
```

### 打包构建（本地）

```bash
# 安装 PyInstaller
pip install PyInstaller

# 使用配置文件构建
pyinstaller ToolBox.spec

# 输出在 dist/ 目录
# - dist/ToolBox (macOS)
# - dist/ToolBox.exe (Windows)
# - dist/toolbox (Linux)
```

### 提交和部署

```bash
# 提交代码
git add .
git commit -m "Your commit message"
git push origin main

# 自动触发 GitHub Actions
# 工作流自动执行：
# 1. 兼容性测试
# 2. Windows 构建
# 3. Linux 构建  
# 4. macOS 构建

# 在 GitHub Actions 中下载可执行文件
```

## 文件位置

### 核心文件

| 文件 | 作用 |
|------|------|
| `main.py` | 应用启动入口 |
| `config.py` | 配置文件 |
| `requirements.txt` | 依赖清单 |
| `ToolBox.spec` | PyInstaller 配置 |

### 应用代码

| 目录 | 内容 |
|------|------|
| `app/` | Flask 应用（routes.py）|
| `backend/modules/` | 业务逻辑（ping、excel、sqlite）|
| `templates/` | HTML 模板 |
| `static/` | CSS、JavaScript、资源 |

### 自动化

| 文件 | 作用 |
|------|------|
| `.github/workflows/` | GitHub Actions 工作流 |
| `check_compatibility.py` | 本地验证脚本 |

### 文档

| 文档 | 内容 |
|------|------|
| `README.md` | 项目说明 |
| `CI_CD_GUIDE.md` | CI/CD 使用指南 |
| `GITHUB_ACTIONS_SETUP.md` | GitHub Actions 配置 |
| `IMPLEMENTATION_SUMMARY.md` | 实现细节 |
| `COMPLETION_REPORT.md` | 完成报告 |

## 文件修改位置

### 修改代码

**前端页面：** `templates/modules/`
**样式表：** `static/css/modules/`
**脚本：** `static/js/modules/`
**后端逻辑：** `backend/modules/`

### 修改配置

**应用设置：** `config.py`
**Flask 工厂：** `app/__init__.py`
**路由：** `app/routes.py`
**依赖：** `requirements.txt`

## GitHub Actions 工作流

### 工作流视图

访问：`https://github.com/YOUR_USERNAME/YOUR_REPO/actions`

### 下载构建产物

1. 进入 Actions 标签页
2. 选择工作流（如 "Build Windows Executable"）
3. 点击最新运行
4. 展开 "Artifacts" 部分
5. 下载 `windows-executable-py3.x` （等等）

### 查看工作流日志

1. 进入 Actions 标签页
2. 选择工作流
3. 点击最新运行
4. 展开各个步骤查看日志

## 平台特定信息

### Windows

**运行应用：**
```bash
ToolBox.exe
```

**Ping 命令格式：**
```
ping -n 1 -w 1000 8.8.8.8
```

### Linux

**运行应用：**
```bash
chmod +x toolbox
./toolbox
```

**Ping 命令格式：**
```
ping -c 1 -W 1000 8.8.8.8
```

### macOS

**运行应用：**
```bash
chmod +x ToolBox
./ToolBox
```

**Ping 命令格式：**
```
ping -c 1 -W 1000 8.8.8.8
```

## 支持的 Python 版本

- Python 3.9 ✅
- Python 3.10 ✅
- Python 3.11 ✅

## 依赖包版本

```
Flask==2.3.3
openpyxl==3.1.2
Werkzeug==2.3.7
PyInstaller==5.13.2
```

## 常见问题

### Q: 如何修改应用配置？
**A:** 编辑 `config.py`，修改 HOST、PORT、DEBUG 等设置。

### Q: 如何添加新页面？
**A:** 
1. 创建 HTML 文件在 `templates/modules/`
2. 添加 CSS 文件在 `static/css/modules/`
3. 添加 JS 文件在 `static/js/modules/`
4. 在 `app/routes.py` 添加路由

### Q: 如何验证本地兼容性？
**A:** 运行 `python check_compatibility.py`

### Q: GitHub Actions 构建失败？
**A:** 查看 Actions 日志，通常是依赖问题。检查 `requirements.txt` 是否正确。

### Q: 如何下载构建的可执行文件？
**A:** 
1. 进入 GitHub Repositories → Actions
2. 选择工作流 → 最新运行
3. 展开 "Artifacts" → 下载

### Q: 可执行文件有多大？
**A:** 约 100-150 MB（包含 Python 运行时和所有依赖）

## 资源链接

### 官方文档
- [Flask 文档](https://flask.palletsprojects.com/)
- [GitHub Actions 文档](https://docs.github.com/en/actions)
- [PyInstaller 文档](https://pyinstaller.org/)

### 本项目文档
- [CI/CD 使用指南](CI_CD_GUIDE.md)
- [GitHub Actions 设置](GITHUB_ACTIONS_SETUP.md)
- [实现总结](IMPLEMENTATION_SUMMARY.md)
- [完成报告](COMPLETION_REPORT.md)

## 更新日志

### v1.0.0 (2024-03-21)
- ✅ 实现跨平台兼容性
- ✅ 设置 GitHub Actions CI/CD
- ✅ 创建自动化构建工作流
- ✅ 完整文档和验证工具

---

**需要帮助？** 查看完整文档或检查兼容性脚本：
```bash
python check_compatibility.py
```
