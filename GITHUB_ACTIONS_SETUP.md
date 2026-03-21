# GitHub Actions 设置说明

## 快速开始

### 第一步：初始化 Git 仓库并推送到 GitHub

1. **在本地初始化 Git 仓库**（如果还没有做过）：
```bash
cd /Users/aglarevv/Documents/python_project/box
git init
git add .
git commit -m "Initial commit: Full modularized application with CI/CD"
```

2. **创建远程仓库**：
   - 访问 https://github.com/new
   - 创建新仓库（例如 `python_project/box` 或 `ToolBox`）
   - 不要初始化 README、.gitignore 或 license（我们已经有了）

3. **连接本地仓库到远程**：
```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### 第二步：验证工作流自动执行

1. 访问：`https://github.com/YOUR_USERNAME/YOUR_REPO/actions`
2. 应该看到自动触发的工作流：
   - ✓ Test Compatibility
   - ✓ Build Windows Executable
   - ✓ Build Linux Executable
   - ✓ Build macOS Executable

3. 等待所有工作流完成（通常 5-15 分钟）

## 工作流详解

### 已配置的工作流文件

```
.github/workflows/
├── test-compatibility.yml      # 跨平台兼容性测试
├── build-windows.yml           # Windows .exe 构建
├── build-linux.yml             # Linux 二进制构建
├── build-macos.yml             # macOS 应用构建
```

### 工作流触发方式

所有工作流在以下情况自动触发：

1. **推送代码到主要分支**
   ```bash
   git push origin main
   git push origin develop
   ```

2. **创建 Pull Request**
   - 当 PR 针对 main、master 或 develop 分支时

3. **手动触发**（可在 GitHub 界面上进行）
   - Actions 标签页 → 选择工作流 → "Run workflow"

## 工作流细节

### test-compatibility.yml

**目的：** 验证代码跨平台兼容性

**运行环境：**
- Windows Latest, macOS Latest, Ubuntu Latest（并行）
- Python 3.9, 3.10, 3.11（每个环境上[矩阵构建）

**检查项：**
1. ✓ 依赖包安装
2. ✓ 模块导入测试
3. ✓ 代码语法检查
4. ✓ 内置兼容性检查脚本
5. ✓ 平台特定命令测试

**预期输出：**
- 成功：所有环境返回绿色 ✓
- 失败：任何红色 ✗ 都会导致工作流失败，需修复代码

### build-windows.yml

**目的：** 构建 Windows 可执行文件

**输出产物：** `ToolBox.exe`

**下载方式：**
1. Actions → Build Windows Executable → 最新运行
2. 向下滚动到 "Artifacts"
3. 下载 `windows-executable-py3.x`（选择要下载的 Python 版本）
4. 解压并运行 rar

### build-linux.yml

**目的：** 构建 Linux 二进制文件

**输出产物：** `toolbox` 可执行文件

**使用方式：**
```bash
# 下载后，在 Linux 上
chmod +x toolbox
./toolbox
```

### build-macos.yml

**目的：** 构建 macOS 应用程序

**输出产物：** `ToolBox` 可执行文件

**使用方式：**
```bash
# 下载后，在 macOS 上
chmod +x ToolBox
./ToolBox
```

## 监控和调试

### 查看工作流状态

1. **快速查看**：
   - 在 GitHub 仓库主页上看到最新提交旁边的小圆圈
   - 绿色 ✓ = 成功，红色 ✗ = 失败

2. **详细查看**：
   - 点击小圆圈或访问 `/actions` 页面
   - 选择工作流 → 选择运行 → 查看日志

### 常见问题排查

**工作流失败：Windows 找不到图标**
- ✓ 已处理：脚本会自动回退到无图标构建
- 无需手动干预

**工作流失败：导入错误**
- 检查 `requirements.txt` 是否包含所有依赖
- 在本地运行 `check_compatibility.py` 验证

**工作流超时**
- 通常不会发生（超时设置为 20 分钟）
- 如果发生，检查网络或 GitHub 服务状态

## GitHub Actions 配置参考

### 环境变量（可选）

编辑 `.github/workflows/build-*.yml`，可添加环境变量：

```yaml
env:
  PYTHON_VERSION: '3.10'
  APP_NAME: 'ToolBox'
```

### 添加通知（可选）

编辑工作流文件，在末尾添加：

```yaml
- name: Notify on failure
  if: failure()
  uses: actions/github-script@v6
  with:
    script: |
      github.rest.issues.createComment({
        issue_number: context.issue.number,
        owner: context.repo.owner,
        repo: context.repo.repo,
        body: '❌ Build failed! Check the logs.'
      })
```

### 定时构建（可选）

在工作流的 `on:` 部分添加：

```yaml
on:
  schedule:
    - cron: '0 2 * * *'  # 每天 UTC 2AM 构建
```

## 自动发布流程（进阶）

### 添加自动 Release

创建 `.github/workflows/release.yml`：

```yaml
name: Create Release

on:
  push:
    tags:
      - 'v*'

jobs:
  create-release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: ncipollo/release-action@v1
        with:
          artifactErrorsFailBuild: true
          title: Release ${{ github.ref_name }}
```

使用方法：
```bash
git tag v1.0.0
git push origin v1.0.0
```

## 安全最佳实践

### 保护主要分支

在 GitHub 仓库设置中：

1. Settings → Branches
2. 添加分支保护规则（Branch protection rules）
3. 要求 CI 检查通过才能合并

```
main: Require CI checks to pass
└── All workflow checks must pass
    ├── Test Compatibility
    ├── Build Windows Executable
    ├── Build Linux Executable
    └── Build macOS Executable
```

### 凭证和密钥

- **不要提交敏感信息**到 GitHub
- 使用 GitHub Secrets 存储 API 密钥（如果需要）
- `.gitignore` 已配置排除 `.env` 文件

## 性能优化

### 加速构建

1. **启用工作流缓存**：
   ```yaml
   - name: Cache pip dependencies
     uses: actions/cache@v3
     with:
       path: ~/.cache/pip
       key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
   ```

2. **条件执行**：
   ```yaml
   - name: Build only if tests pass
     if: success()
     run: pyinstaller ToolBox.spec
   ```

## 成本管理（GitHub Actions 免费额度）

- **GitHub 免费计划**：
  - 每月 2000 分钟（所有工作流）
  - Ubuntu：1 个 vCPU（免费）
  - Windows/macOS：收费端口（商业需谨慎）

- **优化建议**：
  - macOS 构建可按需禁用（如果不需要）
  - 只在主分支执行完整构建
  - 功能分支只运行快速测试

## 参考资源

- [GitHub Actions 官方文档](https://docs.github.com/en/actions)
- [PyInstaller 官方文档](https://pyinstaller.org/)
- [Flask 部署指南](https://flask.palletsprojects.com/deployment/)
- [跨平台 Python 开发](https://docs.python.org/3/library/platform.html)

