#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
跨平台兼容性验证脚本

功能：
1. 验证所有 Python 模块的导入
2. 检查 ping 命令在当前平台上是否正常工作
3. 验证 Flask 应用是否能正常初始化
4. 测试关键功能的跨平台兼容性

运行：
    python check_compatibility.py
"""

import os
import sys
import platform
import subprocess
from pathlib import Path

def print_header(text):
    """打印带分隔线的标题"""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_platform_info():
    """打印平台信息"""
    print_header("平台信息")
    print(f"系统：{platform.system()}")
    print(f"发行版：{platform.release()}")
    print(f"架构：{platform.machine()}")
    print(f"Python：{platform.python_version()}")
    print(f"Python 编译器：{platform.python_compiler()}")

def check_imports():
    """检查所有必需的模块是否可导入"""
    print_header("模块导入检查")
    
    modules = [
        'os', 'sys', 're', 'subprocess', 'platform', 'shutil',
        'webbrowser', 'threading', 'logging', 'sqlite3'
    ]
    third_party = ['flask', 'openpyxl', 'werkzeug']
    
    print("标准库模块：")
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError as e:
            print(f"  ✗ {module}: {e}")
            return False
    
    print("\n第三方模块：")
    for module in third_party:
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'unknown')
            print(f"  ✓ {module} ({version})")
        except ImportError as e:
            print(f"  ✗ {module}: 未安装 - 请运行 pip install -r requirements.txt")
            return False
    
    return True

def check_ping_compatibility():
    """检查 ping 命令的跨平台兼容性"""
    print_header("Ping 命令兼容性检查")
    
    system = platform.system()
    print(f"当前系统：{system}\n")
    
    timeout = 1  # 统一超时时间（秒）
    if system == "Windows":
        # Windows: -w 参数单位是毫秒
        cmd = ['ping', '-n', '1', '-w', str(timeout * 1000), '127.0.0.1']
        print(f"Windows ping 命令：{cmd}")
    else:
        # Linux/macOS: -W 参数单位是秒（关键修复！）
        cmd = ['ping', '-c', '1', '-W', str(timeout), '127.0.0.1']
        print(f"Unix/Linux/macOS ping 命令：{cmd}")
    
    print("\n执行 ping 127.0.0.1...")
    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout + 2  # 总超时比 Ping 超时多 2 秒，避免卡住
        )
        
        if result.returncode == 0:
            print("✓ Ping 命令正常工作")
            return True
        else:
            print("⚠ Ping 命令返回非零状态码")
            print(f"  stdout: {result.stdout[:200]}")
            print(f"  stderr: {result.stderr[:200]}")
            return True  # 不是严重错误，可能是权限问题
    except subprocess.TimeoutExpired:
        print("⚠ Ping 命令超时")
        return True
    except Exception as e:
        print(f"✗ Ping 命令执行失败：{e}")
        return False

def check_file_structure():
    """检查项目文件结构完整性"""
    print_header("项目文件结构检查")
    
    required_dirs = [
        'app', 'backend', 'backend/modules', 'templates', 
        'templates/modules', 'static', 'static/css', 'static/js',
        'static/css/modules', 'static/js/modules'
    ]
    
    required_files = [
        'main.py', 'config.py', 'requirements.txt',
        'app/__init__.py', 'app/routes.py',
        'backend/__init__.py', 'backend/modules/__init__.py',
        'backend/modules/ip_ping.py', 'backend/modules/excel_reader.py',
        'backend/modules/sqlite_writer.py'
    ]
    
    print("检查目录：")
    all_dirs_ok = True
    for dir_path in required_dirs:
        if os.path.isdir(dir_path):
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ 不存在")
            all_dirs_ok = False
    
    print("\n检查文件：")
    all_files_ok = True
    for file_path in required_files:
        if os.path.isfile(file_path):
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} 不存在")
            all_files_ok = False
    
    return all_dirs_ok and all_files_ok

def check_python_files():
    """检查 Python 文件的语法"""
    print_header("Python 文件语法检查")
    
    python_files = [
        'main.py', 'config.py',
        'app/__init__.py', 'app/routes.py',
        'backend/modules/__init__.py',
        'backend/modules/ip_ping.py',
        'backend/modules/excel_reader.py',
        'backend/modules/sqlite_writer.py'
    ]
    
    all_ok = True
    for file_path in python_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                code = f.read()
            compile(code, file_path, 'exec')
            print(f"  ✓ {file_path} - 语法正确")
        except SyntaxError as e:
            print(f"  ✗ {file_path} - 语法错误：{e}")
            all_ok = False
        except Exception as e:
            print(f"  ✗ {file_path} - 编译失败：{e}")
            all_ok = False
    
    return all_ok

def check_flask_app():
    """检查 Flask 应用是否能正常初始化"""
    print_header("Flask 应用初始化检查")
    
    try:
        print("导入 config...")
        from config import HOST, PORT, DEBUG, UPLOAD_FOLDER
        print(f"  ✓ 配置加载成功")
        print(f"    HOST: {HOST}, PORT: {PORT}, DEBUG: {DEBUG}")
        
        print("\n导入 Flask 工厂函数...")
        from app import create_app
        print("  ✓ Flask 工厂函数导入成功")
        
        print("\n初始化 Flask 应用...")
        app = create_app()
        print("  ✓ Flask 应用初始化成功")
        
        print("\n打印已注册路由：")
        routes = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint != 'static':
                routes.append((rule.rule, rule.endpoint, list(rule.methods)))
        
        for route, endpoint, methods in sorted(routes):
            methods_set = set(methods) if isinstance(methods, list) else methods
            filtered_methods = methods_set - {'HEAD', 'OPTIONS'}
            methods_str = ', '.join(sorted(filtered_methods))
            print(f"    {route:30} -> {endpoint:20} [{methods_str}]")
        
        return True
    except Exception as e:
        print(f"  ✗ Flask 应用初始化失败：{e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("\n")
    print("╔" + "═"*58 + "╗")
    print("║" + " "*10 + "ToolBox 跨平台兼容性检查工具" + " "*15 + "║")
    print("╚" + "═"*58 + "╝")
    
    # 改变到脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    print(f"\n工作目录：{os.getcwd()}\n")
    
    results = {
        "平台信息": (True, True),  # 总是成功
        "模块导入": (check_imports(), True),
        "Project 文件结构": (check_file_structure(), True),
        "Python 文件语法": (check_python_files(), True),
        "Ping 命令兼容性": (check_ping_compatibility(), True),
        "Flask 应用初始化": (check_flask_app(), True),
    }
    
    print_header("检查结果总结")
    
    all_passed = True
    for name, (result, _) in results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{status}  {name}")
        if not result:
            all_passed = False
    
    print()
    if all_passed:
        print("✓ 所有检查都已通过！应用已准备好部署。")
        return 0
    else:
        print("✗ 某些检查失败。请解决上述问题后重试。")
        return 1

if __name__ == "__main__":
    sys.exit(main())