import pygame, random
from base_scene import BaseScene
from timers import Timer
from entities.base_entity import MenuParticle
from settings import ACTIONS, SAVE_DATA, TILESIZE, WIDTH, HEIGHT, HI_SCORE, DEFAULT_VOLUME, VOLUME

class CompletedScene(BaseScene):
    def __init__(self, app, score):
        super().__init__(app)

        VOLUME = DEFAULT_VOLUME
        self.score = score
        self.app.audio.play_music('victory_music')
        self.duration = 5.0
        self.show_prompt = False
        self.prompt_flash_timer = Timer(0.5, self.alternate_prompt)
        self.create_particles(count=100)

    def create_particles(self, count):
        for _ in range(count):
            particle = MenuParticle(scene=self,
                    groups=[self.update_group, self.draw_group],
                    pos=(random.random() * WIDTH, random.random() * HEIGHT),
                    alignment='center',
                    image=pygame.Surface((2,2)).convert_alpha(),
                    speed=random.randint(20, 40))

            random_colour = random.choice([(196,36,48),(12,2,147)])
            particle.image.fill(random_colour)

    def alternate_prompt(self):
        self.show_prompt = not self.show_prompt
    
    def update(self, dt):
        self.update_group.update(dt)
        self.duration -= dt
        if self.duration <= 0:
            self.prompt_flash_timer.update(dt)

        self.transition.update(dt)
        
        if ACTIONS['pressed']['pause'] and self.duration <= 0:
            from title_scene import TitleScene
            self.transition.on_complete = lambda: self.push(TitleScene(self.app))
    
    def draw(self, screen):
        #screen.fill((146, 161, 185))
        screen.fill(((211,252,126)))
        self.draw_group.draw(screen)
        self.app.draw_text(self.app.big_font, 'Congratulations!', (WIDTH // 2, TILESIZE * 2), alignment='midtop', colour=(0, 0, 0))
        self.app.draw_text(self.app.small_font, f'Your Score: {self.score}', (WIDTH // 2, TILESIZE * 4), alignment='midtop', colour=(0, 0, 0))
        self.app.draw_text(self.app.small_font, f'Hi Score: {HI_SCORE["Hi Score"]}', (WIDTH // 2, TILESIZE * 5), alignment='midtop', colour=(0, 0, 0))
        if self.show_prompt: 
            self.app.draw_text(self.app.small_font, 'Press Start', (WIDTH // 2, TILESIZE * 6.5), alignment='midtop', colour=(255, 0, 64))
        self.transition.draw(screen)
