import os
from pathlib import Path
from mutagen import File
from mutagen.id3 import ID3

class Song:
    def __init__(self, path: Path):
        self.path = path
        self.title = path.stem
        self.artist = "Unknown Artist"
        self.album = "Unknown Album"
        self.year = "Unknown Date"
        self.track_num = 1
        self.cover_data = None
        
        try:
            audio = File(path)
            if not audio:
                return

            if path.suffix.lower() == ".mp3":
                tags = ID3(path)
                self.title = str(tags.get("TIT2", [self.title])[0]).strip()
                self.artist = str(tags.get("TPE1", [self.artist])[0]).strip()
                self.album = str(tags.get("TALB", [self.album])[0]).strip()
                
                date = tags.get("TDRC", tags.get("TYER", None))
                if date:
                    self.year = str(date[0]).strip()[:4]
                
                track_tag = tags.get("TRCK")
                if track_tag:
                    try:
                        self.track_num = int(str(track_tag[0]).split("/")[0].strip())
                    except ValueError:
                        pass
                
                apic = [k for k in tags.keys() if k.startswith("APIC")]
                if apic:
                    self.cover_data = tags[apic[0]].data
            else:
                self.title = str(audio.get("title", [self.title])[0]).strip()
                self.artist = str(audio.get("artist", [self.artist])[0]).strip()
                self.album = str(audio.get("album", [self.album])[0]).strip()
                
                date = audio.get("date", audio.get("year", None))
                if date:
                    self.year = str(date[0]).strip()[:4]
                
                track_tag = audio.get("tracknumber", None)
                if track_tag:
                    try:
                        self.track_num = int(str(track_tag[0]).split("/")[0].strip())
                    except ValueError:
                        pass
                
                if hasattr(audio, "pictures") and audio.pictures:
                    self.cover_data = audio.pictures[0].data
        except:
            pass

class Album:
    def __init__(self, name: str, artist: str, year: str, songs: list):
        self.name = name
        self.artist = artist
        self.year = year
        self.songs = sorted(songs, key=lambda s: s.track_num)
        
        self.cover_data = next((s.cover_data for s in self.songs if s.cover_data), None)

def get_songs():
    songs_dir = Path("songs")
    if not songs_dir.exists() or not songs_dir.is_dir():
        return []
    songs = [Song(f) for f in songs_dir.iterdir() if f.suffix.lower() in [".mp3", ".wav", ".flac", ".aac", ".ogg"]]
    return sorted(songs, key=lambda s: s.title.lower())

def get_albums():
    grouped = {}
    for song in get_songs():
        grouped.setdefault((song.album.lower(), song.artist.lower()), []).append(song)
        
    albums = []
    for key, album_songs in grouped.items():
        album_name = album_songs[0].album
        artist = album_songs[0].artist
        year = next((s.year for s in album_songs if s.year not in ("Unknown Date", "Unknown Year")), "Unknown Year")
        albums.append(Album(album_name, artist, year, album_songs))
        
    return sorted(albums, key=lambda a: a.name.lower())