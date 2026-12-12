"""Download portable VLC for Windows and keep only what libvlc needs: packaging/vlc/.

Run by build.ps1. The version should match python-vlc's libvlc (3.0.x).
VLC's libvlc is LGPL: keep the VLC licence notice (COPYING.txt is copied along).
"""
import hashlib
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

VLC_VERSION = "3.0.21"
BASE = f"https://download.videolan.org/pub/videolan/vlc/{VLC_VERSION}/win64/vlc-{VLC_VERSION}-win64.zip"
OUT = Path(__file__).parent / "vlc"
KEEP = ("libvlc.dll", "libvlccore.dll", "COPYING.txt", "plugins/")


def fetch(url: str, dest: Path) -> None:
    with urllib.request.urlopen(url, timeout=60) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)


def main() -> None:
    work = Path(__file__).parent / "_vlc_download"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    archive = work / "vlc.zip"
    fetch(BASE, archive)
    fetch(BASE + ".sha256", work / "vlc.zip.sha256")

    expected = (work / "vlc.zip.sha256").read_text().split()[0].lower()
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != expected:
        sys.exit(f"VLC checksum mismatch: {actual} != {expected}")

    shutil.rmtree(OUT, ignore_errors=True)
    prefix = f"vlc-{VLC_VERSION}/"
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            name = member.filename[len(prefix):] if member.filename.startswith(prefix) else ""
            if member.is_dir() or not name.startswith(KEEP) or ".." in name.split("/"):
                continue
            target = OUT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(zf.read(member))
    shutil.rmtree(work, ignore_errors=True)
    if not (OUT / "libvlc.dll").is_file():
        sys.exit("libvlc.dll not found in the VLC archive")
    print(f"VLC {VLC_VERSION} ready in {OUT}")


if __name__ == "__main__":
    main()
