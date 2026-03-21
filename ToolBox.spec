# -*- mode: python ; coding: utf-8 -*-
# PyInstaller 配置文件 - 用于构建 ToolBox 应用程序包
# 支持跨平台打包：Windows (.exe)、Linux (二进制)、macOS (应用)

import os

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # 包含所有必要的资源文件
        (os.path.join('templates'), 'templates'),
        (os.path.join('static'), 'static'),
    ],
    hiddenimports=[
        'flask',
        'openpyxl',
        'werkzeug',
        'platform',
        'subprocess',
        're',
        'sqlite3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ToolBox',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ToolBox'
)
