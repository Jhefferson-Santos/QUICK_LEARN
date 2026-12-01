from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata


source = Path(SPECPATH) / "src"
package = source / "quick_learn"

analysis = Analysis(
    [str(package / "__main__.py")],
    pathex=[str(source)],
    datas=[
        (str(package / "assets"), "quick_learn/assets"),
        *copy_metadata("pygame"),
    ],
)
python_archive = PYZ(analysis.pure)
executable = EXE(
    python_archive,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    name="QuickLearn",
    console=False,
    upx=False,
)
