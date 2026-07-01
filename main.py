import io
from pathlib import Path
from PIL import Image
from rich.text import Text
from rich.table import Table
from rich.style import Style
from rich.panel import Panel
from rich.box import ROUNDED

from textual.app import App, ComposeResult
from textual.widgets import Label, ListView, ListItem, Static
from textual.containers import Horizontal, Vertical

from library import get_albums, Song, Album
from player import Player

class CoverArt(Static):
    def __init__(self, cover_data=None, width=10, height=10, **kwargs):
        super().__init__(**kwargs)
        self.w, self.h = width, height
        self.cover_data = cover_data

    def render(self) -> Text:
        if not self.cover_data:
            return Text("\n".join("░" * self.w for _ in range(0, self.h, 2)), style="#3e3a47")
        try:
            img = Image.open(io.BytesIO(self.cover_data)).resize((self.w, self.h)).convert("RGB")
            text = Text()
            for y in range(0, self.h, 2):
                for x in range(self.w):
                    r1, g1, b1 = img.getpixel((x, y))
                    r2, g2, b2 = img.getpixel((x, y + 1)) if y + 1 < self.h else (0, 0, 0)
                    text.append("▄", style=Style(color=f"rgb({r2},{g2},{b2})", bgcolor=f"rgb({r1},{g1},{b1})"))
                if y + 2 < self.h:
                    text.append("\n")
            return text
        except:
            return Text("\n".join("░" * self.w for _ in range(0, self.h, 2)), style="#3e3a47")

    def update_cover(self, cover_data):
        self.cover_data = cover_data
        self.refresh()

class AlbumItem(ListItem):
    def __init__(self, album: Album, **kwargs):
        super().__init__(**kwargs)
        self.album = album

    def compose(self) -> ComposeResult:
        with Horizontal(classes="album-item-container"):
            yield CoverArt(self.album.cover_data, classes="album-cover")
            with Vertical(classes="album-meta-container"):
                yield Label(self.album.name, classes="album-title")
                yield Label(f"by {self.album.artist}", classes="album-artist")

class TrackItem(ListItem):
    def __init__(self, song: Song, index: int, **kwargs):
        super().__init__(**kwargs)
        self.song, self.index = song, index

    def compose(self) -> ComposeResult:
        yield Label(f"{self.index}. {self.song.title}", classes="track-item-label")

class MusicHeader(Static):
    def __init__(self, player: Player, **kwargs):
        super().__init__(**kwargs)
        self.player = player
        self.title, self.artist, self.album = "Unknown Title", "Unknown Artist", "Unknown Album"
        self.current_time_str, self.progress_pct = "0:00 - 0:00", 0.0

    def update_status(self, title, artist, album, current_time_str, progress_pct):
        self.title, self.artist, self.album = title, artist, album
        self.current_time_str, self.progress_pct = current_time_str, progress_pct
        self.update(self.render())

    def render(self) -> Table:
        # Left Panel
        left_grid = Table.grid(expand=True)
        left_grid.add_column()
        left_grid.add_row(f"+ Time {self.current_time_str}")
        
        vol = self.player.get_volume()
        play_sym = "||" if self.player.is_loaded() and not self.player.paused else "▶"
        left_grid.add_row(Text.assemble(f"+ Volume  {vol}%", "            ", (f"<< {play_sym} >>", "bold white")))
        
        filled_vol = int(vol * 0.31)
        left_grid.add_row(Text.assemble("  ", "█" * filled_vol, ("█" * (31 - filled_vol), "#3e3a47")))
        
        left_panel = Panel(left_grid, box=ROUNDED, border_style="#3e3a47", padding=(0, 1))

        # Right Panel
        right_grid = Table.grid(expand=True)
        right_grid.add_column()
        
        artist_text = f"  by {self.artist}" if self.artist and not self.artist.lower().startswith("by ") else f"  {self.artist}"
        right_grid.add_row(Text.assemble((self.title, "bold white"), (artist_text, "italic #b19cd9")))
        right_grid.add_row(Text(self.album, style="white"))
        
        console_width = self.app.console.width
        progress_width = max(10, int((max(10, console_width - 6) * 0.65)) - 6)
        filled_progress = int(self.progress_pct * progress_width)
        right_grid.add_row(Text.assemble("█" * filled_progress, ("█" * (progress_width - filled_progress), "#3e3a47")))
        
        right_panel = Panel(right_grid, box=ROUNDED, border_style="#3e3a47", padding=(0, 1))

        table = Table.grid(expand=True)
        table.add_column(ratio=35)
        table.add_column(width=1)
        table.add_column(ratio=65)
        table.add_row(left_panel, "", right_panel)
        return table

