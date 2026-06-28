import pygame
import serial
import random
import time
import pygame.mixer
import sqlite3

# Wrapper to provide a concrete serial.Serial implementation
_original_serial_class = getattr(serial, "Serial", None)

class Serial:
    def __init__(self, port, baudrate=9600, timeout=None, *args, **kwargs):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._buffer = b""
        self._serial = None
        self._use_real = False
        self._is_open = False

        if _original_serial_class:
            try:
                self._serial = _original_serial_class(port, baudrate, timeout=timeout, *args, **kwargs)
                self._use_real = True
                self._is_open = True
            except Exception:
                self._serial = None
                self._use_real = False
                self._is_open = True

    def open(self):
        if self._use_real and self._serial and not getattr(self._serial, "is_open", False):
            self._serial.open()
        self._is_open = True

    def close(self):
        if self._use_real and self._serial:
            self._serial.close()
        self._is_open = False

    @property
    def in_waiting(self):
        if self._use_real and self._serial:
            return getattr(self._serial, "in_waiting", 0)
        return len(self._buffer)

    def read(self, size=1):
        if self._use_real and self._serial:
            try:
                return self._serial.read(size)
            except Exception:
                return b""
        if size <= 0:
            return b""
        data = self._buffer[:size]
        self._buffer = self._buffer[size:]
        return data

    def readline(self):
        if self._use_real and self._serial:
            try:
                return self._serial.readline()
            except Exception:
                return b""
        if b"\n" in self._buffer:
            line, sep, rest = self._buffer.partition(b"\n")
            self._buffer = rest
            return line + sep
        result = self._buffer
        self._buffer = b""
        return result

    def write(self, data):
        if self._use_real and self._serial:
            try:
                return self._serial.write(data)
            except Exception:
                return len(data)
        return len(data)

    def reset_input_buffer(self):
        if self._use_real and self._serial:
            self._serial.reset_input_buffer()
        self._buffer = b""

    def reset_output_buffer(self):
        if self._use_real and self._serial:
            self._serial.reset_output_buffer()

    def flush(self):
        if self._use_real and self._serial:
            self._serial.flush()

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

serial.Serial = Serial

# estrellas del fondo
stars = []

for _ in range(100):
    x = random.randint(0, 900)
    y = random.randint(0, 600)
    speed = random.randint(1, 4)

    stars.append([x, y, speed])

arduino = serial.Serial("COM5", 9600, timeout=1)

time.sleep(2)

# ----------------------------
# BASE DE DATOS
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
pygame.init()
pygame.mixer.init()

width = 800
height = 600

screen = pygame.display.set_mode((width,height))
pygame.display.set_caption("Arduino Space Shooter")

font = pygame.font.SysFont("Arial",30)
clock = pygame.time.Clock()

#sprites para el videojuego
player_sprite = pygame.image.load("sprites/nave.png")
player_sprite = pygame.transform.scale(player_sprite,(60,60))

meteor_sprite = pygame.image.load("sprites/meteorito.png")
meteor_sprite = pygame.transform.scale(meteor_sprite,(40,40))

boss_sprite = pygame.image.load("sprites/boss.png")
boss_sprite = pygame.transform.scale(boss_sprite,(160,120))


#---------------------
# musica
# pygame.mixer.music.load("Music\Eric_Skiff_Underclocked.mp3")
# pygame.mixer.music.play(-1)

# ---------------------
# jugador
# ---------------------
player_x = 350
player_y = 500
speed = 40

# ---------------------
# balas
# ---------------------
bullets = []
# laser
laser_active = False
laser_timer = 0

# bomba
bomb_active = False
bomb_timer = 0

tri_active =False
tri_timer =0


# ---------------------
# enemigo
# ---------------------
enemies = []  # lista para guardar todos los enemigos
ENEMY_COUNT = 8  # cantidad deseada
for _ in range(ENEMY_COUNT):
    enemies.append({
        'x': random.randint(0, 750),
        'y': random.randint(-200, 50),  # aparecen escalonados
        'speed': 9
    })

