from pathlib import Path
import json,os
R=Path(SPECPATH).parent
icon = str(R / "assets" / "market-float.ico")
a=Analysis([str(R/'packaging/entry.py')],pathex=[str(R),str(R/'packaging')],binaries=[(str(Path(os.environ['MFW_QT_PREFIX'])/'bin'/n),'PySide6') for n in ('Qt6Core.dll','Qt6Gui.dll','Qt6Widgets.dll','Qt6Network.dll')],datas=[(icon, "assets")],hiddenimports=['PySide6.support.deprecated','PySide6.QtNetwork'],hookspath=[],hooksconfig={},runtime_hooks=[str(R/'packaging/runtime.py')],excludes=['PyQt5','PyQt6','PySide2','tkinter','numpy'],noarchive=False,optimize=0)
# Preserve established external Windows runtime prerequisite strategy.
def external(name):
    n=Path(name.replace('\\','/')).name.lower()
    return n.startswith(('api-ms-win-','ext-ms-win-','vcruntime140','msvcp140')) or n in ('ucrtbase.dll','concrt140.dll')
removed=[x for x in a.binaries if external(x[0])]
(R/'logs/runtime-excluded.json').write_text(json.dumps(removed,indent=2),encoding='utf-8')
a.binaries=[x for x in a.binaries if not external(x[0])]
names={x[0].replace(chr(92),'/') for x in a.binaries}
duplicates=[x for x in a.binaries if '/' not in x[0].replace(chr(92),'/') and x[0].startswith('Qt6') and 'PySide6/'+x[0] in names]
(R/'logs/qt-root-duplicates-removed.json').write_text(json.dumps(duplicates,indent=2),encoding='utf-8')
a.binaries=[x for x in a.binaries if x not in duplicates]
(R/'logs/collected-binaries.json').write_text(json.dumps(a.binaries,indent=2),encoding='utf-8')
pyz=PYZ(a.pure)
exe=EXE(pyz,a.scripts,[],icon=icon,exclude_binaries=True,name='Market-Float-Widget',debug=False,bootloader_ignore_signals=False,strip=False,upx=False,console=False,disable_windowed_traceback=False)
coll=COLLECT(exe,a.binaries,a.datas,strip=False,upx=False,name='Market-Float-Widget')