class musicPlayer(App):
    CSS_PATH = "style.tcss"
    BINDINGS = [
        ("space", "pause", "Play/Pause"),
        ("tab", "toggle_focus", "Toggle Pane Focus"),
        ("right", "focus_tracks", "Focus Tracks"),
        ("left", "focus_albums", "Focus Albums"),
        ("minus", "volume_down", "Volume -5%"),
        ("bracket_left", "volume_down", "Volume -5%"),
        ("equal", "volume_up", "Volume +5%"),
        ("plus", "volume_up", "Volume +5%"),
        ("bracket_right", "volume_up", "Volume +5%"),
        ("comma", "prev_song", "Previous Track"),
        ("period", "next_song", "Next Track"),
    ]

    def __init__(self):
        super().__init__()
        self.player = Player()
        self.albums = get_albums()

    def compose(self) -> ComposeResult:
        self.header = MusicHeader(self.player, id="header-container")
        yield self.header
        with Horizontal(id="panes-container"):
            yield ListView(*[AlbumItem(a) for a in self.albums], id="album-list")
            yield ListView(id="track-list")

    def on_mount(self):
        album_list = self.query_one("#album-list", ListView)
        if album_list.children:
            album_list.index = 0
        album_list.focus()
        self.set_interval(0.25, self.update_status_bar)

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        if event.list_view.id == "album-list" and event.item:
            self.update_track_list(event.item.album)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        if event.list_view.id == "track-list" and event.item:
            self.play_song(event.item.song)
        elif event.list_view.id == "album-list" and event.item:
            self.action_focus_tracks()

    def update_track_list(self, album: Album):
        track_list = self.query_one("#track-list", ListView)
        track_list.clear()
        
        curr_path = self.player.currently_playing()
        playing_idx = None
        
        for idx, song in enumerate(album.songs):
            track_list.append(TrackItem(song, idx + 1))
            if curr_path and song.path.resolve() == curr_path.resolve():
                playing_idx = idx
                
        if playing_idx is not None:
            track_list.index = playing_idx
        elif album.songs:
            track_list.index = 0
        self.update_track_styles()

    def play_song(self, song: Song):
        self.player.play(str(song.path))
        self.update_status_bar()

    def find_song_by_path(self, path: Path) -> Song | None:
        return next((s for a in self.albums for s in a.songs if s.path.resolve() == path.resolve()), None) if path else None

    def update_status_bar(self) -> None:
        if self.player.is_loaded() and not self.player.paused and not self.player.is_busy():
            self.action_next_song()
            return

        if not self.player.is_loaded():
            self.header.update_status("Unknown Title", "Unknown Artist", "Unknown Album", "0:00 - 0:00", 0.0)
            return

        current, total = self.player.get_position(), self.player.get_duration()
        time_str = f"{int(current)//60}:{int(current)%60:02d}/{int(total)//60}:{int(total)%60:02d}"
        progress_pct = current / total if total > 0 else 0.0
        
        song = self.find_song_by_path(self.player.currently_playing())
        title = song.title if song else self.player.currently_playing().stem
        artist = song.artist if song else "Unknown Artist"
        album = song.album if song else "Unknown Album"
        
        self.header.update_status(title, artist, album, time_str, progress_pct)
        self.update_track_styles()

    def action_pause(self) -> None:
        self.player.pause()
        self.update_status_bar()

    def action_toggle_focus(self) -> None:
        (self.query_one("#track-list") if self.query_one("#album-list").has_focus else self.query_one("#album-list")).focus()

    def action_focus_tracks(self) -> None: self.query_one("#track-list").focus()
    def action_focus_albums(self) -> None: self.query_one("#album-list").focus()

    def action_volume_up(self) -> None:
        self.player.set_volume(self.player.get_volume() + 5)
        self.update_status_bar()

    def action_volume_down(self) -> None:
        self.player.set_volume(self.player.get_volume() - 5)
        self.update_status_bar()

    def action_prev_song(self) -> None:
        if not self.player.is_loaded(): return
        song = self.find_song_by_path(self.player.currently_playing())
        if not song: return
        for album in self.albums:
            if song in album.songs:
                idx = album.songs.index(song)
                if idx > 0:
                    self.play_song(album.songs[idx - 1])
                    self.query_one("#track-list", ListView).index = idx - 1
                return

    def action_next_song(self) -> None:
        if not self.player.is_loaded(): return
        song = self.find_song_by_path(self.player.currently_playing())
        if not song: return
        for album in self.albums:
            if song in album.songs:
                idx = album.songs.index(song)
                if idx + 1 < len(album.songs):
                    self.play_song(album.songs[idx + 1])
                    self.query_one("#track-list", ListView).index = idx + 1
                else:
                    self.player.stop()
                    self.update_status_bar()
                return

    def update_track_styles(self):
        try:
            curr_path = self.player.currently_playing()
            for item in self.query_one("#track-list", ListView).children:
                if isinstance(item, TrackItem):
                    is_playing = curr_path and item.song.path.resolve() == curr_path.resolve()
                    item.query_one(".track-item-label", Label).set_class(bool(is_playing), "playing")
        except:
            pass

if __name__ == "__main__":
    musicPlayer().run()