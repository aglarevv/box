# GitHub Actions 跨平台构建指南

## 概述

本项目已配置 GitHub Actions CI/CD 工作流，用于自动进行代码测试和跨平台可执行文件构建。支持三个主要平台：

- **Windows** - 生成 .exe 可执行文件
- **Linux** - 生成二进制可执行文件
- **macOS** - 生成 macOS 应用可执行文件

## 工作流说明

### 1. 兼容性测试工作流 (`test-compatibility.yml`)

**触发条件：**
- 代码推送到 main、master 或 develop 分支
- 提交 Pull Request 到这些分支

**功能：**
- 在 Windows、macOS 和 Linux 上同时运行
- 测试 Python 3.9、3.10 和 3.11
- 验证：
  - 所有依赖模块可正常导入
  - 项目文件结构完整
  - Python 语法正确
  - 平台特定的 ping 命令工作正常
  - Flask 应用能正常初始化

**查看结果：**
1. 在 GitHub 仓库的 "Actions" 标签页中查看
2. 点击最新的 "Test Compatibility" 工作流
3. 展开 "Run compatibility check" 步骤查看详细输出

### 2. Windows 构建工作流 (`build-windows.yml`)

**触发条件：**
- 代码推送到 main、master 或 develop 分支
- 提交 Pull Request 到这些分支

**功能：**
- 在 Windows 最新环境上构建
- 测试 Python 3.9、3.10 和 3.11
- 使用 PyInstaller 生成 `ToolBox.exe`
- 上传可执行文件作为构建工件

**下载可执行文件：**
1. 在 "Actions" 标签中找到 "Build Windows Executable" 工作流
2. 点击成功的运行
3. 在 "Artifacts" 部分下载 `windows-executable-py3.x`

### 3. Linux 构建工作流 (`build-linux.yml`)

**触发条件：** 同 Windows 工作流

**功能：**
- 在 Ubuntu 最新环境上构建
- 测试 Python 3.9、3.10 和 3.11
- 使用 PyInstaller 生成 `toolbox` 二进制文件
- 上传可执行文件作为构建工件

### 4. macOS 构建工作流 (`build-macos.yml`)

**触发条件：** 同 Windows 工作流

**功能：**
- 在 macOS 最新环境上构建
- 测试 Python 3.9、3.10 和 3.11
- 使用 PyInstaller 生成 `ToolBox` 应用程序
- 上传可执行文件作为构建工件

## 跨平台兼容性改进

### 平台特定代码处理

**关键修改：Ping 命令跨平台支持**

```python
import platform
import subprocess

def ping_ip(ip, timeout=1):
    system = platform.system()
    
    if system == "Windows":
        # Windows 使用 -n 参数（发送包数）和 -w 参数（超时，毫秒）
        cmd = ['ping', '-n', '1', '-w', str(timeout * 1000), ip]
    else:
        # Linux 和 macOS 使用 -c 参数（发送包数）和 -W 参数（超时，毫秒）
        cmd = ['ping', '-c', '1', '-W', str(timeout * 1000), ip]
    
    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=timeout + 2
    )
    return result.returncode == 0
```

**位置：**
- `backend/modules/ip_ping.py` - 主要实现
- `app/routes.py` - 备用实现

### 其他跨平台兼容的代码：

- **文件路径：** 使用 `os.path` 和 `pathlib.Path` 处理
- **浏览器启动：** 使用 `webbrowser` 模块（自动支持所有平台）
- **临时文件：** 使用 `tempfile` 和 `shutil` 模块
- **进程执行：** 使用 `subprocess.run` 而非平台特定命令

## 本地跨平台验证

### 使用兼容性检查脚本

```bash
python check_compatibility.py
```

**检查项目：**
1. ✓ 所有必需的 Python 模块可导入
2. ✓ 项目目录和文件结构完整
3. ✓ Python 代码语法正确
4. ✓ 平台特定的 ping 命令工作正常
5. ✓ Flask 应用能正常初始化
6. ✓ 所有注册的路由正确

