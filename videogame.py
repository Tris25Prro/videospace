# --------------------------------------------
# IMPORTACION DE LIBRERIAS
# pygame sirve para crear videojuegos en Python
import pygame
# serial permite comunicarse con Arduino por el puerto USB
import serial
# random permite generar posiciones aleatorias
import random
# time permite controlar tiempos dentro del juego
import time

# --------------------------------------------
# CONEXION CON ARDUINO
# se abre el puerto COM donde esta conectado el Arduino
# 9600 es la velocidad de comunicacion (debe coincidir con Arduino)
arduino = serial.Serial('COM5',9600,timeout=1)
# se espera 2 segundos para que Arduino termine de reiniciar
time.sleep(2)

# --------------------------------------------
# INICIALIZACION DEL MOTOR DEL JUEGO
# --------------------------------------------

# inicia pygame
pygame.init()

# inicia el sistema de sonido
pygame.mixer.init()


# --------------------------------------------
# CONFIGURACION DE LA VENTANA
# --------------------------------------------

width = 800   # ancho de pantalla
height = 600  # alto de pantalla

# crea la ventana del videojuego
screen = pygame.display.set_mode((width,height))
# titulo de la ventana
pygame.display.set_caption("Arduino Space Shooter")


# --------------------------------------------
# CARGA DE SPRITES (IMAGENES)
# --------------------------------------------

# sprite del jugador
player_sprite = pygame.image.load("game/sprites/nave.png")
player_sprite = pygame.transform.scale(player_sprite,(50,50))

# sprite enemigo
enemy_sprite = pygame.image.load("game/sprites/meteorito.png")
enemy_sprite = pygame.transform.scale(enemy_sprite,(40,40))

# sprite jefe
boss_sprite = pygame.image.load("game/sprites/boss.png")
boss_sprite = pygame.transform.scale(boss_sprite,(140,100))


# --------------------------------------------
# MUSICA DE FONDO
# --------------------------------------------
pygame.mixer.music.load("game/Music/THANATOS _ NEON GENESIS EVANGELION II (Original Soundtrack).mp3")
# -1 significa repetir la musica infinitamente
pygame.mixer.music.play(-1)


# --------------------------------------------
# VARIABLES DEL JUGADOR
# --------------------------------------------

# posicion inicial de la nave
player_x = 500
player_y = 1000

# velocidad de movimiento
player_speed = 25


# --------------------------------------------
# VARIABLES DE BALAS
# lista que guarda todas las balas activas
bullets = []
# laser
laser_active = False
laser_timer = 0

# bomba
bomb_active = False
bomb_timer = 0

# --------------------------------------------
# VARIABLES DE ENEMIGOS
# --------------------------------------------

enemy_x = random.randint(0,750)  # posicion aleatoria
enemy_y = 50                     # aparece arriba
enemy_speed = 1                 # velocidad de caida

missiles = []

# --------------------------------------------
# VARIABLES DEL JEFE
# --------------------------------------------

boss_x = 350
boss_y = 50

boss_health = 20      # vida del jefe
boss_active = False   # aun no aparece
boss_speed = 2


# tiempo cuando inicia el juego
start_time = time.time()


# --------------------------------------------
# VARIABLES DEL JUEGO
# --------------------------------------------
score = 0
font = pygame.font.SysFont(None,40)
running = True
game_over = False


