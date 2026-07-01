import pygame
from mutagen import File
from pathlib import Path

class Player:
    def __init__(self):
        pygame.mixer.init()
        self.current_song = None
        self.paused = False
        self.duration = 0
        pygame.mixer.music.set_volume(0.4)

    def play(self, path: str):
        pygame.mixer.music.stop()
        pygame.mixer.music.load(path)
        
        try:
            audio = File(path)
            self.duration = audio.info.length if audio and audio.info else 0
        except:
            self.duration = 0
        
        pygame.mixer.music.play()
        self.current_song = Path(path)
        self.paused = False

    def get_duration(self) -> float: return self.duration
    def currently_playing(self) -> Path: return self.current_song
    def is_playing(self) -> bool: return self.current_song is not None and not self.paused
    def is_loaded(self) -> bool: return self.current_song is not None
    def is_busy(self) -> bool: return pygame.mixer.music.get_busy()

    def pause(self):
        if not self.current_song:
            return
        pygame.mixer.music.unpause() if self.paused else pygame.mixer.music.pause()
        self.paused = not self.paused
            
    def get_position(self) -> float:
        if not self.current_song:
            return 0.0
        pos = pygame.mixer.music.get_pos()
        return max(0.0, pos / 1000.0)

    def get_volume(self) -> int:
        return round(pygame.mixer.music.get_volume() * 100)

    def set_volume(self, percentage: int):
        pygame.mixer.music.set_volume(max(0, min(100, percentage)) / 100.0)

    def stop(self):
        pygame.mixer.music.stop()
        self.current_song, self.paused, self.duration = None, False, 0