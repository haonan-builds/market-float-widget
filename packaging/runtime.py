# Internal packaging bootstrap only: no application or TLS policy changes.
import os,sys
from pathlib import Path
base=Path(sys._MEIPASS)
os.environ['QT_PLUGIN_PATH']=str(base/'PySide6'/'plugins')
os.environ['QT_QPA_PLATFORM_PLUGIN_PATH']=str(base/'PySide6'/'plugins'/'platforms')
_dirs=[base,base/'PySide6',base/'shiboken6']
os._mfw_frozen_dll_handles=[os.add_dll_directory(str(p)) for p in _dirs if p.is_dir()]
