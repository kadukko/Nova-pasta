"""Build script — compiles modules to .pyc, uses thin launcher for PyInstaller."""
import shutil
import py_compile
from pathlib import Path

import PyInstaller.__main__

dist = Path("dist")
obf_dir = Path("_compiled")

# Clean previous builds
shutil.rmtree(obf_dir, ignore_errors=True)
shutil.rmtree("build", ignore_errors=True)
shutil.rmtree(dist, ignore_errors=True)

# Step 1: Compile modules to .pyc (no source readable)
print("=== Compilando modulos para bytecode ===")
obf_dir.mkdir()

for src in ["browser.py", "profile_manager.py"]:
    out = obf_dir / src.replace(".py", ".pyc")
    py_compile.compile(src, cfile=str(out), doraise=True)
    print(f"  {src} -> {out.name}")

# Step 2: Create a minimal launcher that imports compiled modules
launcher = obf_dir / "launcher.py"
launcher.write_text(
    "import importlib.util, sys, os\n"
    "d = os.path.dirname(os.path.abspath(__file__))\n"
    "for m in ['profile_manager','browser']:\n"
    "    s = importlib.util.spec_from_file_location(m, os.path.join(d, m+'.pyc'))\n"
    "    mod = importlib.util.module_from_spec(s)\n"
    "    sys.modules[m] = mod\n"
    "    s.loader.exec_module(mod)\n"
    "# Run app\n"
    "s = importlib.util.spec_from_file_location('app', os.path.join(d, 'app.pyc'))\n"
    "mod = importlib.util.module_from_spec(s)\n"
    "s.loader.exec_module(mod)\n",
    encoding="utf-8",
)

# Compile app.py too
py_compile.compile("app.py", cfile=str(obf_dir / "app.pyc"), doraise=True)
print("  app.py -> app.pyc")

# Step 3: Build with PyInstaller
print("\n=== Empacotando com PyInstaller ===")
PyInstaller.__main__.run([
    str(launcher),
    "--name=ChromeMultiProfiles",
    "--onedir",
    "--windowed",
    "--noconfirm",
    "--clean",
    f"--add-data={obf_dir / 'app.pyc'};.",
    f"--add-data={obf_dir / 'browser.pyc'};.",
    f"--add-data={obf_dir / 'profile_manager.pyc'};.",
    "--hidden-import=customtkinter",
    "--hidden-import=tkinter",
    "--hidden-import=tkinter.messagebox",
    "--hidden-import=hashlib",
    "--hidden-import=json",
    "--hidden-import=secrets",
    "--hidden-import=shutil",
    "--hidden-import=subprocess",
    "--collect-all=customtkinter",
])

# Clean temp dir
shutil.rmtree(obf_dir, ignore_errors=True)

print()
print("=== Build completo (ofuscado) ===")
print(f"Executavel em: {dist / 'ChromeMultiProfiles' / 'ChromeMultiProfiles.exe'}")
