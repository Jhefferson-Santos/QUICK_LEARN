import math
from array import array
from pathlib import Path

import pygame


MUSIC_PATH = Path(__file__).with_name("assets") / "trilha_ambiente.ogg"
MUSIC_VOLUME = 0.12


class SoundBank:
    """Gerencia a trilha de fundo e os efeitos sonoros sintetizados."""

    def __init__(self):
        self.enabled = True
        self.available = False
        self.sounds = {}
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.sounds = {
                "jump": self._make([(520, .06, .22), (720, .08, .18)]),
                "correct": self._make([(660, .07, .22), (880, .10, .24)]),
                "bonus": self._make([(660, .06, .20), (880, .06, .22), (1100, .12, .25)]),
                "wrong": self._make([(240, .10, .22), (150, .18, .24)]),
                "hit": self._make([(115, .16, .30)]),
                "start": self._make([(440, .06, .18), (660, .08, .20), (880, .12, .22)]),
                "win": self._make([(523, .10, .22), (659, .10, .22), (784, .10, .24), (1047, .22, .28)]),
                "lose": self._make([(330, .12, .20), (247, .14, .22), (165, .24, .24)]),
            }
            self.available = True
        except pygame.error:
            self.enabled = False
        self.music_available = self.available and self._start_music()

    @staticmethod
    def _start_music():
        try:
            pygame.mixer.music.load(str(MUSIC_PATH))
            pygame.mixer.music.set_volume(MUSIC_VOLUME)
            pygame.mixer.music.play(loops=-1)
        except (pygame.error, OSError):
            return False
        return True

    @staticmethod
    def _make(pattern):
        rate = 22050
        samples = array("h")
        for frequency, duration, volume in pattern:
            count = max(1, int(rate * duration))
            attack = max(1, int(rate * .008))
            release = max(1, int(rate * .035))
            for i in range(count):
                envelope = min(1.0, i / attack, (count - i) / release)
                value = math.sin(math.tau * frequency * i / rate)
                samples.append(int(32767 * volume * envelope * value))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if self.available and self.enabled and name in self.sounds:
            self.sounds[name].play()

    def toggle(self):
        if not self.available:
            return False
        self.enabled = not self.enabled
        if not self.enabled:
            pygame.mixer.stop()
        if self.music_available:
            if self.enabled:
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.pause()
        return self.enabled

