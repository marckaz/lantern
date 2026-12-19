#!/usr/bin/env python3
"""Build a Lantern release into dist/:

    Lantern.exe                    the app (Windows): double-click, it opens Lantern in your browser
    Lantern-<version>-source.zip   the same app as Python source, for Linux, macOS or Windows with Python
    <module>.lkm                   one file per module
    catalog.json                   module list with sizes and SHA-256 checksums; the app's Modules page reads it

The Mac builds (Lantern-mac-apple-silicon.zip, Lantern-mac-intel.zip) are made by the
Mac build GitHub Action (.github/workflows/mac.yml), which runs when the release is published.

    python release.py                       # build everything
    python release.py --skip-exe            # no PyInstaller build
    python release.py --base-url URL        # where modules will be downloaded from (default: the GitHub release)
    python release.py --publish             # also create the GitHub release with gh

Stop any running Lantern first: on Windows it locks the module files.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
BUILD = ROOT / "build"
APP_FILES = ["server.py", "build_module.py", "import_source.py", "start.bat", "start.sh", "README.md",
             "LICENSE", "sources/sources.json"]


def app_version():
    return re.search(r'^VERSION = "([^"]+)"', (ROOT / "server.py").read_text(encoding="utf-8"), re.M).group(1)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def module_info(path):
    db = sqlite3.connect(path)
    meta = dict(db.execute("SELECT key, value FROM meta"))
    cols = {r[1] for r in db.execute("PRAGMA table_info(articles)")}
    n = db.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    imported = db.execute("SELECT COUNT(*) FROM articles WHERE status='imported'").fetchone()[0] if "status" in cols else 0
    db.close()
    return meta, n, imported


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    version = app_version()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="marckaz/lantern")
    ap.add_argument("--tag", default=f"v{version}")
    ap.add_argument("--base-url", help="URL prefix for module downloads (default: the GitHub release for --tag)")
    ap.add_argument("--skip-exe", action="store_true")
    ap.add_argument("--publish", action="store_true", help="create the GitHub release with gh")
    ap.add_argument("--notes", default=str(ROOT / "RELEASE_NOTES.md"))
    a = ap.parse_args()
    base = (a.base_url or f"https://github.com/{a.repo}/releases/download/{a.tag}/").rstrip("/") + "/"

    print(f"== Lantern {version} ({a.tag})")
    subprocess.run([sys.executable, str(ROOT / "build_module.py"), "--all"], check=True)

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    catalog = {"release": a.tag, "app_version": version, "modules": []}
    for lkm in sorted((ROOT / "modules").glob("*.lkm")):
        meta, n, imported = module_info(lkm)
        out = DIST / lkm.name
        shutil.copy2(lkm, out)
        catalog["modules"].append({
            "id": meta["id"], "title": meta["title"], "description": meta.get("description", ""),
            "version": meta.get("version", "0.1.0"), "color": meta.get("color", "#888888"),
            "order": int(meta.get("order", 50)), "articles": n, "imported": imported,
            "size": out.stat().st_size, "sha256": sha256(out), "file": lkm.name, "url": base + lkm.name,
        })
    catalog["modules"].sort(key=lambda m: (m["order"], m["id"]))
    (DIST / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    print(f"catalog: {len(catalog['modules'])} modules, base {base}")

    zpath = DIST / f"Lantern-{version}-source.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in APP_FILES:
            if (ROOT / rel).exists():
                z.write(ROOT / rel, f"Lantern/{rel}")
        for f in sorted((ROOT / "web").rglob("*")):
            if f.is_file():
                z.write(f, f"Lantern/{f.relative_to(ROOT).as_posix()}")
        z.writestr("Lantern/modules/README.txt", "Modules (.lkm files) go here. Use the Modules page in the app to download them.\n")
        z.writestr("Lantern/maps/README.txt", "Optional offline maps (raster .mbtiles files) go here.\n")
    print(f"source zip: {zpath.name} ({zpath.stat().st_size / 1e3:.0f} KB)")

    if not a.skip_exe:
        work = BUILD / "pyinstaller"
        subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
                        "--name", "Lantern", "--console",
                        "--add-data", f"{ROOT / 'web'}{os.pathsep}web",
                        "--distpath", str(work / "dist"), "--workpath", str(work / "work"),
                        "--specpath", str(work), str(ROOT / "server.py")], check=True)
        exe = work / "dist" / ("Lantern.exe" if os.name == "nt" else "Lantern")
        shutil.copy2(exe, DIST / exe.name)
        print(f"app: {exe.name} ({exe.stat().st_size / 1e6:.1f} MB)")

    print("\n" + "\n".join(f"  {p.name:<34} {p.stat().st_size / 1e6:8.2f} MB" for p in sorted(DIST.iterdir())))

    if a.publish:
        notes = Path(a.notes)
        cmd = ["gh", "release", "create", a.tag, *[str(p) for p in sorted(DIST.iterdir())],
               "--repo", a.repo, "--title", f"Lantern {version}"]
        cmd += ["--notes-file", str(notes)] if notes.exists() else ["--notes", f"Lantern {version}"]
        subprocess.run(cmd, check=True)
        print(f"published https://github.com/{a.repo}/releases/tag/{a.tag}")


if __name__ == "__main__":
    main()
