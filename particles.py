import pygame, random
from settings import TILESIZE, WIDTH
from entities.base_entity import Entity

class Particle(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name='', speed=0):
        super().__init__(scene, groups, pos, alignment, image, z, name)

        self.image.set_alpha(random.uniform(0.06 * self.rect.y, 0.08 * self.rect.y))  # More transparent when higher
        pygame.draw.circle(self.image, (255, 165, 0), (self.image.get_width() // 2, self.image.get_height() // 2), self.image.get_width() // 2)  # Orange circle
        self.speed = speed

    def update(self, dt):
        self.rect.x += self.speed * dt
        if self.rect.left > WIDTH:
            self.rect.right = 0

class Star(Particle):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name='', speed=0):
        super().__init__(scene, groups, pos, alignment, image, z, name, speed)
        self.image.fill((255, 255, 255))  # White color for stars
        self.image.set_alpha(random.uniform(0.2, 0.5) * 255)  # Stars are brighter

class FlashParticle(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name='', colour=(255,255,255)):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        
        self.size = 0
        self.master_image = pygame.Surface((TILESIZE * 2, TILESIZE * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.master_image, (colour), (TILESIZE, TILESIZE), TILESIZE)
        self.alpha = 255
    
    def inflate(self, dt):
        self.size += 300 * dt
        self.alpha -= 1000 * dt
        self.image = pygame.transform.scale(self.master_image, (self.size, self.size))
        self.image.set_alpha(self.alpha)
        self.rect = self.image.get_rect(center=self.rect.center)
    
    def update(self, dt):
        self.inflate(dt)
        if self.alpha <= 0:
            self.kill()
