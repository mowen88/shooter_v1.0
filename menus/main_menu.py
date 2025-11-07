import pygame
from settings import DEFAULT_DATA, SAVE_DATA, WIDTH, TILESIZE
from settings import ACTIONS
from game_scene import GameScene

class MainMenu():
    def __init__(self, app, scene):
        self.app = app
        self.scene = scene
        self.title_name = "Main Menu"
        self.selections = ['Continue', 'New Game', 'Options', 'Exit']
        self.selected_index = 0
        self.prev_index = 0
        self.current_selection = self.selections[self.selected_index]
        self.previous_selection_index = self.selected_index
        self.selected_colour = (255, 0, 64)
        self.normal_colour = (255, 255, 255)
        self.cursor_width = 0

    def navigate_y(self):
        if self.scene.transition.counter != 0:
            return

        if ACTIONS['pressed']['down']:
            self.app.audio.play_sfx('navigate_menu')
            self.selected_index = (self.selected_index + 1) % len(self.selections)
        elif ACTIONS['pressed']['up']:
            self.app.audio.play_sfx('navigate_menu')
            self.selected_index = (self.selected_index - 1) % len(self.selections)

        self.current_selection = self.selections[self.selected_index]

        if ACTIONS['pressed']['fire']:
            self.app.audio.play_sfx('select_menu')
            if self.current_selection == 'Exit':
                self.app.quit_game()
            elif self.current_selection == 'New Game':
                self.scene.transition.on_complete = lambda: self.scene.push(GameScene(self.app))
                SAVE_DATA.update(DEFAULT_DATA)
                self.app.audio.stop_music()
                self.app.audio.play_sfx('select_game')

            elif self.current_selection == 'Continue':
                self.scene.transition.on_complete = lambda: self.scene.push(GameScene(self.app))
                self.scene.app.read_file('save_data.json', SAVE_DATA)
                self.app.audio.stop_music()
                self.app.audio.play_sfx('select_game')

            else:
                self.change_menu(self.current_selection)
            
    def change_menu(self, selection):
        if selection == 'Options':
            from menus.options_menu import OptionsMenu  
            self.scene.menu = OptionsMenu(self.app, self.scene)

    def cursor_blink(self, dt):
        if self.previous_selection_index != self.selected_index:
            self.cursor_width = 0
        
        self.previous_selection_index = self.selected_index

        self.cursor_width += 50 *  dt
        self.cursor_width = min(TILESIZE // 2, self.cursor_width)

    def update(self, dt):
        if self.scene.transition.counter != 0:
            return
        self.navigate_y()
        self.cursor_blink(dt)

    def draw(self, screen):
        selections = []
        # draw title
        self.app.draw_text(self.app.big_font, self.title_name, (WIDTH // 2, TILESIZE * 2), alignment='midtop', colour=(255, 255, 255))
        
        # draw menu items
        for index, item in enumerate(self.selections):
            colour = self.selected_colour if item == self.current_selection else self.normal_colour
            self.app.draw_text(self.app.small_font, item, (WIDTH // 2, TILESIZE * 4 + index * TILESIZE), alignment='midtop', colour=colour)
            selection_image = self.app.small_font.render(item, False, colour)
            selection_rect = selection_image.get_rect()
            selection_rect.midtop = (WIDTH // 2, TILESIZE * 4 + index * TILESIZE)
            selections.append(selection_rect)

        # draw cursors
        left_cursor = pygame.Rect(0, 0, self.cursor_width, self.cursor_width)
        right_cursor = pygame.Rect(0, 0, self.cursor_width, self.cursor_width)

        if self.scene.transition.counter != 0:
            return

        left_cursor.midright = selections[self.selected_index].midleft - pygame.Vector2(10, 0)
        pygame.draw.polygon(screen, self.selected_colour, [
            (left_cursor.right, left_cursor.top),
            (left_cursor.left - 1, left_cursor.centery),
            (left_cursor.right, left_cursor.bottom-1)
        ],
        1)

        right_cursor.midleft = selections[self.selected_index].midright + pygame.Vector2(10, 0)
        pygame.draw.polygon(screen, self.selected_colour, [
            (right_cursor.left, right_cursor.top),
            (right_cursor.right + 1, right_cursor.centery),
            (right_cursor.left, right_cursor.bottom-1)
        ],
        1)