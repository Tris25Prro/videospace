import pygame
import random
import time
import sqlite3

# ==============================
# CONFIG
# ==============================

WIDTH, HEIGHT = 900, 600
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SPACE ARCADE PRO")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 28)
font_big = pygame.font.SysFont("Arial", 50)

# ==============================
# BASE DE DATOS
# ==============================

conn = sqlite3.connect("scores.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS scores(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
score INTEGER
)
""")

conn.commit()

def save_score(name, score):
    cursor.execute("INSERT INTO scores(name,score) VALUES (?,?)", (name, score))
    conn.commit()

def get_scores():
    cursor.execute("SELECT name,score FROM scores ORDER BY score DESC LIMIT 5")
    return cursor.fetchall()

# ==============================
# CLASES
# ==============================

class Player:
    def __init__(self):
        self.rect = pygame.Rect(400, 500, 40, 40)
        self.speed = 6

    def move(self, dx, dy):
        self.rect.x += dx * self.speed
        self.rect.y += dy * self.speed
        self.rect.x = max(0, min(WIDTH-40, self.rect.x))
        self.rect.y = max(0, min(HEIGHT-40, self.rect.y))

    def draw(self):
        pygame.draw.rect(screen, (0,255,0), self.rect)


class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 5, 10)
        self.speed = -10

    def update(self):
        self.rect.y += self.speed

    def draw(self):
        pygame.draw.rect(screen, (255,255,0), self.rect)


class Meteor:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(0,850), random.randint(-200,-50), 40, 40)
        self.speed = random.randint(2,5)

    def update(self):
        self.rect.y += self.speed
        if self.rect.y > HEIGHT:
            self.rect.y = random.randint(-200,-50)
            self.rect.x = random.randint(0,850)

    def draw(self):
        pygame.draw.rect(screen, (255,0,0), self.rect)


class EnemyAI:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(0,800), random.randint(0,200), 40, 40)
        self.speed = 2

    def update(self, player):
        if self.rect.x < player.rect.x:
            self.rect.x += self.speed
        else:
            self.rect.x -= self.speed

        if self.rect.y < player.rect.y:
            self.rect.y += self.speed
        else:
            self.rect.y -= self.speed

    def draw(self):
        pygame.draw.rect(screen, (0,150,255), self.rect)


class Boss:
    def __init__(self):
        self.rect = pygame.Rect(350, 100, 120, 80)
        self.health = 20
        self.speed = 2
        self.active = False

    def update(self, player):
        if self.rect.x < player.rect.x:
            self.rect.x += self.speed
        else:
            self.rect.x -= self.speed

    def draw(self):
        pygame.draw.rect(screen, (255,0,255), self.rect)


# ==============================
# RESET
# ==============================

def reset_game():
    global player, bullets, meteors, enemies_ai, boss
    global score, state, player_name, start_time
    global last_shot, fire_pressed

    player = Player()
    bullets = []
    meteors = [Meteor() for _ in range(6)]
    enemies_ai = [EnemyAI() for _ in range(2)]
    boss = Boss()

    score = 0
    state = "PLAY"
    player_name = ""
    start_time = time.time()

    last_shot = 0
    fire_pressed = False


# ==============================
# INICIAL
# ==============================

reset_game()

running = True

# ==============================
# LOOP
# ==============================

while running:

    clock.tick(FPS)
    screen.fill((10,10,20))

    dx = dy = 0

    # ---------------- EVENTOS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:
                reset_game()

            if state == "ENTER":

                if event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]

                elif len(player_name) < 3:
                    player_name += event.unicode.upper()

                if len(player_name) == 3:
                    save_score(player_name, score)
                    state = "SCORES"

    # ---------------- TECLADO
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT]: dx = -1
    if keys[pygame.K_RIGHT]: dx = 1
    if keys[pygame.K_UP]: dy = -1
    if keys[pygame.K_DOWN]: dy = 1

    # DISPARO CONTROLADO (sin doble)
    if keys[pygame.K_SPACE]:

        current_time = pygame.time.get_ticks()

        if not fire_pressed and current_time - last_shot > 250:
            bullets.append(Bullet(player.rect.centerx, player.rect.top))
            last_shot = current_time
            fire_pressed = True
    else:
        fire_pressed = False

    # ---------------- UPDATE
    if state == "PLAY":

        player.move(dx, dy)

        # METEOROS
        for m in meteors:
            m.update()
            if m.rect.colliderect(player.rect):
                state = "GAMEOVER"

        # ENEMIGOS IA
        for e in enemies_ai:
            e.update(player)
            if e.rect.colliderect(player.rect):
                state = "GAMEOVER"

        # BALAS
        for b in bullets:
            b.update()

            # meteoros
            for m in meteors:
                if b.rect.colliderect(m.rect):
                    score += 1
                    m.rect.y = -50
                    bullets.remove(b)
                    break

            # IA
            for e in enemies_ai:
                if b.rect.colliderect(e.rect):
                    score += 3
                    enemies_ai.remove(e)
                    bullets.remove(b)
                    enemies_ai.append(EnemyAI())
                    break

            # BOSS
            if boss.active and b.rect.colliderect(boss.rect):
                boss.health -= 1
                score += 5
                bullets.remove(b)

        bullets = [b for b in bullets if b.rect.y > 0]

        # ACTIVAR BOSS
        if time.time() - start_time > 60:
            boss.active = True

        if boss.active:
            boss.update(player)
            if boss.rect.colliderect(player.rect):
                state = "GAMEOVER"

            if boss.health <= 0:
                state = "ENTER"

    # ---------------- DIBUJO
    if state == "PLAY":

        player.draw()

        for m in meteors:
            m.draw()

        for e in enemies_ai:
            e.draw()

        if boss.active:
            boss.draw()

        for b in bullets:
            b.draw()

        score_text = font.render(f"SCORE: {score}", True, (255,255,255))
        screen.blit(score_text, (10,10))

    elif state == "GAMEOVER":

        txt = font_big.render("GAME OVER", True, (255,0,0))
        screen.blit(txt, (350,250))

    elif state == "ENTER":

        txt = font_big.render("YOU WIN!", True, (255,255,0))
        screen.blit(txt, (350,150))

        sc = font.render(f"SCORE: {score}", True, (255,255,255))
        screen.blit(sc, (380,220))

        name_txt = font.render("NAME (3): " + player_name, True, (255,255,255))
        screen.blit(name_txt, (350,300))

    elif state == "SCORES":

        txt = font_big.render("HIGH SCORES", True, (255,255,255))
        screen.blit(txt, (300,120))

        y = 200
        for n, s in get_scores():
            line = font.render(f"{n}  {s}", True, (255,255,255))
            screen.blit(line, (400, y))
            y += 40

    pygame.display.flip()

pygame.quit()