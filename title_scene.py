import pygame, random
from base_scene import BaseScene
from settings import WIDTH, HEIGHT, TILESIZE
from entities.base_entity import MenuParticle
from menus.main_menu import MainMenu

class TitleScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.create_particles(count=200)
        self.menu = MainMenu(app, self)
        self.app.audio.play_music('title_music')

    def create_particles(self, count):
        for _ in range(count):
            particle = MenuParticle(scene=self,
                   groups=[self.update_group, self.draw_group],
                   pos=(random.random() * WIDTH, random.random() * HEIGHT),
                   alignment='center',
                   image=pygame.Surface((random.random() * TILESIZE * 2, random.random() * TILESIZE * 2)).convert_alpha(),
                   speed=random.randint(20, 40))
            
            particle.image.fill((3, 25, 63))
    
    def update(self, dt):
        self.menu.update(dt)
        self.update_group.update(dt)
        self.transition.update(dt)

    def draw(self, screen):
        screen.fill((0, 0, 0))
        self.draw_group.draw(screen)
        self.menu.draw(screen)
        self.transition.draw(screen)