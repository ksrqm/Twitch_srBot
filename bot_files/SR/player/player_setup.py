from dataclasses import dataclass
import vlc

from events_and_commands.bot_commands import current


@dataclass
class CurrentSong:
    title: str
    source: str
    artist: str | None = None
    duration_hint: float | None = None
    requested_by: str | None = None
    cover_path: str | None = None


class Player:
    def __init__(self):
        self.vlc_player = vlc.MediaPlayer()
        self.volume = 20
        self.vlc_player.audio_set_volume(self.volume)
        self.skip = False
        self.current_song: CurrentSong | None = None
        self.duration: float | None = None

    def set_volume(self, volume):
        self.volume = volume
        self.vlc_player.audio_set_volume(volume)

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


player = Player()