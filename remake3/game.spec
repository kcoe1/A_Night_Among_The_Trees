# PyInstaller recipe: python -m PyInstaller game.spec
from pathlib import Path

here = Path(SPECPATH)

a = Analysis([str(here / "play.py")], pathex=[str(here)], datas=[(str(here / "assets"), "assets")],
             hiddenimports=["glcontext"], excludes=["tkinter", "unittest", "PIL", "skia"])
exe = EXE(PYZ(a.pure), a.scripts, a.binaries, a.datas, name="A Night Among the Trees 3",
          icon=str(here / "icon.ico"), console=False, upx=False)
