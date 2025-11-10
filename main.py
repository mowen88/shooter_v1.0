import pygame, sys, json, asyncio
from audio import Audio
from settings import FPS, FINGERS, WIDTH, HEIGHT, RES, SAVE_DATA, HI_SCORE
from splash_screens import PygameSplashScreen
from title_scene import TitleScene
from pygame.math import Vector2 as Vec2

class App:
    def __init__(self):
        pygame.init()
        self.audio = Audio()
        self.screen = pygame.display.set_mode(RES, pygame.SCALED)
        self.touch_pos = pygame.math.Vector2()
        
        # pixelate for browser web version
        if sys.platform == "emscripten":
            import platform
            platform.window.canvas.style.imageRendering = 'pixelated'
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.controller = None
        self.big_font = pygame.font.Font('assets/font/edunline.ttf', 22)
        self.small_font = pygame.font.Font('assets/font/homespun.ttf', 10)
        self.scene = TitleScene(self)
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

        # Touch states are handled per finger, no global reset needed
        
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
            
            if event.type == pygame.FINGERDOWN:
                finger_pos = Vec2(event.x * WIDTH, event.y * HEIGHT)
                FINGERS[event.finger_id] = {
                    'start_pos': finger_pos,
                    'current_pos': finger_pos
                }

            if event.type == pygame.FINGERUP:
                if event.finger_id in FINGERS:
                    del FINGERS[event.finger_id]
            
            if event.type == pygame.FINGERMOTION:
                if event.finger_id in FINGERS:
                    FINGERS[event.finger_id]['current_pos'] = Vec2(event.x * WIDTH, event.y * HEIGHT)

            # Handle keyboard events for development/debugging only
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.quit_game()
                # Add any other development keys you might need
    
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