# --------------------------------------------
# BUCLE PRINCIPAL DEL JUEGO
while running:

    # pinta fondo negro
    screen.fill((0,0,0))


    # --------------------------------------------
    # EVENTOS DEL SISTEMA
    for event in pygame.event.get():
        # si el jugador cierra la ventana
        if event.type == pygame.QUIT:
            running = False
    # --------------------------------------------
    # RECIBIR DATOS DESDE ARDUINO
    # --------------------------------------------
    if arduino.in_waiting:

        # leer linea enviada por Arduino
        data = arduino.readline().decode().strip()
        # movimiento izquierda
        if data == "LEFT":
            player_x -= player_speed

        # movimiento derecha
        elif data == "RIGHT":
            player_x += player_speed

        # movimiento arriba
        elif data == "UP":
            player_y -= player_speed

        # movimiento abajo
        elif data == "DOWN":
            player_y += player_speed

        # disparo normal
        elif data == "FIRE":
            bullets.append([player_x+20,player_y,0,-10,0])


        # triple disparo
        elif data == "TRIPLE":

            bullets.append([player_x+20,player_y,0,-10,0])
            bullets.append([player_x+10,player_y,0,-10,0])
            bullets.append([player_x+30,player_y,0,-10,0])


        # escopeta (antes bomba)
        elif data == "BOMB":

            bullets.append([player_x+20,player_y,-3,-8,0])
            bullets.append([player_x+20,player_y,-2,-9,0])
            bullets.append([player_x+20,player_y,0,-10,0])
            bullets.append([player_x+20,player_y,2,-9,0])
            bullets.append([player_x+20,player_y,3,-8,0])


        # laser
        elif data == "LASER":

            laser_active = True
            laser_timer = pygame.time.get_ticks()



    # --------------------------------------------
    # LIMITES DE PANTALLA
    # --------------------------------------------
    # evita que el jugador salga del mapa
    player_x = max(0,min(player_x,width-60))
    player_y = max(0,min(player_y,height-60))

    for missile in missiles:

        if enemy_x > missile[0]:
            missile[0] += 4
        elif enemy_x < missile[0]:
            missile[0] -= 4

        missile[1] -= 6

        pygame.draw.rect(screen,(255,100,0),(missile[0],missile[1],6,14))

    # --------------------------------------------
    # MOVIMIENTO DE BALAS
    for bullet in bullets:

        bullet[0] += bullet[2]   # movimiento horizontal
        bullet[1] += bullet[3]   # movimiento vertical
        bullet[4] += 1           # distancia recorrida

        pygame.draw.rect(screen,(255,255,0),(bullet[0],bullet[1],5,10))

    # elimina balas que salieron de la pantalla
    bullets = [b for b in bullets if b[1] > 0]


    # --------------------------------------------
    # ACTIVAR JEFE DESPUES DE 60 SEGUNDOS
    # --------------------------------------------
    if time.time() - start_time > 60:
        boss_active = True


    # --------------------------------------------
    # LOGICA DEL ENEMIGO NORMAL
    # --------------------------------------------
    if not boss_active:
        # enemigo baja
        enemy_y += enemy_speed

        # si llega al final reaparece arriba
        if enemy_y > height:
            enemy_x = random.randint(0,750)
            enemy_y = 50

        enemy_rect = pygame.Rect(enemy_x,enemy_y,40,40)
        for bullet in bullets:
            bullet_rect = pygame.Rect(bullet[0],bullet[1],5,12)
            if bullet_rect.colliderect(enemy_rect):
                score += 1
                enemy_x = random.randint(0,750)
                enemy_y = 50
                bullets.remove(bullet)

        # dibuja enemigo
        screen.blit(enemy_sprite,(enemy_x,enemy_y))


    # --------------------------------------------
    # LOGICA DEL JEFE
    # --------------------------------------------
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


    # --------------------------------------------
    # DIBUJAR JUGADOR
    # --------------------------------------------

    player_rect = pygame.Rect(player_x,player_y,60,60)
    screen.blit(player_sprite,(player_x,player_y))


    # --------------------------------------------
    # COLISIONES
    # --------------------------------------------

    if not boss_active:
        # si jugador choca con enemigo
        if player_rect.colliderect(enemy_rect):
            game_over = True


    if boss_active:
        # si jugador choca con jefe
        if player_rect.colliderect(boss_rect):
            game_over = True


    # --------------------------------------------
    # PUNTUACION
    # --------------------------------------------

    score_text = font.render("Score: "+str(score),True,(255,255,255))
    screen.blit(score_text,(10,10))


    # --------------------------------------------
    # PANTALLA GAME OVER
    # --------------------------------------------

    if game_over:
        
        overlay = pygame.Surface((width,height))
        overlay.set_alpha(180)
        overlay.fill((0,0,0))
        screen.blit(overlay,(0,0))

        title = font.render("GAME OVER",True,(255,0,0))
        restart = font.render("Cierra la ventana para salir",True,(255,255,255))

        screen.blit(title,(300,250))
        screen.blit(restart,(250,320))

        pygame.display.update()

        continue


    # actualiza pantalla
    pygame.display.update()


# cerrar pygame
pygame.quit()