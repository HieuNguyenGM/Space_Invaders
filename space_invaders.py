import pygame
from pygame import mixer
from pygame.locals import *
import random


pygame.mixer.pre_init(44100, -16, 2, 512)
mixer.init()
pygame.init()


# define fps
clock = pygame.time.Clock()
fps = 60


screen_width = 600
screen_height = 800

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Space Invanders")


# define fonts
font25 = pygame.font.SysFont("Constantia", 25)
font30 = pygame.font.SysFont("Constantia", 30)
font40 = pygame.font.SysFont("Constantia", 40)


# load sounds
explosion_fx = pygame.mixer.Sound("img/explosion.wav")
explosion_fx.set_volume(0.5)

explosion2_fx = pygame.mixer.Sound("img/explosion2.wav")
explosion2_fx.set_volume(0.5)

laser_fx = pygame.mixer.Sound("img/laser.wav")
laser_fx.set_volume(0.5)


# define game variables
rows = 5
cols = 5
alien_cooldown = 1000  # bullet cooldown in milliseconds
last_alien_shot = pygame.time.get_ticks()
countdown = 3
last_count = pygame.time.get_ticks()
game_over = 0  # 0 is no game over, 1 means player has won, -1 means player has lost
game_state = "start_screen"
difficulty = "easy"
spaceship_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
alien_group = pygame.sprite.Group()
alien_bullet_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()


# define colours
red = (255, 0, 0)
green = (0, 255, 0)
white = (255, 255, 255)


# load image
bg = pygame.image.load("img/bg.png")


def draw_bg():
    screen.blit(bg, (0, 0))


def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


def set_difficulty(level):
    global rows, cols, alien_cooldown, difficulty
    difficulty = level
    if level == "easy":
        rows, cols, alien_cooldown = 5, 5, 1000
    elif level == "medium":
        rows, cols, alien_cooldown = 6, 6, 750
    elif level == "hard":
        rows, cols, alien_cooldown = 7, 7, 500


# create button class
class Button:
    def __init__(self, x, y, image, scale):
        width = image.get_width()
        height = image.get_height()
        self.image = pygame.transform.scale(
            image, (int(width * scale), int(height * scale))
        )
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.clicked = False

    def draw(self):
        action = False
        pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                self.clicked = True
                action = True
        if pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False
        screen.blit(self.image, (self.rect.x, self.rect.y))
        return action


# create spaceship class
class Spaceship(pygame.sprite.Sprite):
    def __init__(self, x, y, health):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/spaceship.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.health_start = health
        self.health_remaining = health
        self.last_shot = pygame.time.get_ticks()

    def update(self):
        global game_over
        speed = 8
        cooldown = 500
        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= speed
        if key[pygame.K_RIGHT] and self.rect.right < screen_width:
            self.rect.x += speed

        time_now = pygame.time.get_ticks()
        if key[pygame.K_SPACE] and time_now - self.last_shot > cooldown:
            laser_fx.play()
            bullet = Bullets(self.rect.centerx, self.rect.top)
            bullet_group.add(bullet)
            self.last_shot = time_now

        self.mask = pygame.mask.from_surface(self.image)
        pygame.draw.rect(
            screen, red, (self.rect.x, self.rect.bottom + 10, self.rect.width, 15)
        )
        if self.health_remaining > 0:
            pygame.draw.rect(
                screen,
                green,
                (
                    self.rect.x,
                    self.rect.bottom + 10,
                    int(self.rect.width * (self.health_remaining / self.health_start)),
                    15,
                ),
            )
        elif self.health_remaining <= 0:
            explosion = Explosion(self.rect.centerx, self.rect.centery, 3)
            explosion_group.add(explosion)
            self.kill()
            game_over = -1


class Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/bullet.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

    def update(self):
        self.rect.y -= 5
        if self.rect.bottom < 0:
            self.kill()
        if pygame.sprite.spritecollide(self, alien_group, True):
            self.kill()
            explosion_fx.play()
            explosion = Explosion(self.rect.centerx, self.rect.centery, 2)
            explosion_group.add(explosion)


