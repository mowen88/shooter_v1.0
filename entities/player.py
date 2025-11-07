import pygame
from settings import ACTIONS
from entities.base_entity import AnimatedEntity
from entities.bullets import PlayerBullet
from timers import Timer

class Player(AnimatedEntity):
    def __init__(self, scene, groups, pos, alignment, image, z=0, name=''):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.speed = 120
        self.health = 3
        self.bullet_collision_bonus = 10  # Points awarded for bullet collision
        self.animation_timer = Timer(0.1, self.next_frame)
    
    def fire_bullet(self):
        self.scene.app.audio.play_sfx('player_bullet')
        x = int(self.rect.centerx)
        y = self.rect.top

        return PlayerBullet(scene=self.scene,
                              groups=[self.scene.player_bullets,
                                      self.scene.update_group,
                                      self.scene.draw_group],
                              pos=(x, y),
                              alignment='midbottom',
                              image=pygame.image.load('assets/bullets/player/0.png').convert_alpha(),
                              name='default',
                              z=2)

    def input(self, dt):
        if self.scene.transition.counter == 0:
            if ACTIONS['pressed']['fire'] and len(self.scene.player_bullets) < 1:
                self.fire_bullet()

            if ACTIONS['held']['left']:
                self.rect.x -= self.speed * dt
            elif ACTIONS['held']['right']:
                self.rect.x += self.speed * dt

    def update(self, dt):
        self.animation_timer.update(dt)
        
        if not self.scene.game_over:
            self.input(dt)

        # Keep player within screen bounds
        self.rect.clamp_ip(self.scene.app.screen.get_rect())

    