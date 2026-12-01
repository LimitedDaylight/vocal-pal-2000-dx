# Recipe for building VocalPal2000DX.exe. Run this in the project folder:
#     python -m PyInstaller VocalPal2000DX.spec --noconfirm
import glob
import sys

# every picture, sound and the music go next to the program inside the exe,
# plus main.py itself so the Code Tour can read it
data = []
for pattern in ("*.png", "*.wav", "*.mp3"):
    for name in glob.glob("assets/" + pattern):
        data.append((name, "."))
data.append(("main.py", "."))

a = Analysis(["main.py"], pathex=["."], datas=data, excludes=["numpy", "tkinter"])
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="VocalPal2000DX",
    console=False,                                  # no black console window
    icon="assets/icon.ico" if sys.platform == "win32" else None,
    upx=False,
)