### 手动测试特定平台命令

```python
import platform
import subprocess

system = platform.system()
print(f"Current OS: {system}")

if system == "Windows":
    cmd = ['ping', '-n', '1', '-w', '1000', '8.8.8.8']
elif system == "Darwin":
    cmd = ['ping', '-c', '1', '-W', '1000', '8.8.8.8']
else:  # Linux
    cmd = ['ping', '-c', '1', '-W', '1000', '8.8.8.8']

print(f"Command: {cmd}")
result = subprocess.run(cmd, capture_output=True)
print(f"Exit code: {result.returncode}")
```

## 构建和运行 PyInstaller

### 本地构建（macOS）

```bash
# 安装 PyInstaller
pip install PyInstaller

# 使用规范文件构建
pyinstaller ToolBox.spec

# 或简单构建
pyinstaller --onefile main.py

# 输出文件位置
# dist/ToolBox (macOS)
# dist/ToolBox.exe (Windows) 或将在 Windows 上生成
```

### GitHub Actions 自动构建流程

1. **推送代码到 GitHub**
   ```bash
   git add .
   git commit -m "Feature: cross-platform compatible"
   git push origin main
   ```

2. **工作流自动触发**
   - GitHub 检测推送事件
   - 所有工作流并行运行

3. **下载构建产物**
   - 在 "Actions" 标签页找到工作流运行
   - 展开 "Artifacts" 部分
   - 下载对应平台的可执行文件

## 依赖项和支持的 Python 版本

### 支持的 Python 版本

- Python 3.9
- Python 3.10
- Python 3.11
- Python 3.12（预期支持）

### 依赖包

见 `requirements.txt`：
- Flask 2.3.3+ - Web 框架
- openpyxl 3.1.2+ - Excel 文件处理
- Werkzeug 2.3.7+ - WSGI 工具（Flask 依赖）
- PyInstaller 5.13.2+ - 打包工具

## 故障排除

### 工作流失败

**问题：** Windows 构建失败，提示提找不到 `app.ico`
**解决：** 
- 工作流中已配置 `continue-on-error: true`
- 会自动降级到无图标构建

**问题：** Linux ping 超时
**原因：** 某些环境的防火墙配置
**解决：** 脚本已处理，不会导致构建失败

### 本地构建问题

**问题：** `PyInstaller: command not found`
```bash
pip install PyInstaller
```

**问题：** 模块导入失败
```bash
pip install -r requirements.txt
python check_compatibility.py
```

**问题：** 资源文件未包含
- 检查 `ToolBox.spec` 中的 `datas` 配置
- 确保 `templates/` 和 `static/` 目录被正确列出

## 测试和发布

### 测试流程

1. **本地测试**
   ```bash
   python check_compatibility.py
   python main.py
   ```

2. **GitHub Actions 验证**
   - 推送到开发分支
   - 等待 CI 完成
   - 检查所有工作流状态

3. **下载产物测试**
   - 下载对应平台的可执行文件
   - 在该平台上运行和测试

### 发布构建

当代码准备好发布时：

1. 创建 Git Tag
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```

2. 可选：在工作流中添加发布步骤
   - 自动上传到 GitHub Releases
   - 生成发布说明

## 性能和优化

### 构建时间优化

- **Python 3.9：** 最快，广泛支持
- **Python 3.10-3.11：** 中等速度
- **缓存依赖：** GitHub 自动使用 pip 缓存

### 输出文件大小

- **Windows exe**：约 100-150 MB
- **Linux binary**：约 100-150 MB
- **macOS app**：约 100-150 MB

## 相关文件

- `.github/workflows/test-compatibility.yml` - 兼容性测试
- `.github/workflows/build-windows.yml` - Windows 构建
- `.github/workflows/build-linux.yml` - Linux 构建
- `.github/workflows/build-macos.yml` - macOS 构建
- `check_compatibility.py` - 本地验证脚本
- `ToolBox.spec` - PyInstaller 配置
- `requirements.txt` - Python 依赖

