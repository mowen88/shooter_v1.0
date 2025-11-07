import pygame
from transition import Transition

class BaseScene:
    def __init__(self, app):
        self.app = app
        self.transition = Transition(app)
        self.update_group = pygame.sprite.Group()
        self.draw_group = pygame.sprite.Group()
    
    def push(self, scene):
        self.app.scene = scene

    def update(self, dt):
        pass

    def draw(self, screen):
        pass