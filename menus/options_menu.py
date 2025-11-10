from menus.main_menu import MainMenu
from settings import ACTIONS

class OptionsMenu(MainMenu):
    def __init__(self, app, scene):
        super().__init__(app, scene)
        self.title_name = "Options"
        self.selections = ['Audio', 'Difficulty', 'Back']
        self.create_menu()

    def change_menu(self, selection):
        if selection == 'Difficulty':
            from menus.difficulty_menu import DifficultyMenu  
            self.scene.menu = DifficultyMenu(self.app, self.scene)
        elif selection == 'Audio':
            from menus.audio_menu import AudioMenu  
            self.scene.menu = AudioMenu(self.app, self.scene)   
        else:
            from menus.main_menu import MainMenu  
            self.scene.menu = MainMenu(self.app, self.scene)


        