"""Checks versions of the app's components and installs yt-dlp updates.

Only yt-dlp is installed on its own: it is pure Python and breaks every few weeks.
Everything else (PySide6, twitchio, VLC, ...) is tested together by the developer and
arrives with a new app version, so it is only reported here.
No Qt in this file; gui/core/update_service.py runs it in a thread.
"""
import hashlib
import importlib.metadata
import re
import shutil
import sys
import zipfile
from dataclasses import dataclass
from urllib.parse import urlparse

import requests

from bot_files import app_update, ytdlp_loader
from bot_files.logger import log_returns
from bot_files.version import __version__ as APP_VERSION

PYPI_URL = "https://pypi.org/pypi/{}/json"
ALLOWED_DOWNLOAD_HOST = "files.pythonhosted.org"
MAX_WHEEL_BYTES = 30 * 1024 * 1024
MAX_UNPACKED_BYTES = 100 * 1024 * 1024

# shown for information only: (label, PyPI / distribution name)
INFO_PACKAGES = [("twitchio", "twitchio"), ("PySide6", "PySide6"),
                 ("python-vlc", "python-vlc"), ("requests", "requests")]


@dataclass
class Component:
    name: str
    installed: str
    latest: str = "-"
    state: str = "unknown"   # ok | update | staged | major | unknown | managed
    note: str = ""


def _parse(version: str) -> tuple[int, ...]:
    # "2026.11.28" or "2026.11.28.232859" (hotfix) -> comparable tuple
    return tuple(int(n) for n in re.findall(r"\d+", version)[:4])


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def _pypi(name: str) -> dict:
    r = requests.get(PYPI_URL.format(name), timeout=5)
    r.raise_for_status()
    return r.json()


def installed_ytdlp() -> str | None:
    try:
        from yt_dlp.version import __version__
        return __version__
    except Exception:
        return None


def staged_ytdlp() -> str | None:
    """Version in active.json (what the next start will use), e.g. '2026.12.6'."""
    name = ytdlp_loader._state().get_str(ytdlp_loader.KEY_CURRENT)
    return name.removeprefix("yt_dlp-") or None


def _installed(dist: str) -> str:
    try:
        return importlib.metadata.version(dist)
    except Exception:
        return "?"


def _vlc_version() -> str:
    try:
        import vlc
        return vlc.libvlc_get_version().decode().split()[0]
    except Exception:
        return "not found"


def collect_status() -> tuple[list[Component], dict | None, app_update.AppRelease | None]:
    """Compare installed and latest versions. Also returns what is needed to install an
    update: the yt-dlp PyPI data and the app release (each None when up to date)."""
    app = Component("Song Request Bot", APP_VERSION, state="unknown")
    app_release = None
    try:
        found = app_update.latest_release()
        if found:
            app.latest = found.version
            if _parse(found.version) > _parse(APP_VERSION):
                app.state, app_release = "update", found
                app.note = "" if app_update.can_self_update() else "Download the new version from GitHub"
            else:
                app.state = "ok"
        else:
            app.note = "No release found"
    except Exception as exc:          # offline, rate limited...
        log_returns.log_ytdlp_check_failed(exc)
        app.note = "Could not check (offline?)"
    rows = [app, Component("VLC", _vlc_version(), state="managed", note="Ships with the app")]
    release = None

    ytdlp = Component("yt-dlp", installed_ytdlp() or "?")
    rows.append(ytdlp)
    try:
        data = _pypi("yt-dlp")
        ytdlp.latest = data["info"]["version"]
        staged = staged_ytdlp()
        if ytdlp.installed != "?" and _parse(ytdlp.installed) >= _parse(ytdlp.latest):
            ytdlp.state = "ok"
        elif staged and _parse(staged) >= _parse(ytdlp.latest):
            ytdlp.state, ytdlp.note = "staged", "Installed. Restart the app to use it"
        else:
            ytdlp.state, release = "update", data
    except Exception as exc:          # offline, PyPI down...: must never affect the bot
        log_returns.log_ytdlp_check_failed(exc)
        ytdlp.note = "Could not check (offline?)"

    for label, dist in INFO_PACKAGES:
        comp = Component(label, _installed(dist), state="managed", note="Updated together with the app")
        try:
            comp.latest = _pypi(dist)["info"]["version"]
            if comp.installed != "?" and _parse(comp.installed)[:1] < _parse(comp.latest)[:1]:
                comp.state, comp.note = "major", "New major version: not compatible, not applied"
        except Exception:
            pass
        rows.append(comp)
    return rows, release, app_release


