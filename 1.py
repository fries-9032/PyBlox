import pygame
import random
import math

pygame.init()
pygame.mixer.init()

# screen
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Zombie Survival")
clock = pygame.time.Clock()

WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)

# MUSIC
pygame.mixer.music.load("3o9xt-legendary-battle-123615.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# sounds
shoot_sound  = pygame.mixer.Sound("mrfriends-pistol-shot-233473.mp3")
hit_sound    = pygame.mixer.Sound("freesound_community-zombie-bite-96528.mp3")
reload_sound = pygame.mixer.Sound("dragon-studio-gun-reload-2-511308.mp3")
gameover_snd = pygame.mixer.Sound("universfield-game-over-deep-male-voice-clip-352695.mp3")

# state
game_state = "start"

# player
player_rect = pygame.Rect(400,300,40,40)
player_speed = 5

# zombies
def spawn_wave(num, wave):
    zombies = []
    for _ in range(num):
        zombies.append({
            "rect": pygame.Rect(random.randint(0,760), random.randint(0,560), 40, 40),
            "health": 1
        })

    if wave % 5 == 0:
        zombies.append({
            "rect": pygame.Rect(random.randint(0,760), random.randint(0,560), 80, 80),
            "health": 5
        })

    return zombies

zombies = spawn_wave(5, 1)

# bullets
bullets = []
bullet_speed = 10

# ammo system (RESTORED)
ammo = 10
max_ammo = 10
reloading = False
reload_time = 2000
reload_start = 0

# stats
wave = 1
score = 0
health = 20

last_damage_time = 0
damage_delay = 1000

last_shot = 0
shoot_delay = 150

# fonts
font = pygame.font.SysFont(None, 50)
font_small = pygame.font.SysFont(None, 30)

# images
gun_img = pygame.transform.scale(pygame.image.load("36380.jpg").convert(), (30, 30))
zombie_img = pygame.transform.scale(pygame.image.load("5000_5_09.jpeg").convert(), (36, 36))
bg = pygame.transform.scale(pygame.image.load("bg.png").convert(), (800,600))

gun_img.set_colorkey((255,255,255))
zombie_img.set_colorkey((255,255,255))

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # start game
        if event.type == pygame.KEYDOWN:
            if game_state == "start" and event.key == pygame.K_SPACE:
                game_state = "playing"

            if game_state == "game_over" and event.key == pygame.K_r:
                game_state = "start"
                health = 20
                score = 0
                wave = 1
                zombies = spawn_wave(5, 1)
                bullets = []
                ammo = max_ammo
                reloading = False
                player_rect.center = (400,300)
                pygame.mixer.music.play(-1)

        # reload
        if event.type == pygame.KEYDOWN:
            if game_state == "playing":
                if event.key == pygame.K_r and ammo < max_ammo and not reloading:
                    reloading = True
                    reload_start = pygame.time.get_ticks()
                    reload_sound.play()

        # SHOOTING (FIXED + RESTORED)
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and game_state == "playing":
                if ammo > 0 and not reloading:
                    now = pygame.time.get_ticks()
                    if now - last_shot > shoot_delay:
                        last_shot = now

                        mx, my = pygame.mouse.get_pos()
                        dx = mx - player_rect.centerx
                        dy = my - player_rect.centery

                        dist = math.sqrt(dx*dx + dy*dy)
                        if dist != 0:
                            dx /= dist
                            dy /= dist

                        bullets.append({
                            "rect": pygame.Rect(player_rect.centerx, player_rect.centery, 8, 8),
                            "dx": dx,
                            "dy": dy
                        })

                        ammo -= 1
                        shoot_sound.play()

    # ================= START =================
    if game_state == "start":
        screen.fill(BLACK)
        title = font.render("ZOMBIE SURVIVAL", True, WHITE)
        start = font_small.render("Press SPACE to Start", True, WHITE)

        screen.blit(title, title.get_rect(center=(400,250)))
        screen.blit(start, start.get_rect(center=(400,330)))

    # ================= PLAYING =================
    elif game_state == "playing":

        screen.blit(bg, (0,0))

        keys = pygame.key.get_pressed()

        if keys[pygame.K_w]:
            player_rect.y -= player_speed
        if keys[pygame.K_s]:
            player_rect.y += player_speed
        if keys[pygame.K_a]:
            player_rect.x -= player_speed
        if keys[pygame.K_d]:
            player_rect.x += player_speed

        player_rect.x = max(0, min(760, player_rect.x))
        player_rect.y = max(0, min(560, player_rect.y))

        # reload timer
        if reloading:
            now = pygame.time.get_ticks()
            if now - reload_start > reload_time:
                ammo = max_ammo
                reloading = False

        # zombies AI
        for zombie in zombies:
            rect = zombie["rect"]

            dx = player_rect.centerx - rect.centerx
            dy = player_rect.centery - rect.centery
            dist = math.sqrt(dx*dx + dy*dy)

            if dist != 0:
                dx /= dist
                dy /= dist

            rect.x += dx * 2
            rect.y += dy * 2

            now = pygame.time.get_ticks()
            if rect.colliderect(player_rect):
                if now - last_damage_time > damage_delay:
                    health -= 1
                    last_damage_time = now
                    hit_sound.play()

        # bullets movement
        for bullet in bullets:
            bullet["rect"].x += bullet["dx"] * bullet_speed
            bullet["rect"].y += bullet["dy"] * bullet_speed

        # remove off screen bullets
        for bullet in bullets[:]:
            if bullet["rect"].x < 0 or bullet["rect"].x > 800 or bullet["rect"].y < 0 or bullet["rect"].y > 600:
                bullets.remove(bullet)

        # bullet collisions
        for bullet in bullets[:]:
            for zombie in zombies:
                if bullet["rect"].colliderect(zombie["rect"]):
                    bullets.remove(bullet)
                    zombie["health"] -= 1
                    if zombie["health"] <= 0:
                        zombies.remove(zombie)
                        score += 1
                    break

        # waves
        if len(zombies) == 0:
            wave += 1
            zombies = spawn_wave(5 + wave*2, wave)

        # draw zombies
        for zombie in zombies:
            screen.blit(zombie_img, zombie["rect"])

        # gun rotation
        mx, my = pygame.mouse.get_pos()
        angle = math.degrees(math.atan2(-(my-player_rect.centery), (mx-player_rect.centerx)))
        rotated = pygame.transform.rotate(gun_img, angle)
        rect = rotated.get_rect(center=player_rect.center)
        screen.blit(rotated, rect.topleft)

        # bullets DRAW (FIXED)
        for bullet in bullets:
            pygame.draw.circle(screen, WHITE, bullet["rect"].center, 4)

        # UI (RESTORED AMMO)
        screen.blit(font_small.render(f"Score: {score}", True, WHITE), (10,10))
        screen.blit(font_small.render(f"Health: {health}", True, WHITE), (10,40))
        screen.blit(font_small.render(f"Wave: {wave}", True, WHITE), (10,70))
        screen.blit(font_small.render(f"Ammo: {ammo}/{max_ammo}", True, WHITE), (10,100))

        if reloading:
            screen.blit(font_small.render("Reloading...", True, RED), (300,10))

        if health <= 0:
            game_state = "game_over"
            pygame.mixer.music.stop()
            gameover_snd.play()

    # ================= GAME OVER =================
    else:
        screen.fill(BLACK)
        screen.blit(font.render("GAME OVER", True, WHITE), (220,220))
        screen.blit(font_small.render("Press R to Restart", True, WHITE), (200,300))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
