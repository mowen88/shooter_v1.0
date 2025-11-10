
import pygame, random
from settings import ACTIONS, FORMATIONS, BLOCKS, WIDTH, HEIGHT, TILESIZE, BOSS_MAP, ENEMY_MAP, ENEMY_POINTS, SAVE_DATA, HI_SCORE
from timers import Timer
from base_scene import BaseScene
from entities.base_entity import Block
from entities.player import Player
from entities.enemies import Enemy, SpecialEnemy, Boss
from particles import Particle, Star, FlashParticle

class GameScene(BaseScene):
    def __init__(self, app, area=SAVE_DATA['Area']):
        super().__init__(app)

        # game state variables
        self.gradient_bg = pygame.image.load(f'assets/media/gradient_bg.png').convert()
        self.gradient_bg = pygame.transform.scale(self.gradient_bg, (WIDTH, HEIGHT))
        self.app.audio.play_music('game_music')
        self.paused = False
        self.game_over = False
        self.area_complete = False
        self.difficulty_timers = {'Easy':10.0, 'Medium':2.0, 'Hard':1.0}
        self.difficulty = self.difficulty_timers[SAVE_DATA['Difficulty']]

        self.data = {'Area': area, 
                     'Level': SAVE_DATA['Level'],
                     'Health': SAVE_DATA['Health'],
                     'Score': SAVE_DATA['Score'],
                     'Hi Score': HI_SCORE['Hi Score']}

        self.area = area
        self.max_levels = len(FORMATIONS[self.area].keys())
        self.enemies = pygame.sprite.Group()
        self.blocks = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()

        self.special_enemy = None

        self.player = Player(scene=self,
                             groups=[self.update_group, self.draw_group],
                             pos=(WIDTH/2, HEIGHT-TILESIZE),
                             alignment='midbottom',
                             image=pygame.image.load('assets/player/0.png').convert_alpha(),
                             name='assets/player',
                             z=3)

        random_boss = random.randint(1, 3)
        self.boss = Boss(scene=self,
                        groups=[self.update_group, self.draw_group],
                        pos=(WIDTH // 2, - HEIGHT // 2),
                        alignment='center',
                        image=pygame.image.load(f'assets/bosses/{random_boss}/00.png').convert_alpha(),
                        name=f'assets/bosses/{random_boss}',
                        z=3,
                        score=1000)
        
        self.floor_height = HEIGHT - TILESIZE
        self.formation_height = TILESIZE * 2.5
        self.formation = FORMATIONS[self.area][self.data['Level']]
        self.formation_center = pygame.math.Vector2(WIDTH // 2, self.formation_height)

        self.create_blocks()
        self.create_smoke(count=280)
        self.create_stars(count=100)

        self.formation_speed = 4
        self.speed_increment_ratio = 1.1
        self.direction = random.choice([-1, 1])
        self.drop_amount = TILESIZE // 5

        self.enemy_shoot_timer = Timer(self.difficulty, self.enemy_shoot)
        self.special_timer = Timer(10.0, self.create_special)
        self.start_delay = Timer(2.0, self.spawn_level)
        self.game_over_timer = Timer(2.0, self.return_to_title)

        self.pending_enemies = []
        self.spawn_timer = None

    def create_flash(self, pos, colour=(255,255,255)):
        FlashParticle(scene=self,
                    groups=[self.update_group, self.draw_group],
                    pos=pos,
                    alignment='center',
                    image=pygame.Surface((0, 0)).convert_alpha(),
                    z=4,
                    colour=colour)

    def create_special(self):
        # Create a special enemy
        direction = random.choice([-1, 1])
        pos = (-TILESIZE, TILESIZE // 2) if direction > 0 else (WIDTH + TILESIZE, TILESIZE // 2)
        self.special_enemy = SpecialEnemy(scene=self,
                            groups=[self.update_group, self.draw_group],
                            pos=pos,
                            alignment='center',
                            image=pygame.image.load(f'assets/enemies/special/ship/0.png').convert_alpha(),
                            name='assets/enemies/special/ship',
                            z=3,
                            score=500,
                            speed=75*direction)

    def spawn_next_enemy(self):
        if self.pending_enemies:
            enemy_data = self.pending_enemies.pop(0)
            Enemy(scene=self, **enemy_data)
        
        if not self.pending_enemies:
            self.spawn_timer = None
    
    def create_formation(self):
        self.pending_enemies.clear()

        cols = max(len(row) for row in self.formation)
        rows = len(self.formation)

        grid_width = cols * TILESIZE
        grid_height = rows * TILESIZE

        origin_x = self.formation_center.x - grid_width // 2
        origin_y = self.formation_center.y - grid_height // 2

        for row_index, row in enumerate(range(rows)):
            # Calculate how many items are in this row
            row_count = len(self.formation[row])
            
            # Calculate the offset to center this row
            deficit = cols - row_count
            row_offset = (deficit * TILESIZE) // 2

            # Adjust start_x for this row
            start_x = origin_x + row_offset

            for col in range(row_count):  # Only iterate through actual items
                # Calculate center point of each tile
                center_x = start_x + col * TILESIZE + TILESIZE // 2
                center_y = origin_y + row * TILESIZE + TILESIZE // 2
                enemy_type = self.formation[row][col]
                if enemy_type > 0:
                    enemy_name = ENEMY_MAP[enemy_type]
                    enemy_data = {
                        'groups': [self.enemies, self.update_group, self.draw_group],
                        'pos': (center_x, center_y),
                        'alignment': 'center',
                        'image': pygame.image.load(f'assets/enemies/{enemy_name}/0.png').convert_alpha(),
                        'name': f'assets/enemies/{enemy_name}',
                        'z': 2,
                        'score': ENEMY_POINTS[enemy_name]
                    }
                    self.pending_enemies.append(enemy_data)
        
        # Start the timer to spawn enemies one by one
        if self.pending_enemies:
            self.spawn_timer = Timer(0.025, self.spawn_next_enemy)

    def create_stars(self, count):
        for i in range(count):
            Star(scene=self,
                    groups=[self.particles, self.update_group, self.draw_group],
                    pos=(random.randint(0, WIDTH), random.randint(0, HEIGHT)),
                    alignment='center',
                    image=pygame.Surface((1, 1)).convert_alpha(),
                    speed=random.uniform(10.0, 30.0),
                    z=0)

    def create_smoke(self, count):
        image = random.choice([0,1,2,3])
        for i in range(count):
            Particle(scene=self,
                    groups=[self.particles, self.update_group, self.draw_group],
                    pos=(random.randint(-TILESIZE, WIDTH), random.randint(HEIGHT-TILESIZE * 2, HEIGHT)),
                    alignment='center',
                    image=pygame.image.load(f'assets/particles/smoke/{image}.png').convert_alpha(),
                    speed=random.uniform(3.0, 6.0),
                    z=2)
    
    def create_blocks(self):

        width = 1
        height = 4

        count = BLOCKS[self.area][self.data['Level']]['count']
        shape = BLOCKS[self.area][self.data['Level']]['sprites']

        for block in range(count):
            # num of columns in the block shape
            cols = max(len(row) for row in shape)

            block_width = cols * width
            spacing = WIDTH // count

            origin_x = (spacing // 2 - block_width // 2)
            start_x = origin_x + spacing * block
            start_y = self.floor_height - TILESIZE * 2

            for row_index, row in enumerate(shape):
                for col_index, col in enumerate(row):
                    x = start_x + col_index * width
                    y = start_y + row_index * height
                    if col != ' ':
                        Block(scene=self, 
                            groups=[self.blocks, self.draw_group],
                            pos=(x,y), 
                            alignment='center', 
                            image=pygame.image.load(f'assets/blocks/{self.area}/{col}.png').convert_alpha(),
                            z=3)

    def move_formation(self, dt):
        if not self.enemies:
            return
        
        # First, move all sprites in the current direction
        for sprite in self.enemies:
            sprite.rect.x += self.direction * self.formation_speed * dt
        
        # Then check if any sprite has hit the boundary and calculate correction needed
        hit_boundary = False
        correction_x = 0
        
        # Check boundaries and calculate correction in one pass
        left_boundary = min(sprite.rect.left for sprite in self.enemies)
        right_boundary = max(sprite.rect.right for sprite in self.enemies)

        hit_boundary = left_boundary < 0 or right_boundary > WIDTH
        correction_x = 0
        
        if left_boundary < 0:
            correction_x = -left_boundary
        elif right_boundary > WIDTH:
            correction_x = WIDTH - right_boundary
        
        # If boundary hit, reverse direction, move down, and apply correction to ALL sprites
        if hit_boundary:
            self.direction *= -1
            for sprite in self.enemies:
                sprite.rect.y += self.drop_amount
                sprite.rect.x += correction_x  # Apply same correction to all sprites
    
    def get_frontline_enemies(self):
        frontline = []
        for enemy in self.enemies:
            # get the enemy's raycast box
            check_rect = enemy.raycast_box
            
            # Check if any other enemy overlaps with this rectangle
            has_enemy_below = False
            for other_enemy in self.enemies:
                if other_enemy != enemy and check_rect.colliderect(other_enemy.rect):
                    has_enemy_below = True
                    break
            
            # If no enemy below, this enemy can shoot
            if not has_enemy_below:
                frontline.append(enemy)

        return frontline

    def enemy_shoot(self):
        elegible_enemies = self.get_frontline_enemies()
        if elegible_enemies:
            random_enemy = random.choice(elegible_enemies)
            random_enemy.fire_bullet()
            self.enemy_shoot_timer.duration = self.difficulty

    def spawn_special_ship(self):
        if self.special_timer.counter <= 0:
            self.create_special()
            self.special_timer.duration = 5.0

    def next_level(self):
        # Don't progress to next level if boss is currently active
        if self.boss.active:
            return
            
        if len(self.enemies) == 0:

            self.data['Level'] += 1
            self.formation_speed = 4
            SAVE_DATA['Level'] = self.data['Level']

            if self.data['Level'] > len(FORMATIONS[self.area].keys()):
                self.data['Level'] = len(FORMATIONS[self.area].keys())
                self.boss.active = True
                self.app.audio.toggle_music()
                self.app.audio.play_music('boss_music')
                HI_SCORE['Hi Score'] = self.data['Hi Score']
                
            else:
                
                SAVE_DATA['Score'] = self.data['Score']
                SAVE_DATA['Health'] = self.data['Health']
            
            self.start_delay = Timer(2.0, lambda: self.spawn_level(self.boss.active))
        
    def collisions(self):             
        enemy_hit = pygame.sprite.groupcollide(self.enemies, self.player_bullets, True, True)
        if enemy_hit:
            self.formation_speed *= self.speed_increment_ratio
            for enemy in enemy_hit.keys():
                self.create_flash(enemy.rect.center)
                self.update_score(enemy.score)
            self.next_level()

        player_hit_by_bullet_enemy =  pygame.sprite.spritecollide(self.player, self.enemy_bullets, True)\
        or pygame.sprite.spritecollide(self.player, self.enemies, True)
        if player_hit_by_bullet_enemy:
            for enemies in player_hit_by_bullet_enemy:
                self.app.audio.play_sfx('damaged')
                self.create_flash(enemies.rect.center, (245,85,93))
            self.data['Health'] -= 1
            if self.data['Health'] < 0:
                self.data['Health'] = 0
                self.game_over = True
                # stop ship sfx
                self.app.audio.stop_sfx('special_hum')
            self.next_level()
                
        if self.special_enemy:
            hit_special = pygame.sprite.spritecollide(self.special_enemy, self.player_bullets, True)
            if hit_special:
                self.create_flash(self.special_enemy.rect.center, (211,252,126))
                self.update_score(self.special_enemy.score)
                self.special_enemy.kill()
                self.special_enemy = None
                self.app.audio.stop_sfx('special_hum')
                self.app.audio.play_sfx('special_hit')

        if pygame.sprite.groupcollide(self.player_bullets, self.enemy_bullets, True, True):
            self.update_score(self.player.bullet_collision_bonus)

        pygame.sprite.groupcollide(self.enemies, self.blocks, False, True)

        pygame.sprite.groupcollide(self.player_bullets, self.blocks, True, True)
        pygame.sprite.groupcollide(self.enemy_bullets, self.blocks, True, True)

    def spawn_level(self, boss_active=False):
        for block in self.blocks:
            block.kill()
        
        self.create_blocks()
        self.start_delay = None
        if not boss_active:
            self.formation = FORMATIONS[self.area][self.data['Level']]
            self.create_formation()

    
    def update_score(self, points):
        self.data['Score'] += points
        if self.data['Score'] >= self.data['Hi Score']:
            self.data['Hi Score'] = self.data['Score']

    def pause(self):
        if self.transition.counter != 0:
            return
        
        if ACTIONS['pressed']['pause']:
            self.paused = not self.paused

    def return_to_title(self):
        from title_scene import TitleScene
        self.transition.on_complete = lambda: self.push(TitleScene(self.app))

    def completed_area(self, score):
        self.area_complete = True
        HI_SCORE['Hi Score'] = self.data['Hi Score']
        # stop all sfx
        for sound in self.app.audio.sfx:
            self.app.audio.sfx[sound].stop()
        from completed_scene import CompletedScene
        self.transition.on_complete = lambda: self.push(CompletedScene(self.app, score))
            
    def update(self, dt):
        self.transition.update(dt)
        self.pause()
        if self.paused:
            return

        self.collisions()
        self.move_formation(dt)
        self.spawn_special_ship()
        self.update_group.update(dt)
        self.enemy_shoot_timer.update(dt)
        self.special_timer.update(dt)
        if self.start_delay:
            self.start_delay.update(dt)
        if self.spawn_timer:
            self.spawn_timer.update(dt)
        if self.game_over:
            self.game_over_timer.update(dt)
            if self.game_over_timer.counter == 0:
                self.return_to_title()

    def draw(self, screen):
        screen.fill((59, 20, 67))
        screen.blit(self.gradient_bg, (0,0))
        sorted_sprites = sorted(self.draw_group, key=lambda sprite: sprite.z)
        for sprite in sorted_sprites:
            screen.blit(sprite.image, sprite.rect)

        # draw gui
        pygame.draw.rect(screen, (0,0,0), (0, self.floor_height, WIDTH, HEIGHT - self.floor_height))
        self.app.draw_text(self.app.small_font,f'Score: {self.data['Score']}', (WIDTH // 2, HEIGHT - TILESIZE // 2), 'center')
        self.app.draw_text(self.app.small_font,f'Hi Score: {self.data['Hi Score']}', (TILESIZE // 2, HEIGHT - TILESIZE // 2), 'midleft')
        colour = (255, 0, 64) if self.data['Health'] == 0 else (255, 255, 255)
        self.app.draw_text(self.app.small_font,f'Ships: {self.data['Health']}', (WIDTH - TILESIZE // 2, HEIGHT - TILESIZE // 2), 'midright', colour=colour)

        if self.start_delay and not self.paused and not self.game_over:
            # only show level if there are more levels to play
            if not self.area_complete:
                if self.boss.active:
                    self.app.draw_text(self.app.big_font, 'Boss Queen', (WIDTH // 2, HEIGHT // 2 - TILESIZE))
                else:
                    self.app.draw_text(self.app.big_font, f'Level {self.data['Level']}', (WIDTH // 2, HEIGHT // 2 - TILESIZE))

        self.transition.draw(screen)

        # draw pause text
        if self.paused:
            self.app.draw_text(self.app.big_font, 'Paused', (WIDTH // 2, HEIGHT // 2 - TILESIZE))
        
        if self.game_over:
            self.app.draw_text(self.app.big_font, 'Game Over', (WIDTH // 2, HEIGHT // 2 - TILESIZE))
        
        self.app.draw_text(self.app.small_font, 'FPS: {:.2f}'.format(self.app.clock.get_fps()), (2, 1), 'topleft')