from entities.base_entity import Entity
from settings import HEIGHT

class PlayerBullet(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=2, name=''):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.speed = 225
        self.name = name

    def update(self, dt):
        self.rect.y -= self.speed * dt
        if self.rect.bottom < 0:
            self.kill()

class EnemyBullet(Entity):
    def __init__(self, scene, groups, pos, alignment, image, z=2, name=''):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.speed = 50
        self.name = name

    def update(self, dt):
        self.rect.y += self.speed * dt
        if self.rect.bottom > self.scene.floor_height:
            self.kill()