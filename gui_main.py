import sys

# must stay first: puts an updated yt-dlp (if any) in front of the bundled one,
# before anything imports yt_dlp
from bot_files import ytdlp_loader
ytdlp_loader.activate()

from bot_files import vlc_setup
vlc_setup.setup()   # use the VLC shipped with the app, if any (before `import vlc`)

from PySide6.QtWidgets import QApplication

from gui.app import MainWindow
from gui.core.update_service import get_service
from gui.theme.manager import apply_theme

if __name__ == '__main__':
    app = QApplication(sys.argv)
    apply_theme()
    window = MainWindow()
    window.show()
    get_service().check(auto_install=True)   # in the background, every start
    sys.exit(app.exec())
