import pygame, os, random
from timers import Timer
from settings import WIDTH, HEIGHT

class Entity(pygame.sprite.Sprite):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name=''):
        super().__init__(groups)
        self.scene = scene
        self.image = image
        self.rect = self.image.get_frect()
        setattr(self.rect, alignment, pos)
        self.z = z
        self.name = name

class Block(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name=''):
        super().__init__(scene, groups, pos, alignment, image, z, name)

class AnimatedEntity(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name=''):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.images = self.import_images(name)
        self.image = self.images[0]
        self.animation_timer = Timer(0.2, self.next_frame)

    def next_frame(self):
        self.image = self.images[(self.images.index(self.image) + 1) % len(self.images)]    
    
    def import_images(self, path):
        images = []
        for filename in os.listdir(path):
            image = pygame.image.load(os.path.join(path, filename)).convert_alpha()
            images.append(image)
        return images

    def update(self, dt):
        self.animation_timer.update(dt)

class MenuParticle(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name='', speed=0):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.speed = speed
        self.image.set_alpha(random.randint(0, 100))

    def update(self, dt):

        self.rect.x += self.speed * dt
        self.rect.y += self.speed * dt

        if self.rect.left > WIDTH:
            self.rect.right = 0
        if self.rect.top > HEIGHT:
            self.rect.bottom = 0
        if self.rect.right < 0:
            self.rect.left = WIDTH
        if self.rect.bottom < 0:
            self.rect.top = HEIGHT