# ---------------------
# jefe
# ---------------------
boss_x = 350
boss_y = 28
boss_health = 80
boss_active = False
boss_speed = 2.8

#tiempo cuando inicia el juego
start_time = time.time()

# --------------------------------------------
# VARIABLES DEL JUEGO
score = 0
# estado del juego

running = True
game_over = False
game_won = False

entering_name=False
player_name = ""

def draw_background():

    screen.fill((0,0,20))  # fondo oscuro azul

    for star in stars:

        star[1] += star[2]  # movimiento hacia abajo

        if star[1] > 600:
            star[0] = random.randint(0, 900)
            star[1] = 0

        pygame.draw.circle(screen,(255,255,255),(star[0],star[1]),2)

def reset_game():
    global player_x, player_y, bullets, enemy_x, enemy_y, enemy_speed
    global boss_active, boss_x, boss_y, boss_health, boss_speed
    global score, game_over, game_won, entering_name, start_time
    global laser_active, bomb_active, tri_active, laser_timer, bomb_timer, tri_timer

    # Jugador
    player_x = 350
    player_y = 500

    # Balas
    bullets = []

    # Enemigo normal
    enemy_x = random.randint(0, 750)
    enemy_y = 50
    enemy_speed = 9

    # Jefe
    boss_active = False
    boss_x = 350
    boss_y = 50
    boss_health = 75
    boss_speed = 2.8

    # Puntuación y estado
    score = 0
    game_over = False
    game_won = False
    entering_name = False
    start_time = time.time()

    # Power-ups
    laser_active = False
    bomb_active = False
    tri_active = False
    laser_timer = 0
    bomb_timer = 0
    tri_timer = 0

