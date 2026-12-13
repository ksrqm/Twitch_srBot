"""Updating the app itself from GitHub Releases (Windows installer build only).

A release has two assets: Wabbitio-Setup-<version>.exe and Wabbitio-Setup-<version>.exe.sha256.
The installer is downloaded, checked against the checksum and started silently; the app
then closes so the installer can replace its files, and starts the new version.
Note: the checksum comes from the same release, so it protects against corrupted or
swapped downloads, not against a hijacked GitHub account. Code signing would.
"""
import hashlib
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import requests

from bot_files.paths import user_data_dir

REPO = "ksrqm/Twitch_srBot"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
INSTALLER_NAME = re.compile(r"^Wabbitio-Setup-(\d+(?:\.\d+)*)\.exe$")
MAX_INSTALLER_BYTES = 500 * 1024 * 1024
INSTALLER_ARGS = ["/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS"]


@dataclass
class AppRelease:
    version: str
    installer_url: str
    sha256_url: str


def can_self_update() -> bool:
    return sys.platform == "win32" and bool(getattr(sys, "frozen", False))


def _host_ok(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    return parsed.scheme == "https" and (host == "github.com" or host.endswith(".githubusercontent.com"))


def latest_release() -> AppRelease | None:
    """Newest published release that carries an installer + checksum, else None."""
    r = requests.get(LATEST_URL, timeout=5, headers={"Accept": "application/vnd.github+json"})
    r.raise_for_status()
    data = r.json()
    assets = {a["name"]: a["browser_download_url"] for a in data.get("assets", [])}
    for name, url in assets.items():
        match = INSTALLER_NAME.match(name)
        sha_url = assets.get(name + ".sha256")
        if match and sha_url and _host_ok(url) and _host_ok(sha_url):
            return AppRelease(match.group(1), url, sha_url)
    return None


def download_installer(release: AppRelease) -> Path:
    """Download into the user data folder and verify the checksum. Raises on any problem."""
    folder = user_data_dir() / "updates"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("Wabbitio-Setup-*"):      # leftovers of earlier updates
        old.unlink(missing_ok=True)

    r = requests.get(release.sha256_url, timeout=10)
    r.raise_for_status()
    match = re.match(r"\s*([0-9a-fA-F]{64})", r.text)
    if not match or not _host_ok(r.url):
        raise ValueError("bad checksum file")
    expected = match.group(1).lower()

    dest = folder / f"Wabbitio-Setup-{release.version}.exe"
    part = dest.with_name(dest.name + ".part")
    digest, size = hashlib.sha256(), 0
    with requests.get(release.installer_url, stream=True, timeout=(5, 60)) as resp:
        resp.raise_for_status()
        if not _host_ok(resp.url):               # after redirects
            raise ValueError(f"unexpected download host: {urlparse(resp.url).hostname}")
        with open(part, "wb") as out:
            for chunk in resp.iter_content(256 * 1024):
                size += len(chunk)
                if size > MAX_INSTALLER_BYTES:
                    raise ValueError("download too large")
                digest.update(chunk)
                out.write(chunk)
    if digest.hexdigest() != expected:
        part.unlink(missing_ok=True)
        raise ValueError("checksum mismatch, update discarded")
    part.replace(dest)
    return dest


def launch_installer(installer: Path) -> None:
    """Start the silent installer detached from this process; the caller must quit the app."""
    if not can_self_update():
        raise RuntimeError("self-update only works in the installed Windows app")
    flags = 0x00000008 | 0x00000200      # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    subprocess.Popen([str(installer), *INSTALLER_ARGS], creationflags=flags, close_fds=True)
