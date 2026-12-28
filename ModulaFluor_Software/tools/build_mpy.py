"""Uebersetzt quelltext/ nach CIRCUITPY/ (.mpy). Braucht mpy-cross fuer CircuitPython 9.x.
Aufruf im Ordner firmware:  python tools/build_mpy.py /pfad/zu/mpy-cross"""
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).resolve().parent.parent
src, out = root / "quelltext", root / "CIRCUITPY"
for path in sorted(src.rglob("*.py")):
    rel = path.relative_to(src)
    if path.stat().st_size == 0:          # leere __init__.py bleibt .py
        (out / rel).write_bytes(b"")
        continue
    target = (out / rel).with_suffix(".mpy")
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.argv[1], "-s", rel.as_posix(), "-o", str(target), str(path)], check=True)
    old = out / rel
    if old.exists():
        old.unlink()                      # .py haette Vorrang vor .mpy
    print(rel, "->", target.name)
