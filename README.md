# 项目结构说明

## 📁 文件树结构

```
box/
├── app/                          # Flask应用模块
│   ├── __init__.py               # 应用工厂 (create_app)
│   └── routes.py                 # 所有路由处理
├── static/                       # 静态资源
│   ├── css/
│   │   └── style.css             # 主样式表
│   ├── js/
│   │   └── main.js               # 主JavaScript文件
│   ├── assets/                   # 图片资源 (tank.png, tool.png, pigeon.webp等)
├── templates/
│   └── index.html                # 单页应用模板
├── config.py                     # 配置文件
├── excel_reader.py               # Excel读取模块
├── sqlite_writer.py              # SQLite写入模块
├── main.py                       # 应用启动入口
└── build.spec                    # PyInstaller配置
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

## 🚀 运行应用

```bash
python main.py
```

## 📦 优势

1. **解耦性强** - CSS、JavaScript、路由独立管理
2. **可维护性高** - 文件职责明确，易于理解和修改
3. **可扩展性好** - 容易添加新的蓝图、路由、样式
4. **模块化设计** - 遵循Flask最佳实践
5. **缩小初始加载** - 静态文件可单独缓存和CDN部署

## 📝 开发指南

### 添加新样式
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
