# 项目结构说明

## 🎯 项目概览

**ToolBox 鸽子屋工具箱** - 一个跨平台 Flask 应用，提供 Excel 转换、批量 Ping 等功能。支持 Windows、Linux 和 macOS 运行，并通过 GitHub Actions 实现自动化构建和部署。

### 核心特性

- ✅ **跨平台兼容** - Windows、Linux、macOS 完全支持
- ✅ **自动化构建** - GitHub Actions CI/CD 工作流
- ✅ **自动打包** - PyInstaller 生成可执行文件
- ✅ **模块化设计** - 清晰的代码组织结构
- ✅ **生产就绪** - 完整的测试和验证流程

## 📁 文件树结构

```
box/
├── .github/
│   └── workflows/                # GitHub Actions 工作流
│       ├── test-compatibility.yml # 跨平台兼容性测试
│       ├── build-windows.yml      # Windows 构建
│       ├── build-linux.yml        # Linux 构建
│       └── build-macos.yml        # macOS 构建
├── app/                          # Flask应用模块
│   ├── __init__.py               # 应用工厂 (create_app)
│   └── routes.py                 # 所有路由处理（跨平台）
├── backend/
│   └── modules/                  # 后端业务模块
│       ├── excel_reader.py       # Excel 文件读取
│       ├── sqlite_writer.py      # SQLite 数据库写入
│       └── ip_ping.py            # IP ping 检测（跨平台）
├── static/                       # 静态资源
│   ├── css/
│   │   ├── common.css            # 通用样式
│   │   └── modules/              # 模块特定样式
│   ├── js/
│   │   └── modules/              # 模块特定脚本
│   └── assets/                   # 图片资源
├── templates/
│   ├── index.html                # 主页面
│   └── modules/                  # 功能模块页面
├── config.py                     # 应用配置
├── main.py                       # 应用启动入口
├── requirements.txt              # Python 依赖
├── ToolBox.spec                  # PyInstaller 打包配置
├── check_compatibility.py        # 本地兼容性检查脚本
├── CI_CD_GUIDE.md               # CI/CD 使用指南
├── GITHUB_ACTIONS_SETUP.md      # GitHub Actions 配置指南
└── IMPLEMENTATION_SUMMARY.md    # 实现总结文档
```

## 🎯 核心模块说明

### 1. **app/__init__.py** - Flask应用工厂
- 创建Flask应用实例
- 配置应用设置 (SECRET_KEY, UPLOAD_FOLDER, MAX_CONTENT_LENGTH, BASE_DIR)
- 禁用Werkzeug日志
- 注册蓝图

### 2. **app/routes.py** - 路由处理
划分为两个蓝图：

#### 主页面路由 (main_bp)
- `GET /` - 首页
- `GET /department/<dept_type>` - 关于作者页面 (只支持'pigeon')
- `GET/POST /excel-to-sqlite` - 转换页面
- `GET /download/<filename>` - 文件下载
- `POST /get-sheet-names` - 获取Excel sheet列表 (API)

#### API蓝图 (api_bp)
- 预留用于未来扩展

### 3. **static/css/style.css** - 样式表
提取自 index.html 的所有 CSS 代码：
- CSS变量定义
- 基础样式重置
- 布局样式
- 组件样式 (卡片、按钮、表单等)
- 响应式设计

### 4. **static/js/main.js** - 脚本处理
提取自 index.html 的所有 JavaScript 代码：
- 标签页切换逻辑
- Excel文件选择和Sheet加载
- 表单提交和进度条处理
- 表单验证

### 5. **templates/index.html** - 主模板
- 移除内联CSS，改为外部引用
- 移除内联JavaScript，改为外部引用
- 保留所有HTML结构和Jinja2模板逻辑

### 6. **main.py** - 应用启动
- 简化后的启动文件
- 导入和创建Flask应用
- 自动打开浏览器
- 清理临时文件

## 🚀 快速开始

### 本地运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 验证跨平台兼容性
python check_compatibility.py