while running:

    #screen.fill((0,0,0))
    draw_background()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # --- Tecla para reiniciar ---
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and (game_over or game_won):
                reset_game()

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


    # ---------------------
    # recibir datos arduino
    # ---------------------
    if arduino and arduino.in_waiting and not game_over and not game_won:
        data = arduino.readline().decode().strip()
        if data == "LEFT":
                player_x -= speed

        elif data == "RIGHT":
                player_x += speed

        elif data == "UP":
                player_y -= speed

        elif data == "DOWN":
                player_y += speed
        
        if data == "FIRE":
            bullets.append([player_x+30,player_y, 0,-10,0])
            

            # triple disparo
        elif data == "TRIPLE":
            bullets.append([player_x+20,player_y,-1,-9,0])
            bullets.append([player_x+30,player_y,0,-10,0])
            bullets.append([player_x+40,player_y,1,-9,0])

                # escopeta (antes bomba)
        elif data == "BOMB":
            bullets.append([player_x+30,player_y,-3,-8,0])
            bullets.append([player_x+30,player_y,-1.5,-9,0])
            
            bullets.append([player_x+30,player_y,1.5,-9,0])
            bullets.append([player_x+30,player_y,3,-8,0])

        # laser
        elif data == "LASER":
            bullets.append([player_x+30,player_y,0,-30,0])
            laser_active = True
            laser_timer = pygame.time.get_ticks()


    # ---------------------
    # limites pantalla
    player_x = max(0,min(player_x,width-40))
    player_y = max(0,min(player_y,height-40))


    # ---------------------
    # disparos
    for bullet in bullets:
            bullet[0] += bullet[2]   # movimiento horizontal
            bullet[1] += bullet[3]   # movimiento vertical
            bullet[4] += 1           # distancia recorrida
            
            # dibujar bala
            pygame.draw.rect(screen,(255,255,0),(bullet[0],bullet[1],5,12))
    #bullets = [b for b in bullets if b[1] > 0]
    bullets = [b for b in bullets if b[1] > 0 and b[4] < 34]

    # ---------------------
    # laser
    if laser_active:
        pygame.draw.rect(screen,(255,150,0),(player_x+25,0,10,player_y+20),80)
        if pygame.time.get_ticks() - laser_timer > 800:
            laser_active = False

    # ---------------------
    # bomba
    if bomb_active:
        pygame.draw.circle(screen,(255,150,0),(player_x+20,player_y+20),80, (bullet[0],bullet[1],5,10))
        if pygame.time.get_ticks() - bomb_timer > 500:
            bomb_active = False
            enemy_y = 50
            enemy_x = random.randint(0,750)
            score += 3

    # ---------------------
    # tri-ataque
    if tri_active:
        pygame.draw.rect(screen,(255,150,0),(player_x+20,0,10,player_y+20),80)
        if pygame.time.get_ticks() - tri_timer > 800:
            tri_active = False


    # ---------------------
    # activar jefe
    if time.time() - start_time > 40:
        boss_active = True


    # ---------------------
    # enemigo normal
    if not boss_active:
        for enemy in enemies:
            # mover hacia abajo
            enemy['y'] += enemy['speed']
            # si sale de pantalla, reaparecer arriba
            if enemy['y'] > height:
                enemy['x'] = random.randint(0, 750)
                enemy['y'] = 0

            # colisiones con balas
            enemy_rect = pygame.Rect(enemy['x'], enemy['y'], 40, 40)
            for b in bullets[:]:  # copia para eliminar sin problemas
                bullet_rect = pygame.Rect(b[0], b[1], 5, 25)
                if bullet_rect.colliderect(enemy_rect):
                    score += 1
                    bullets.remove(b)
                    # reaparecer el enemigo en otra posición
                    enemy['x'] = random.randint(0, 750)
                    enemy['y'] = 0

            # dibujar
            screen.blit(meteor_sprite, (enemy['x'], enemy['y']))

    # ---------------------
    # logica del jefe
    if boss_active:
        # el jefe persigue al jugador
        if boss_x < player_x:
            boss_x += boss_speed
        elif boss_x > player_x:
            boss_x -= boss_speed

        if boss_y < player_y:
            boss_y += boss_speed
        elif boss_y > player_y:
            boss_y -= boss_speed

        boss_rect = pygame.Rect(boss_x,boss_y,140,100)
        for bullet in bullets:
            bullet_rect = pygame.Rect(bullet[0],bullet[1],5,12)
            if bullet_rect.colliderect(boss_rect):
                boss_health -= 1
                bullets.remove(bullet)
                score += 2

        # dibuja jefe
        screen.blit(boss_sprite,(boss_x,boss_y))

    # ---------------------
    # jugador
    # ---------------------
    player_rect = pygame.Rect(player_x,player_y,60,60)
    screen.blit(player_sprite,(player_rect.x,player_rect.y))

    # --------------------------------------------
    # COLISIONES
    # --------------------------------------------
    if not boss_active:
        for enemy in enemies:
            enemy_rect = pygame.Rect(enemy['x'], enemy['y'], 40, 40)
            if player_rect.colliderect(enemy_rect):
                game_over = True
    
    if boss_active:
        # si jugador choca con jefe
        if player_rect.colliderect(boss_rect):
            game_over = True

    # ------------------------
    # MUERTE JEFE
    # ------------------------

    if boss_health <= 0 and not game_won:
        game_won = True
        entering_name = True

    # ---------------------
    # interfaz
    # ---------------------
    score_text = font.render("Score: "+str(score),True,(255,255,255))
    screen.blit(score_text,(10,10))

    if boss_active:
        boss_text = font.render("Boss HP: "+str(boss_health),True,(255,255,255))
        screen.blit(boss_text,(600,10))

    if event.type == pygame.KEYDOWN:

        if event.key == pygame.K_r:
            reset_game()

    if game_won:
        screen.fill((0,0,0))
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

    if game_over:
        
        # crea capa oscura
        overlay = pygame.Surface((width,height))
        overlay.set_alpha(180)
        overlay.fill((0,0,0))
        screen.blit(overlay,(0,0))
        title = font.render("GAME OVER",True,(255,0,0))
        screen.blit(title,(320,250))

    pygame.display.update()
    clock.tick(60)

pygame.quit()