from settings import ACTIONS, DEFAULT_DATA
from menus.main_menu import MainMenu

class DifficultyMenu(MainMenu):
    def __init__(self, app, scene):
        super().__init__(app, scene)
        self.title_name = "Difficulty"
        self.saved_difficulty = DEFAULT_DATA['Difficulty']
        self.selections = [self.saved_difficulty, 'Back']
        self.options = ['Easy', 'Medium', 'Hard']
        self.options_index = self.options.index(self.saved_difficulty)
        self.current_selection = self.selections[0]
    
    def navigate_x(self):
        if self.current_selection == 'Back':
            return
        
        if ACTIONS['pressed']['right']:
            self.app.audio.play_sfx('navigate_menu')
            self.options_index = (self.options_index + 1) % len(self.options)
            self.selections[0] = self.options[self.options_index]
            DEFAULT_DATA['Difficulty'] = self.options[self.options_index]

        elif ACTIONS['pressed']['left']:
            self.app.audio.play_sfx('navigate_menu')
            self.options_index = (self.options_index - 1) % len(self.options)
            self.selections[0] = self.options[self.options_index]
            DEFAULT_DATA['Difficulty'] = self.options[self.options_index]

    def change_menu(self, selection):
        if selection == 'Back':
            from menus.options_menu import OptionsMenu  
            self.scene.menu = OptionsMenu(self.app, self.scene)

    def update(self, dt):
        if self.scene.transition.counter != 0:
            return
        self.navigate_y()
        self.navigate_x()
        self.cursor_blink(dt)