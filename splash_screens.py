import pygame
from base_scene import BaseScene
from settings import WIDTH, HEIGHT
from title_scene import TitleScene

class PygameSplashScreen(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self.duration = 2.0
        self.logo_image = pygame.image.load('assets/media/pygame_logo.png').convert_alpha()
        self.logo_rect = self.logo_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10))
        self.text_image = self.app.small_font.render('Made with', True, (255, 255, 255))
        self.text_rect = self.text_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))

    def update(self, dt):
        self.duration -= dt
        if self.duration <= 0:
            self.transition.on_complete = lambda: self.push(DeveloperSplashScreen(self.app))

        self.transition.update(dt)

    def draw(self, screen):
        screen.fill((0, 0, 0))
        screen.blit(self.logo_image, self.logo_rect)
        screen.blit(self.text_image, self.text_rect)
        self.transition.draw(screen)

class DeveloperSplashScreen(PygameSplashScreen):
    def __init__(self, app):
        super().__init__(app)

        self.logo_image = pygame.image.load('assets/media/mojosoft_logo.png').convert_alpha()
        self.logo_rect = self.logo_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 10))
        self.text_image = self.app.small_font.render('Developed by', True, (255, 255, 255))
        self.text_rect = self.text_image.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))

    def update(self, dt):
        self.duration -= dt
        if self.duration <= 0:
            self.transition.on_complete = lambda: self.push(TitleScene(self.app))

        self.transition.update(dt)
