from settings import ACTIONS, VOLUME, SAVE_DATA
from menus.difficulty_menu import DifficultyMenu

class AudioMenu(DifficultyMenu):
    def __init__(self, app, scene):
        super().__init__(app, scene)
        self.title_name = "Audio"
        self.saved_SFX = VOLUME['SFX']
        self.saved_music = VOLUME['Music']
        self.selections = [f'SFX vol: {self.saved_SFX}', f'Music vol: {self.saved_music}', 'Back']
        self.SFX_options = [0,1,2,3,4,5,6,7,8,9,10]
        self.music_options = [0,1,2,3,4,5,6,7,8,9,10]
        self.SFX_index = self.SFX_options.index(self.saved_SFX)
        self.music_index = self.music_options.index(self.saved_music)
        self.current_selection = self.selections[0]
    
    def navigate_x(self):

        if self.selected_index == 0:
            if ACTIONS['pressed']['right']:
                self.app.audio.play_sfx('navigate_menu')
                self.app.audio.set_volume(VOLUME['SFX'] * 0.1)
                self.SFX_index = min(self.SFX_index + 1, len(self.SFX_options) - 1)
                self.selections[0] = f'SFX vol:{self.SFX_options[self.SFX_index]}'
                VOLUME['SFX'] = self.SFX_options[self.SFX_index]

            elif ACTIONS['pressed']['left']:
                self.app.audio.play_sfx('navigate_menu')
                self.app.audio.set_volume(VOLUME['SFX'] * 0.1)
                self.SFX_index = max(self.SFX_index - 1, 0)
                self.selections[0] = f'SFX vol:{self.SFX_options[self.SFX_index]}'
                VOLUME['SFX'] = self.SFX_options[self.SFX_index]

        elif self.selected_index == 1:
            if ACTIONS['pressed']['right']:
    
                self.music_index = min(self.music_index + 1, len(self.music_options) - 1)
                self.selections[1] = f'Music vol:{self.music_options[self.music_index]}'
                VOLUME['Music'] = self.music_options[self.music_index]
                self.app.audio.play_sfx('navigate_menu')
                self.app.audio.set_music_volume(VOLUME['Music'] * 0.1)

            elif ACTIONS['pressed']['left']:
                
                self.music_index = max(self.music_index - 1, 0)
                self.selections[1] = f'Music vol:{self.music_options[self.music_index]}'
                VOLUME['Music'] = self.music_options[self.music_index]
                self.app.audio.set_music_volume(VOLUME['Music'] * 0.1)
                
