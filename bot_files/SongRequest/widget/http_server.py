import json
import mimetypes
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from bot_files.SongRequest.player import player_setup
from bot_files.SongRequest.widget.state_snapshot import get_now_playing_snapshot
from bot_files.paths import resource_path
from bot_files.SongRequest.options.options_handling import load_http_port

class NowPlayingOverlayServer:
    def __init__(self, host: str = "127.0.0.1", port: int | None = None):
        self.host = host
        self.port = load_http_port() if port is None else port
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._httpd is not None:
            return

        widget_html_path = resource_path("bot_files", "SongRequest", "widget", "index.html")

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args) -> None:
                return

            def _send_json(self, payload: dict, status: int = 200) -> None:
                raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store, must-revalidate")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self) -> None:
                path = urlparse(self.path).path

                if path in ("/", "/index.html"):
                    if not widget_html_path.is_file():
                        self._send_json({"error": "Widget HTML not found"}, status=404)
                        return
                    content = widget_html_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(content)))
                    self.send_header("Cache-Control", "no-store")
                    self.end_headers()
                    self.wfile.write(content)
                    return

                if path == "/api/now-playing":
                    self._send_json(get_now_playing_snapshot())
                    return

                if path == "/api/cover":
                    song = player_setup.player.current_song
                    cover_path = Path(song.cover_path) if (song and song.cover_path) else None
                    if not cover_path or not cover_path.is_file():
                        self.send_response(404)
                        self.end_headers()
                        return

                    mime, _ = mimetypes.guess_type(str(cover_path))
                    data = cover_path.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", mime or "application/octet-stream")
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", "no-store, must-revalidate")
                    self.end_headers()
                    self.wfile.write(data)
                    return

                self.send_response(404)
                self.end_headers()

        self._httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd is None:
            return
        self._httpd.shutdown()
        self._httpd.server_close()
        self._httpd = None
        self._thread = None


_overlay_server_lock = threading.Lock()
_overlay_server_instance: NowPlayingOverlayServer | None = None


def ensure_overlay_server_started(
    host: str = "127.0.0.1",
    port: int = load_http_port(),
) -> NowPlayingOverlayServer:
    global _overlay_server_instance

    with _overlay_server_lock:
        if _overlay_server_instance is None:
            server = NowPlayingOverlayServer(host=host, port=port)
            server.start()
            _overlay_server_instance = server
        return _overlay_server_instance


def stop_overlay_server() -> None:
    global _overlay_server_instance

    with _overlay_server_lock:
        if _overlay_server_instance is not None:
            _overlay_server_instance.stop()
            _overlay_server_instance = None