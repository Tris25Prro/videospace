import pygame
import serial
import random
import time
import sqlite3

# ----------------------------
# CONEXION ARDUINO
# ----------------------------

try:
    arduino = serial.Serial('COM5',9600,timeout=1)
    time.sleep(2)
except:
    arduino = None
    print("Arduino no conectado")

# ----------------------------
# BASE DE DATOS
# ----------------------------

conn = sqlite3.connect("scores.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS highscores(
id INTEGER PRIMARY KEY AUTOINCREMENT,
nombre TEXT,
score INTEGER
)
""")

conn.commit()

def guardar_score(nombre,score):

    cursor.execute(
    "INSERT INTO highscores(nombre,score) VALUES (?,?)",
    (nombre,score)
    )

    conn.commit()

def obtener_scores():

    cursor.execute(
    "SELECT nombre,score FROM highscores ORDER BY score DESC LIMIT 10"
    )

    return cursor.fetchall()


# ----------------------------
# INICIAR PYGAME
# ----------------------------

pygame.init()

width = 800
height = 600

screen = pygame.display.set_mode((width,height))

pygame.display.set_caption("Arduino Space Shooter")

font = pygame.font.SysFont("Arial",30)

clock = pygame.time.Clock()

# ----------------------------
# JUGADOR
# ----------------------------

player_x = 400
player_y = 500
player_speed = 8

# ----------------------------
# BALAS
# ----------------------------

bullets = []

# ----------------------------
# ENEMIGO
# ----------------------------

enemy_x = random.randint(0,750)
enemy_y = 50
enemy_speed = 3

# ----------------------------
# JEFE
# ----------------------------

boss_x = 350
boss_y = 100
boss_speed = 2
boss_health = 20
boss_active = False

start_time = time.time()

# ----------------------------
# PUNTOS
# ----------------------------

score = 0

# ----------------------------
# ESTADOS DEL JUEGO
# ----------------------------

running = True
game_over = False
game_won = False

entering_name = False
player_name = ""

# ----------------------------
# LOOP PRINCIPAL
# ----------------------------

while running:

    screen.fill((0,0,0))

    # ------------------------
    # EVENTOS
    # ------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # escribir nombre
        if entering_name:

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_BACKSPACE:
                    player_name = player_name[:-1]

                elif len(player_name) < 3:
                    player_name += event.unicode.upper()

                if len(player_name) == 3:

                    guardar_score(player_name,score)
                    entering_name = False

    # ------------------------
    # CONTROL ARDUINO
    # ------------------------

    if arduino and arduino.in_waiting and not game_over and not game_won:

        data = arduino.readline().decode().strip()

        if data == "LEFT":
            player_x -= player_speed

        elif data == "RIGHT":
            player_x += player_speed

        elif data == "UP":
            player_y -= player_speed

        elif data == "DOWN":
            player_y += player_speed

        elif data == "FIRE":

            bullets.append([player_x+20,player_y])

    # ------------------------
    # LIMITES PANTALLA
    # ------------------------

    player_x = max(0,min(player_x,width-40))
    player_y = max(0,min(player_y,height-40))

    # ------------------------
    # BALAS
    # ------------------------

    for bullet in bullets:

        bullet[1] -= 10

        pygame.draw.rect(screen,(255,255,0),(bullet[0],bullet[1],5,12))

    bullets = [b for b in bullets if b[1] > 0]

    # ------------------------
    # ACTIVAR JEFE
    # ------------------------

    if time.time() - start_time > 60:
        boss_active = True

    # ------------------------
    # ENEMIGO NORMAL
    # ------------------------

    if not boss_active and not game_over:

        enemy_y += enemy_speed

        if enemy_y > height:
            enemy_x = random.randint(0,750)
            enemy_y = 50

        enemy_rect = pygame.Rect(enemy_x,enemy_y,50,50)

        pygame.draw.rect(screen,(255,0,0),(enemy_x,enemy_y,50,50))

    # ------------------------
    # JEFE
    # ------------------------

    if boss_active and not game_over:

        if boss_x < player_x:
            boss_x += boss_speed
        elif boss_x > player_x:
            boss_x -= boss_speed

        boss_rect = pygame.Rect(boss_x,boss_y,120,80)

        pygame.draw.rect(screen,(255,0,255),(boss_x,boss_y,120,80))

    # ------------------------
    # COLISION BALAS
    # ------------------------

    for bullet in bullets:

        bullet_rect = pygame.Rect(bullet[0],bullet[1],5,12)
        if not boss_active:
            if bullet_rect.colliderect(enemy_rect):
                score += 1
                enemy_x = random.randint(0,750)
                enemy_y = 50
                bullets.remove(bullet)

        else:
            if bullet_rect.colliderect(boss_rect):
                boss_health -= 1
                bullets.remove(bullet)
                score += 5

    # ------------------------
    # MUERTE JEFE
    # ------------------------

    if boss_health <= 0 and not game_won:

        game_won = True
        entering_name = True

    # ------------------------
    # JUGADOR
    # ------------------------

    player_rect = pygame.Rect(player_x,player_y,40,40)

    pygame.draw.rect(screen,(0,255,0),(player_x,player_y,40,40))

    # ------------------------
    # SCORE
    # ------------------------

    score_text = font.render("Score: "+str(score),True,(255,255,255))
    screen.blit(score_text,(10,10))

    # ------------------------
    # PANTALLA VICTORIA
    # ------------------------

    if game_won:
        screen.fill((0,0,0))
        win_text = font.render("YOU DEFEATED THE BOSS!",True,(255,255,0))
        screen.blit(win_text,(250,100))
        score_text = font.render("FINAL SCORE: "+str(score),True,(255,255,255))
        screen.blit(score_text,(300,150))
        
        if entering_name:
            name_text = font.render(
                "ENTER NAME (3 LETTERS): "+player_name,
                True,
                (255,255,255)
            )
            screen.blit(name_text,(220,220))
        else:
            scores = obtener_scores()
            y = 300
            for nombre,puntos in scores:
                text = font.render(
                    f"{nombre}  {puntos}",
                    True,
                    (255,255,255)
                )
                screen.blit(text,(350,y))
                y += 40

    pygame.display.update()

    clock.tick(60)

pygame.quit()