import pygame, random
from entities.base_entity import AnimatedEntity
from entities.bullets import EnemyBullet
from settings import TILESIZE, WIDTH, HEIGHT
from timers import Timer

class Enemy(AnimatedEntity):
    def __init__(self, scene, groups, pos, alignment, image, z=2, name='', score=0):
        super().__init__(scene, groups, pos, alignment, image, z, name)
        self.score = score
        self.raycast_box = self.rect.inflate(-(TILESIZE-2), TILESIZE*4)  # Raycast box for detecting player below

    def fire_bullet(self):
        self.scene.app.audio.play_sfx('enemy_bullet')
        # round the x pos to align with pixels so it does not collide with more than 2 block pieces
        x = int(self.rect.centerx)
        y = self.rect.bottom
        
        return EnemyBullet(scene=self.scene,
                        groups=[self.scene.enemy_bullets, self.scene.update_group, self.scene.draw_group],
                        pos=(x, y),
                        alignment='midtop',
                        image=pygame.image.load('assets/bullets/enemy/0.png').convert_alpha(),
                        z=2)
    
    def update(self, dt):
        # Update the raycast box position to match the enemy's current position
        self.animation_timer.update(dt)
        self.raycast_box.midtop = self.rect.midbottom

class SpecialEnemy(Enemy):
    def __init__(self, scene, groups, pos, alignment, image, z=2, name='', score=0, speed=100):
        super().__init__(scene, groups, pos, alignment, image, z, name, score)
        self.speed = speed
        self.scene.app.audio.play_sfx('special_hum', loops=-1)

    def update(self, dt):
        self.animation_timer.update(dt)
        self.rect.x += self.speed * dt

        if self.speed < 0:
            if self.rect.right < 0:
                self.kill()
                self.scene.special_enemy = None
                self.scene.app.audio.stop_sfx('special_hum')
        elif self.rect.left > WIDTH:
            self.kill()
            self.scene.special_enemy = None
            self.scene.app.audio.stop_sfx('special_hum')

class Boss(Enemy):
    def __init__(self, scene, groups, pos, alignment, image, z=2, name='', score=0):
        super().__init__(scene, groups, pos, alignment, image, z, name, score)
        self.health = 100  # Example health value for the boss
        self.active = False
        self.dead = False
        self.kill_particle_timer = Timer(0.15, self.create_kill_particle)
        self.bullet_timer = Timer(self.scene.difficulty * 0.25, self.fire_bullet)
        self.death_duration = 4.0  # Duration before the boss is removed after death
        self.attack_height = TILESIZE * 4
        self.animation_timer = Timer(0.1, self.next_frame)
    
    def fire_bullet(self):
        if self.active and not self.dead and self.rect.centery >= self.attack_height:
        
            self.scene.app.audio.play_sfx('enemy_bullet')
            # round the x pos to align with pixels so it does not collide with more than 2 block pieces
            x = random.randint(int(self.rect.left), int(self.rect.right))
            y = self.rect.bottom
            
            return EnemyBullet(scene=self.scene,
                            groups=[self.scene.enemy_bullets, self.scene.update_group, self.scene.draw_group],
                            pos=(x, y),
                            alignment='midtop',
                            image=pygame.image.load('assets/bullets/enemy/0.png').convert_alpha(),
                            z=2)

    def move(self, dt):
        if self.active:
            self.rect.centery += 50 * dt  # Move down at a constant speed
            self.rect.centery = min(self.rect.centery, self.attack_height)  # Stop at a certain point
            if self.rect.centery >= self.attack_height:
                self.rect.x += 100 * dt * self.scene.direction
                
            if self.rect.right >= WIDTH or self.rect.left <= 0:
                self.scene.direction *= -1  # Change direction on hitting screen edges
                # Clamp the boss position to stay within screen bounds
                if self.rect.right >= WIDTH:
                    self.rect.right = WIDTH
                if self.rect.left <= 0:
                    self.rect.left = 0
    
    def flicker_image(self):
        flicker_surf = pygame.Surface(self.image.get_size()).convert_alpha()
        flicker_surf.fill((255, 0, 0, 0))  # Red tint with some transparency
        flickered_image = self.image.copy()
        flickered_image.blit(flicker_surf, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return flickered_image
    
    def create_kill_particle(self):
        x = random.randint(int(self.rect.left), int(self.rect.right))
        y = random.randint(int(self.rect.top), int(self.rect.bottom))
        random_sound = random.randint(0,9)
        self.scene.app.audio.play_sfx(f'exp_{random_sound}')
        self.scene.create_flash((x, y), (245,85,93))
    
    def take_damage(self):
        for bullet in self.scene.player_bullets:
            if self.rect.colliderect(bullet.rect) and bullet.rect.top > self.rect.centery:
                bullet.kill()
                self.health -= 1
                self.scene.app.audio.play_sfx('enemy_hit')
                self.scene.create_flash(bullet.rect.center, (255,235,87))
                if self.health <= 0:
                    self.active = False
                    self.dead = True

    def update(self, dt):
        if not self.dead:
            self.move(dt)
            self.take_damage()
            self.animation_timer.update(dt)
            self.bullet_timer.update(dt)
        else:
            self.image = self.flicker_image()
            self.kill_particle_timer.update(dt)
            self.death_duration -= dt
            if self.death_duration <= 0:
                self.scene.transition.duration = 3.0
                self.scene.completed_area(self.scene.data['Score'])
                self.kill()