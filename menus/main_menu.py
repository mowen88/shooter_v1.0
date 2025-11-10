import pygame
from settings import FINGERS, WIDTH, TILESIZE, SAVE_DATA, DEFAULT_DATA
from entities.base_entity import Entity
from game_scene import GameScene

class MenuItem(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name='', selected_image=None):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.selected = False
        self.unselected_image = image
        self.selected_image = selected_image
    
    def custom_draw(self, screen):
        if self.selected:
            surf = self.selected_image
        else:
            surf = self.unselected_image
        screen.blit(surf, self.rect)

class MainMenu():
    def __init__(self, app, scene):
        self.app = app
        self.scene = scene
        self.sprites = pygame.sprite.Group()
        self.title_name = "Main Menu"
        self.selections = ['Continue', 'New Game', 'Options', 'Exit']
        self.selection = None
        self.selected_colour = (255, 0, 64)
        self.normal_colour = (255, 255, 255)
        self.create_menu()
    
    def create_menu(self):
        self.sprites.empty()
        items = []
        start_y = TILESIZE * 4
        for index, item in enumerate(self.selections):
            image = self.app.small_font.render(item, False, self.normal_colour)
            selected_image = self.app.small_font.render(item, False, self.selected_colour)
            sprite = MenuItem(scene=self.scene,
                          groups=[self.sprites],
                          pos=(WIDTH // 2, start_y + index * TILESIZE),
                          alignment='midtop',
                          image=image,
                          selected_image=selected_image,
                          name=item)
            items.append(sprite)
        return items

    def update_selection(self):
        if FINGERS:
            # Reset all items
            self.selection = None
            for item in self.sprites:
                item.selected = False
            
            # Find touched item that was also touched at start
            for finger_data in FINGERS.values():
                for item in self.sprites:
                    current_touch = item.rect.collidepoint(finger_data['current_pos'])
                    start_touch = item.rect.collidepoint(finger_data['start_pos'])
                    
                    if current_touch and start_touch:
                        self.selection = item.name
                        item.selected = True
                        return
                    
        elif self.selection:
            self.change_menu(self.selection)
            self.selection = None
        
    def change_menu(self, selection):
        if selection == 'Options':
            from menus.options_menu import OptionsMenu  
            self.scene.menu = OptionsMenu(self.app, self.scene)

        elif selection == 'New Game':
            SAVE_DATA.update(DEFAULT_DATA)
            self.app.audio.stop_music()
            self.app.audio.play_sfx('select_game')
            self.scene.transition.on_complete = lambda: self.scene.push(GameScene(self.app))
            
        elif selection == 'Continue':
            self.scene.app.read_file('save_data.json', SAVE_DATA)
            self.app.audio.stop_music()
            self.app.audio.play_sfx('select_game')
            self.scene.transition.on_complete = lambda: self.scene.push(GameScene(self.app))

        else:
            self.app.quit_game()

    def update(self, dt):
        if self.scene.transition.counter != 0:
            return
        self.update_selection()

    def draw(self, screen):

        # draw title
        self.app.draw_text(self.app.big_font, self.title_name, (WIDTH // 2, TILESIZE * 2), alignment='midtop', colour=(255, 255, 255))

        # draw menu
        for sprite in self.sprites:
            sprite.custom_draw(screen)

        if self.scene.transition.counter != 0:
            return