class Aliens(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/alien" + str(random.randint(1, 5)) + ".png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.move_counter = 0
        self.move_direction = 1

    def update(self):
        self.rect.x += self.move_direction
        self.move_counter += 1
        if abs(self.move_counter) > 75:
            self.move_direction *= -1
            self.move_counter *= self.move_direction


class Alien_Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/alien_bullet.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

    def update(self):
        self.rect.y += 2
        if self.rect.top > screen_height:
            self.kill()
        if pygame.sprite.spritecollide(
            self, spaceship_group, False, pygame.sprite.collide_mask
        ):
            self.kill()
            explosion2_fx.play()
            # reduce spaceship health
            global spaceship
            spaceship.health_remaining -= 1
            explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
            explosion_group.add(explosion)


class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, size):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        for num in range(1, 6):
            img = pygame.image.load(f"img/exp{num}.png")
            if size == 1:
                img = pygame.transform.scale(img, (20, 20))
            if size == 2:
                img = pygame.transform.scale(img, (40, 40))
            if size == 3:
                img = pygame.transform.scale(img, (160, 160))
            self.images.append(img)
        self.index = 0
        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]
        self.counter = 0

    def update(self):
        explosion_speed = 3
        self.counter += 1
        if self.counter >= explosion_speed and self.index < len(self.images) - 1:
            self.counter = 0
            self.index += 1
            self.image = self.images[self.index]
        if self.index >= len(self.images) - 1 and self.counter >= explosion_speed:
            self.kill()


def create_aliens():
    for row in range(rows):
        for item in range(cols):
            alien = Aliens(100 + item * 100, 100 + row * 70)
            alien_group.add(alien)


def reset_game():
    global game_over, countdown, last_count, last_alien_shot
    spaceship_group.empty()
    bullet_group.empty()
    alien_group.empty()
    alien_bullet_group.empty()
    explosion_group.empty()
    game_over = 0
    countdown = 3
    last_count = pygame.time.get_ticks()
    last_alien_shot = pygame.time.get_ticks()


# create buttons
start_button_img = font40.render("START", True, white)
how_to_play_button_img = font30.render("HOW TO PLAY", True, white)
easy_button_img = font30.render("EASY", True, white)
medium_button_img = font30.render("MEDIUM", True, white)
hard_button_img = font30.render("HARD", True, white)
back_button_img = font30.render("BACK", True, white)
back_to_menu_button_img = font30.render("BACK", True, white)
main_menu_button_img = font30.render("MAIN MENU", True, white)


start_button = Button(
    int(screen_width / 2 - start_button_img.get_width() / 2),
    int(screen_height / 2 - 50),
    start_button_img,
    1,
)

how_to_play_button = Button(
    int(screen_width / 2 - how_to_play_button_img.get_width() / 2),
    int(screen_height / 2 + 50),
    how_to_play_button_img,
    1,
)

easy_button = Button(
    int(screen_width / 2 - easy_button_img.get_width() / 2),
    int(screen_height / 2 - 50),
    easy_button_img,
    1,
)

medium_button = Button(
    int(screen_width / 2 - medium_button_img.get_width() / 2),
    int(screen_height / 2),
    medium_button_img,
    1,
)
hard_button = Button(
    int(screen_width / 2 - hard_button_img.get_width() / 2),
    int(screen_height / 2 + 50),
    hard_button_img,
    1,
)
back_to_menu_button = Button(
    int(screen_width / 2 - back_to_menu_button_img.get_width() / 2),
    int(screen_height / 2 + 150),
    back_to_menu_button_img,
    1,
)

how_to_play_back_button = Button(
    int(screen_width / 2 - back_button_img.get_width() / 2),
    int(screen_height / 2 + 200),
    back_button_img,
    1,
)


main_menu_button = Button(
    int(screen_width / 2 - main_menu_button_img.get_width() / 2),
    int(screen_height / 2 + 100),
    main_menu_button_img,
    1,
)


def draw_start_screen():
    global game_state
    draw_text(
        "SPACE INVADERS",
        font40,
        white,
        int(screen_width / 2 - 150),
        int(screen_height / 2 - 150),
    )
    if start_button.draw():
        game_state = "difficulty_selection"
    if how_to_play_button.draw():
        game_state = "how_to_play_screen"


