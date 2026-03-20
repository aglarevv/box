# build.spec - 跨平台打包配置（支持macOS和Windows）
import sys
from PyInstaller.utils.hooks import collect_all

# 检测操作系统
IS_WINDOWS = sys.platform in ('win32', 'cygwin')
IS_MACOS = sys.platform == 'darwin'

# 收集Flask依赖
datas, binaries, hiddenimports = collect_all('flask')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas + [('config.py', '.'), ('excel_reader.py', '.'), ('sqlite_writer.py', '.'), ('templates', 'templates'), ('templates/assets', 'templates/assets')],
    hiddenimports=hiddenimports + ['openpyxl', 'xlrd'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy'],  # 排除无用依赖
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Excel2SQLiteTool',  # 可执行文件名称
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Windows下禁用UPX压缩（部分杀毒软件可能误报）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Windows下隐藏控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='templates/assets/tool.png',  # Windows应用图标
)

# macOS特定打包配置
if IS_MACOS:
    app = BUNDLE(
        exe,
        name='Excel2SQLiteTool.app',
        icon='templates/assets/tool.png',  # macOS应用图标
        bundle_identifier='com.example.excel2sqlite',
        info_plist={
            'NSPrincipalClass': 'NSApplication',
            'NSHighResolutionCapable': 'True',
        },
    )
