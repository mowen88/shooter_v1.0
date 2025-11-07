import pygame 
from settings import RES

class Transition:
    def __init__(self, app, duration=0.5, colour=(255, 255, 255)):
        self.app = app
        self.duration = duration
        self.counter = 1
        self.on_complete = None
        self.surface = pygame.Surface(RES)
        self.surface.fill(colour)

    def update(self, dt):
        self.app.block_input = self.counter != 0
        if self.on_complete is not None:
            self.counter = min(1, self.counter + dt / self.duration)
            if self.counter >= 1: 
                self.on_complete()
        else:
            self.counter = max(0, self.counter - dt / self.duration)
    
    def draw(self, screen):
        if self.counter == 0:
            return
        self.surface.set_alpha(int(self.counter * 255))
        screen.blit(self.surface, (0, 0))