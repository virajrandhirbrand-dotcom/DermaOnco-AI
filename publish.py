"""Publish the website to Vercel: python publish.py

Add --keys the first time, or after changing a key in .env. It copies the three
settings the website needs from .env to Vercel, where they are stored as secrets.
"""
import pathlib
import subprocess
import sys

from build_vercel import OUT, ROOT

KEYS = ("GEMINI_API_KEY", "FIREBASE_WEB_API_KEY", "FLASK_SECRET_KEY")


def vercel(args, **options):
    subprocess.run("npx --yes vercel@latest " + args, cwd=OUT, shell=True, check=True, **options)


if "--keys" in sys.argv:
    env = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
        name, sep, value = line.partition("=")
        if sep and not name.lstrip().startswith("#"):
            env[name.strip()] = value.strip().strip("\"'")
    missing = [key for key in KEYS if not env.get(key)]
    if missing:
        sys.exit("Missing in .env: " + ", ".join(missing))
    for key in KEYS:
        print("Saving", key)
        # Sent through standard input, so the value is never shown on screen
        vercel(f"env add {key} --environment production --sensitive --force --yes", input=env[key].encode())

vercel("deploy --prod --yes")
