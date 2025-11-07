import pygame, os
from settings import VOLUME

class Audio:
    def __init__(self):
        pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        self.sounds = {}
        self.music_on = True
        self.sfx = self.import_sfx('audio/sfx')

    def set_music_volume(self, new_volume):
        pygame.mixer.music.set_volume(new_volume)

    def set_volume(self, new_volume):
        for sound in self.sfx.values():
            sound.set_volume(new_volume)
    
    def toggle_music(self):
        self.music_on = not self.music_on
    
    def play_music(self, track_name):
        pygame.mixer.music.load(f'audio/music/{track_name}.mp3')
        pygame.mixer.music.set_volume(int(VOLUME['Music']) * 0.1)
        pygame.mixer.music.play(-1, int(VOLUME['Music']), 5000)

    def stop_music(self, fadeout_time=500):
        pygame.mixer.music.fadeout(fadeout_time)
    
    def play_sfx(self, sfx_name, loops=0):
        if sfx_name in self.sfx:
            self.sfx[sfx_name].play(loops=loops)

    def stop_sfx(self, sfx_name):
        if sfx_name in self.sfx:
            self.sfx[sfx_name].stop()

    def import_sfx(self, path, volume=0.2):
        sfx_dict = {}

        for root, _, sfx_files in os.walk(path):
            for sfx in sfx_files:
                full_path = os.path.join(root, sfx)
                sfx_name, sfx_ext = os.path.splitext(sfx)

                if sfx_ext.lower() == '.wav':
                    sound = pygame.mixer.Sound(full_path)
                    sound.set_volume(volume)
                    sfx_dict[sfx_name] = sound

        return sfx_dict
    