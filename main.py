import pygame, sys, json, asyncio
from audio import Audio
from settings import FPS, RES, ACTIONS, SAVE_DATA, HI_SCORE
from splash_screens import PygameSplashScreen

class App:
    def __init__(self):
        pygame.init()
        self.audio = Audio()
        self.screen = pygame.display.set_mode(RES, pygame.SCALED | pygame.FULLSCREEN)
        
        # pixelate for browser web version
        if sys.platform == "emscripten":
            import platform
            platform.window.canvas.style.imageRendering = 'pixelated'
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.controller = None
        self.big_font = pygame.font.Font('assets/font/edunline.ttf', 22)
        self.small_font = pygame.font.Font('assets/font/homespun.ttf', 10)
        self.scene = PygameSplashScreen(self)
        self.read_file('save_data.json', SAVE_DATA)
        self.read_file('hi_score.json', HI_SCORE)

    def read_file(self, filepath, data):
        with open(filepath, "r") as read_save_file:
            save_json = json.load(read_save_file)
            data.update(save_json)

    def write_file(self, filepath, data):
        with open(filepath, "w") as write_save_file:
            json.dump(data, write_save_file)
    
    def draw_text(self, font, text, pos, alignment='center', colour=(255, 255, 255)):
        surf = font.render(str(text), False, colour)
        rect = surf.get_rect()
        setattr(rect, alignment, pos) 
        self.screen.blit(surf, rect)
    
    def quit_game(self):
        self.write_file('save_data.json', SAVE_DATA)
        self.write_file('hi_score.json', HI_SCORE)
        self.running = False
        pygame.quit()
        sys.exit()
    
    def get_events(self, events):

        # Reset the pressed and released actions
        for action in ACTIONS['pressed']:
            ACTIONS['pressed'][action] = False
        for action in ACTIONS['released']:
            ACTIONS['released'][action] = False
        
        for event in events:
            if event.type == pygame.QUIT:
                self.quit_game()

            if event.type == pygame.JOYDEVICEADDED:
                pygame.joystick.Joystick(event.device_index)
                self.controller = pygame.joystick.Joystick(0)
                print('Joystick connected')
            
            if event.type == pygame.JOYDEVICEREMOVED:
                self.controller = None
                print('Joystick disconnected')
            
            if self.controller:
                if event.type == pygame.JOYBUTTONDOWN:
                    if event.button == 6:
                        ACTIONS['pressed']['pause'] = True
                    if event.button == 0:
                        ACTIONS['pressed']['fire'] = True
                    if event.button == 13:
                        ACTIONS['pressed']['left'] = True
                    if event.button == 14:
                        ACTIONS['pressed']['right'] = True
                    if event.button == 11:
                        ACTIONS['pressed']['up'] = True
                    if event.button == 12:
                        ACTIONS['pressed']['down'] = True

                if event.type == pygame.JOYBUTTONUP:
                    if event.button == 6:
                        ACTIONS['released']['pause'] = False
                    if event.button == 0:
                        ACTIONS['released']['fire'] = False
                    if event.button == 13:
                        ACTIONS['released']['left'] = False
                    if event.button == 14:
                        ACTIONS['released']['right'] = False
                    if event.button == 11:
                        ACTIONS['released']['up'] = False
                    if event.button == 12:
                        ACTIONS['released']['down'] = False

                ACTIONS['held']['pause'] = self.controller.get_button(6)
                ACTIONS['held'][ 'fire'] = self.controller.get_button(0)
                ACTIONS['held']['left'] = self.controller.get_button(13)
                ACTIONS['held']['right'] = self.controller.get_button(14)
                ACTIONS['held']['up'] = self.controller.get_button(11)
                ACTIONS['held']['down'] = self.controller.get_button(12)

            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.quit_game()
                    # if event.key == pygame.K_F11:
                    #     pygame.display.toggle_fullscreen()
                    if event.key == pygame.K_RETURN:
                        ACTIONS['pressed']['pause'] = True
                    if event.key == pygame.K_SPACE:
                        ACTIONS['pressed']['fire'] = True
                    if event.key == pygame.K_LEFT:
                        ACTIONS['pressed']['left'] = True
                    if event.key == pygame.K_RIGHT:
                        ACTIONS['pressed']['right'] = True
                    if event.key == pygame.K_UP:
                        ACTIONS['pressed']['up'] = True
                    if event.key == pygame.K_DOWN:
                        ACTIONS['pressed']['down'] = True

                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_RETURN:
                        ACTIONS['released']['pause'] = False
                    if event.key == pygame.K_SPACE:
                        ACTIONS['released']['fire'] = False
                    if event.key == pygame.K_LEFT:
                        ACTIONS['released']['left'] = False
                    if event.key == pygame.K_RIGHT:
                        ACTIONS['released']['right'] = False
                    if event.key == pygame.K_UP:
                        ACTIONS['released']['up'] = False
                    if event.key == pygame.K_DOWN:                      
                        ACTIONS['released']['down'] = False

                keys = pygame.key.get_pressed()
                ACTIONS['held']['pause'] = keys[pygame.K_RETURN]
                ACTIONS['held']['fire'] = keys[pygame.K_SPACE]
                ACTIONS['held']['left'] = keys[pygame.K_LEFT]
                ACTIONS['held']['right'] = keys[pygame.K_RIGHT]
                ACTIONS['held']['up'] = keys[pygame.K_UP]
                ACTIONS['held']['down'] = keys[pygame.K_DOWN]
    
    def update(self, dt):
        self.scene.update(dt)
    
    def draw(self, screen):
        screen.fill((10,80,100))
        self.scene.draw(screen)
        pygame.display.flip()
        pygame.display.set_caption(f"FPS: {self.clock.get_fps():.2f}")
    
    async def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            events = pygame.event.get()
            self.get_events(events)
            self.update(dt)
            self.draw(self.screen)
            await asyncio.sleep(0)

if __name__ == "__main__":
    app = App()
    asyncio.run(app.run())