"""Copy only the files the website needs into deploy/, ready for Vercel.

Files are chosen from a fixed list, so keys, uploaded photos and personal PDFs
can never be published by accident.
"""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "deploy"

for name in ("templates", "public"):
    shutil.rmtree(OUT / name, ignore_errors=True)
OUT.mkdir(exist_ok=True)
for name in ("app.py", "requirements.txt"):
    shutil.copy2(ROOT / name, OUT / name)
shutil.copytree(ROOT / "templates", OUT / "templates")
for name in ("css", "js"):
    shutil.copytree(ROOT / "static" / name, OUT / "public" / "static" / name)
(OUT / ".python-version").write_text("3.12\n")
(OUT / "vercel.json").write_text(
    '{\n  "$schema": "https://openapi.vercel.sh/vercel.json",\n  "framework": "flask"\n}\n'
)

print("Ready:", OUT)
