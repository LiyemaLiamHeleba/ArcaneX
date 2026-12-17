from pathlib import Path

class Audio:
    def __init__(self):
        self.ready = False
        try:
            import pygame
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
            folder = Path(__file__).resolve().parent/'assets'/'sounds'
            self.sounds = {name: pygame.mixer.Sound(str(folder/(name+'.wav')))
                           for name in ('vanish','applause')}
            self.ready = True
        except Exception as exc:
            print('Audio unavailable:',exc)

    def play(self, event):
        if self.ready and event in self.sounds:
            self.sounds[event].play()

    def close(self):
        if self.ready:
            import pygame
            pygame.mixer.quit()
