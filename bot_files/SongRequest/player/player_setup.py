from dataclasses import dataclass
import vlc

from bot_files.SongRequest.options.options_handling import sr_options


@dataclass
class CurrentSong:
    title: str
    source: str
    duration_hint: float | None = None
    requested_by: str | None = None
    cover_path: str | None = None


class Player:
    def __init__(self):
        self.vlc_player = vlc.MediaPlayer()
        self.volume = sr_options.get_int("VOLUME", 0, 100)
        self.vlc_player.audio_set_volume(self.volume)
        self.skip = False
        self.current_song: CurrentSong | None = None
        self.duration: float | None = None

    def set_volume(self, volume, persist=True):
        self.volume = max(0, min(100, int(volume)))
        self.vlc_player.audio_set_volume(self.volume)
        if persist:
            sr_options.set("VOLUME", self.volume)

    def save_volume(self):
        sr_options.set("VOLUME", self.volume)

    def skip_song(self):
        self.skip = True
        self.vlc_player.stop()

    def pause(self):
        self.vlc_player.pause()

    def play_media(self, path):
        self.skip = False
        self.duration = None

        media = vlc.Media(str(path))
        self.vlc_player.set_media(media)
        self.vlc_player.play()

    def set_current_song(self, song: CurrentSong) -> None:
        self.current_song = song
        self.duration = None

    def clear_current_song(self) -> None:
        self.current_song = None
        self.duration = None

    def is_playing(self):
        return self.vlc_player.is_playing()

    def is_paused(self):
        return self.vlc_player.get_state() == vlc.State.Paused

    def is_seekable(self) -> bool:
        if self.current_song is None:
            return False
        return bool(self.vlc_player.is_seekable())

    def get_time(self) -> float:
        if self.current_song is None:
            return 0.0
        ms = self.vlc_player.get_time()
        if ms is None or ms < 0:
            return 0.0
        return ms / 1000.0

    def get_duration(self) -> float:
        if self.current_song is None:
            return 0.0

        length_ms = self.vlc_player.get_length()
        if length_ms is not None and length_ms > 0:
            self.duration = length_ms / 1000.0
            return self.duration

        if self.duration is not None and self.duration > 0:
            return self.duration

        hint = self.current_song.duration_hint
        if hint is not None and hint > 0:
            return float(hint)

        return 0.0

    def seek_to(self, seconds: float) -> None:
        if not self.is_seekable():
            return

        target = max(0.0, float(seconds))
        total = self.get_duration()
        if total > 0.0:
            upper = max(0.0, total - 1.5)
            target = min(target, upper)

        self.vlc_player.set_time(int(target * 1000))


player = Player()