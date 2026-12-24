# PyInstaller recipe: python -m PyInstaller game.spec
from pathlib import Path

here = Path(SPECPATH)

a = Analysis(
    [str(here / "play.py")],
    pathex=[str(here)],
    datas=[(str(here / name), name) for name in ("assets", "art", "story")],
    excludes=["numpy", "tkinter", "unittest", "cv2"],
)
exe = EXE(
    PYZ(a.pure), a.scripts, a.binaries, a.datas,
    name="A Night Among the Trees",
    icon=str(here / "assets" / "icon.ico"),
    console=False,
    upx=False,
)