# 3. 启动应用
python main.py
```

### GitHub Actions 自动构建

1. **推送代码到 GitHub**
   ```bash
   git push origin main
   ```

2. **自动触发工作流**
   - ✓ 跨平台兼容性测试（Windows、macOS、Linux）
   - ✓ Windows .exe 构建
   - ✓ Linux 二进制构建
   - ✓ macOS 应用构建

3. **下载可执行文件**
   - 访问 GitHub Repositories → Actions
   - 选择工作流运行 → 下载构建产物

## 🔄 跨平台兼容性

### 平台支持

| 功能 | Windows | Linux | macOS |
|------|---------|-------|-------|
| 本地运行 | ✅ | ✅ | ✅ |
| 可执行文件 | .exe | 二进制 | 应用 |
| Ping 检测 | ✅ | ✅ | ✅ |
| Excel 处理 | ✅ | ✅ | ✅ |
| SQLite 数据库 | ✅ | ✅ | ✅ |

### 平台特定优化

**Ping 命令自适应**
```python
import platform

if platform.system() == "Windows":
    cmd = ['ping', '-n', '1', '-w', '1000', ip]
else:  # Linux/macOS
    cmd = ['ping', '-c', '1', '-W', '1000', ip]
```

位置：
- `backend/modules/ip_ping.py`（主实现）
- `app/routes.py`（备用实现）

### 本地验证

使用内置的兼容性检查脚本验证应用在当前平台的就绪状态：

```bash
python check_compatibility.py
```

输出示例：
```
✓ 模块导入检查
✓ 项目文件结构
✓ Python 代码语法
✓ Ping 命令兼容性
✓ Flask 应用初始化
✓ 所有检查通过！应用已准备好部署
```

## 🔧 自动化构建工作流

### 工作流配置

#### 1️⃣ 兼容性测试工作流
- **文件：** `.github/workflows/test-compatibility.yml`
- **运行平台：** Windows、macOS、Linux（3 个并行）
- **Python 版本：** 3.9、3.10、3.11
- **检查内容：** 依赖、语法、平台兼容性、应用初始化

#### 2️⃣ Windows 构建工作流  
- **文件：** `.github/workflows/build-windows.yml`
- **输出：** `ToolBox.exe`
- **涵盖 Python 版本：** 3.9、3.10、3.11

#### 3️⃣ Linux 构建工作流
- **文件：** `.github/workflows/build-linux.yml`
- **输出：** `toolbox`（Linux 二进制）
- **涵盖 Python 版本：** 3.9、3.10、3.11

#### 4️⃣ macOS 构建工作流
- **文件：** `.github/workflows/build-macos.yml`
- **输出：** `ToolBox`（macOS 应用）
- **涵盖 Python 版本：** 3.9、3.10、3.11

### 详细文档

- 📖 [CI/CD 使用指南](CI_CD_GUIDE.md) - 工作流详解和故障排除
- 📖 [GitHub Actions 配置指南](GITHUB_ACTIONS_SETUP.md) - 完整设置说明

## 🚀 运行应用

### 方式 1：Python 直接运行

## 📦 优势

1. **解耦性强** - CSS、JavaScript、路由独立管理
2. **可维护性高** - 文件职责明确，易于理解和修改
3. **可扩展性好** - 容易添加新的蓝图、路由、样式
4. **模块化设计** - 遵循Flask最佳实践
5. **缩小初始加载** - 静态文件可单独缓存和CDN部署

## � 运行应用

### 方式 1：Python 直接运行

```bash
# 安装依赖
pip install -r requirements.txt

# 启动应用
python main.py
```

### 方式 2：使用可执行文件

**Windows**
```bash
ToolBox.exe
```

**Linux**
```bash
chmod +x toolbox
./toolbox
```

**macOS**
```bash
chmod +x ToolBox
./ToolBox
```

## 📦 依赖包

详见 `requirements.txt`：
- Flask 2.3.3+ - Web 框架
- openpyxl 3.1.2+ - Excel 文件处理
- Werkzeug 2.3.7+ - WSGI 工具（Flask 依赖）
- PyInstaller 5.13.2+ - 打包工具

## 📝 开发指南

### 项目结构
编辑 `static/css/style.css`

### 添加新脚本
编辑或扩展 `static/js/main.js`，或创建新的 JS 模块，然后在 `index.html` 中引入

### 添加新路由
在 `app/routes.py` 中添加新的路由处理函数到相应的蓝图

### 修改Flask配置
编辑 `app/__init__.py` 中的工厂函数

## 🔧 PyInstaller 打包

构建规范已在 `build.spec` 中定义，包括：
- static 文件夹打包
- 模板文件夹打包
- 跨平台支持

## ✨ 后续计划

- [ ] 添加更多API端点到 `api_bp`
- [ ] 创建数据库模型文件 (models.py)
- [ ] 添加工具类文件 (utils.py)
- [ ] 组织静态资源到子文件夹 (css/components/, js/modules/)
- [ ] 添加单元测试 (tests/)