# ---------- installing yt-dlp ----------
def _wheel_info(data: dict) -> tuple[str, str]:
    for f in data["urls"]:
        if f.get("packagetype") == "bdist_wheel" and f["filename"].endswith("-py3-none-any.whl"):
            url = f["url"]
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.hostname != ALLOWED_DOWNLOAD_HOST:
                raise ValueError(f"unexpected download host: {parsed.hostname}")
            return url, f["digests"]["sha256"]
    raise ValueError("no universal wheel found on PyPI")


def _download(url: str, expected_sha256: str, dest) -> None:
    digest, size = hashlib.sha256(), 0
    with requests.get(url, stream=True, timeout=(5, 30)) as r:
        r.raise_for_status()
        with open(dest, "wb") as out:
            for chunk in r.iter_content(64 * 1024):
                size += len(chunk)
                if size > MAX_WHEEL_BYTES:
                    raise ValueError("download too large")
                digest.update(chunk)
                out.write(chunk)
    if digest.hexdigest() != expected_sha256:
        raise ValueError("checksum mismatch, update discarded")


def _extract_package(wheel, target) -> None:
    """Unpack only the yt_dlp/ package, refusing odd paths and huge archives."""
    root = target.resolve()
    with zipfile.ZipFile(wheel) as zf:
        members = [m for m in zf.infolist() if m.filename.startswith("yt_dlp/") and not m.is_dir()]
        if not members or sum(m.file_size for m in members) > MAX_UNPACKED_BYTES:
            raise ValueError("unexpected wheel contents")
        for m in members:
            out = (target / m.filename).resolve()
            if root not in out.parents or ".." in m.filename.split("/"):
                raise ValueError("unsafe path in wheel")
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(zf.read(m))


def install_ytdlp(data: dict) -> str:
    """Download, verify and stage the newest yt-dlp. It is used from the next app start.
    Returns the version. Raises on any problem (nothing is changed then)."""
    version = data["info"]["version"]
    url, sha256 = _wheel_info(data)
    libs = ytdlp_loader.libs_dir()
    libs.mkdir(parents=True, exist_ok=True)
    name = f"yt_dlp-{version}"
    wheel, tmp = libs / f"{name}.whl.tmp", libs / f"{name}.tmp"
    try:
        _download(url, sha256, wheel)
        shutil.rmtree(tmp, ignore_errors=True)
        _extract_package(wheel, tmp)
        shutil.rmtree(libs / name, ignore_errors=True)
        tmp.rename(libs / name)
    finally:
        wheel.unlink(missing_ok=True)
        shutil.rmtree(tmp, ignore_errors=True)

    state = ytdlp_loader._state()
    old = state.get_str(ytdlp_loader.KEY_CURRENT)
    state.update({ytdlp_loader.KEY_CURRENT: name,
                  ytdlp_loader.KEY_PREVIOUS: old if old != name else state.get_str(ytdlp_loader.KEY_PREVIOUS)})
    keep = {name, state.get_str(ytdlp_loader.KEY_PREVIOUS)}
    for folder in libs.glob("yt_dlp-*"):            # keep the new and the previous copy only
        if folder.is_dir() and folder.name not in keep:
            shutil.rmtree(folder, ignore_errors=True)
    log_returns.log_ytdlp_updated(version)
    return version
