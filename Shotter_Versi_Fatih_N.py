from pygame import *
import random

# inisialisasi
mixer.init()
try:
    mixer.music.load('fire.ogg')
    mixer.music.play(-1)
except:
    pass

try:
    fire_sound = mixer.Sound('fire.ogg')
except:
    fire_sound = None

# variabel game
win_width = 700
win_height = 500
img_back = "galaxy.jpg"
img_hero = "rocket.png"
img_enemy = "ufo.png"
img_bullet = "bullet.png"
img_asteroid = "asteroid.png"

# window
display.set_caption("Shooter")
window = display.set_mode((win_width, win_height))

# font
font.init()
score_font = font.Font(None, 36)
lose_font = font.Font(None, 70)
win_font = font.Font(None, 70)
win_score = 30

# parent class for other sprites
class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        sprite.Sprite.__init__(self)

        try:
            self.image = transform.scale(image.load(player_image), (size_x, size_y))
        except:
            self.image = Surface((size_x, size_y))
            if player_image == img_hero:
                self.image.fill((0, 180, 255))
            elif player_image == img_enemy:
                self.image.fill((255, 80, 80))
            else:
                self.image.fill((255, 255, 0))

        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 80:
            self.rect.x += self.speed

    def fire(self):
        bullet = Bullet(img_bullet, self.rect.centerx - 7, self.rect.y, 14, 20, 15)
        bullets.add(bullet)
        if fire_sound:
            fire_sound.play()


class Enemy(GameSprite):
    def update(self):
        self.rect.y += self.speed


class Bullet(GameSprite):
    def update(self):
        self.rect.y -= self.speed
        if self.rect.y < 0:
            self.kill()


class Asteroid(GameSprite):
    def update(self):
        self.rect.y += self.speed


# background
try:
    background = transform.scale(image.load(img_back), (win_width, win_height))
except:
    background = Surface((win_width, win_height))
    background.fill((20, 20, 40))

# create sprites
ship = Player(img_hero, 5, win_height - 100, 80, 100, 10)

monsters = sprite.Group()
for i in range(6):
    monster = Enemy(img_enemy, random.randint(80, win_width - 80), -40, 50, 50, random.randint(1, 5))
    monsters.add(monster)

bullets = sprite.Group()

asteroids = sprite.Group()
for i in range(2):
    asteroid = Asteroid(img_asteroid, random.randint(80, win_width - 80), random.randint(-250, -50), 45, 45, random.randint(2, 5))
    asteroids.add(asteroid)

score = 0
lost = 0
finish = False
run = True
game_won = False

while run:
    for e in event.get():
        if e.type == QUIT:
            run = False
        elif e.type == KEYDOWN:
            if e.key == K_SPACE:
                ship.fire()

    if not finish:
        window.blit(background, (0, 0))

        ship.update()
        monsters.update()
        bullets.update()
        asteroids.update()

        collided = sprite.groupcollide(monsters, bullets, True, True)
        score += len(collided)

        for _ in range(len(collided)):
            monster = Enemy(img_enemy, random.randint(80, win_width - 80), -40, 50, 50, random.randint(1, 5))
            monsters.add(monster)

        for monster in monsters:
            if sprite.collide_rect(ship, monster):
                finish = True
                break

        for asteroid in asteroids:
            if sprite.collide_rect(ship, asteroid):
                finish = True
                game_won = False
                break

        for asteroid in asteroids:
            if asteroid.rect.y >= win_height:
                asteroid.rect.y = random.randint(-250, -50)
                asteroid.rect.x = random.randint(80, win_width - 80)

        for monster in monsters.copy():
            if monster.rect.y >= win_height:
                monster.kill()
                lost += 1
                new_monster = Enemy(img_enemy, random.randint(80, win_width - 80), -40, 50, 50, random.randint(1, 5))
                monsters.add(new_monster)

        for asteroid in asteroids.copy():
            if asteroid.rect.y >= win_height:
                asteroid.kill()
                new_asteroid = Enemy(img_asteroid, random.randint(80, win_width - 80), -40, 50, 50, random.randint(1, 5))
                asteroids.add(new_asteroid)

        if lost >= 3:
            finish = True

        if not finish and score >= win_score:
            finish = True
            game_won = True

        ship.reset()
        monsters.draw(window)
        asteroids.draw(window)
        bullets.draw(window)

        score_text = score_font.render(f"Score: {score}", True, (255, 255, 255))
        lost_text = score_font.render(f"Missed: {lost}", True, (255, 255, 255))
        window.blit(score_text, (10, 10))
        window.blit(lost_text, (10, 40))

        if finish:
            if game_won:
                window.blit(win_font.render("YOU WIN", True, (0, 255, 0)), (200, 200))
            else:
                window.blit(lose_font.render("YOU LOSE", True, (255, 0, 0)), (180, 200))

        display.update()

    time.delay(50)