def draw_how_to_play_screen():
    global game_state
    draw_text(
        "HOW TO PLAY",
        font40,
        white,
        int(screen_width / 2 - 120),
        int(screen_height / 2 - 250),
    )
    draw_text(
        "Objective: Shoot down all the alien monsters.",
        font25,
        white,
        50,
        int(screen_height / 2 - 150),
    )
    draw_text(
        "Controls:",
        font30,
        white,
        50,
        int(screen_height / 2 - 50),
    )
    draw_text(
        "<-: Move left",
        font25,
        white,
        50,
        int(screen_height / 2),
    )
    draw_text(
        "->: Move right",
        font25,
        white,
        50,
        int(screen_height / 2 + 30),
    )
    draw_text(
        "Space: Shoot",
        font25,
        white,
        50,
        int(screen_height / 2 + 60),
    )
    draw_text(
        "Lose when health runs out!",
        font30,
        white,
        int(screen_width / 2 - 150),
        int(screen_height / 2 + 120),
    )
    if how_to_play_back_button.draw():
        game_state = "start_screen"


def draw_difficulty_selection():
    global game_state
    draw_text(
        "CHOOSE DIFFICULTY",
        font40,
        white,
        int(
            screen_width / 2
            - font40.render("CHOOSE DIFFICULTY", True, white).get_width() / 2
        ),
        int(screen_height / 2 - 150),
    )
    if easy_button.draw():
        set_difficulty("easy")
        reset_game()
        game_state = "countdown"
    if medium_button.draw():
        set_difficulty("medium")
        reset_game()
        game_state = "countdown"
    if hard_button.draw():
        set_difficulty("hard")
        reset_game()
        game_state = "countdown"
    if back_to_menu_button.draw():
        game_state = "start_screen"


def draw_playing_game():
    global game_over, countdown, last_count, last_alien_shot, game_state, spaceship
    if countdown > 0:
        draw_text(
            "GET READY!",
            font40,
            white,
            int(screen_width / 2 - 110),
            int(screen_height / 2 + 50),
        )
        draw_text(
            str(countdown),
            font40,
            white,
            int(screen_width / 2 - 10),
            int(screen_height / 2 + 100),
        )
        count_timer = pygame.time.get_ticks()
        if count_timer - last_count > 1000:
            countdown -= 1
            last_count = count_timer
    else:
        time_now = pygame.time.get_ticks()
        if (
            time_now - last_alien_shot > alien_cooldown
            and len(alien_bullet_group) < 5
            and len(alien_group) > 0
        ):
            attacking_alien = random.choice(alien_group.sprites())
            alien_bullet = Alien_Bullets(
                attacking_alien.rect.centerx, attacking_alien.rect.bottom
            )
            alien_bullet_group.add(alien_bullet)
            last_alien_shot = time_now

        if game_over == 0:
            spaceship.update()
            if len(alien_group) == 0:
                game_over = 1
            bullet_group.update()
            alien_group.update()
            alien_bullet_group.update()
            explosion_group.update()
            spaceship_group.draw(screen)
            bullet_group.draw(screen)
            alien_group.draw(screen)
            alien_bullet_group.draw(screen)
            explosion_group.draw(screen)
        else:
            alien_group.empty()
            alien_bullet_group.empty()
            explosion_group.empty()
            if game_over == -1:
                draw_text(
                    "GAME OVER!",
                    font40,
                    white,
                    int(screen_width / 2 - 100),
                    int(screen_height / 2 - 50),
                )
            if game_over == 1:
                draw_text(
                    "YOU WIN!",
                    font40,
                    white,
                    int(screen_width / 2 - 100),
                    int(screen_height / 2 - 50),
                )
            if main_menu_button.draw():
                game_state = "start_screen"


def game_loop():
    global game_state, spaceship
    while True:
        clock.tick(fps)
        draw_bg()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        if game_state == "start_screen":
            draw_start_screen()
        elif game_state == "how_to_play_screen":
            draw_how_to_play_screen()
        elif game_state == "difficulty_selection":
            draw_difficulty_selection()
        elif game_state == "countdown":
            create_aliens()
            spaceship = Spaceship(int(screen_width / 2), screen_height - 100, 3)
            spaceship_group.add(spaceship)
            game_state = "playing"
        elif game_state == "playing":
            draw_playing_game()

        pygame.display.update()


if __name__ == "__main__":
    game_loop()
