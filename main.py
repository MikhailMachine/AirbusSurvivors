import pygame
import sys
import math
import random
from player import Player
from enemy import Enemy
from bullet import Bullet, EnemyBullet
from particle import Particle
from constants import *
from ui import draw_ui, draw_abilities_ui, draw_upgrade_menu, draw_crosshair, draw_background
from pygame import mixer
from timer import GameTimer  # Import the timer


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Airbus Survivors")
    clock = pygame.time.Clock()

    # Initialize timer
    game_timer = GameTimer()

    # Load SFX
    death_sounds = [
        pygame.mixer.Sound("SFX/Death/death1.ogg"),
        pygame.mixer.Sound("SFX/Death/death2.ogg"),
        pygame.mixer.Sound("SFX/Death/death3.ogg"),
        pygame.mixer.Sound("SFX/Death/death4.ogg"),
        pygame.mixer.Sound("SFX/Death/death5.ogg")
    ]

    # Create player
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    # Lists for game objects
    enemies = []
    bullets = []
    enemy_bullets = []
    particles = []

    # Spawn timer
    spawn_timer = 0

    # Game state
    paused = False
    show_level_up = False
    upgrade_buttons = []

    def reset_game():
        nonlocal player, enemies, bullets, enemy_bullets, particles, spawn_timer, paused, show_level_up
        player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        enemies = []
        bullets = []
        enemy_bullets = []
        particles = []
        spawn_timer = 0
        paused = False
        show_level_up = False

        # Reset timer
        game_timer.stop()
        game_timer.start()

    def spawn_enemy():
        side = random.randint(0, 3)
        if side == 0:  # Top
            x = random.randint(0, SCREEN_WIDTH)
            y = -ENEMY_SIZE
        elif side == 1:  # Right
            x = SCREEN_WIDTH + ENEMY_SIZE
            y = random.randint(0, SCREEN_HEIGHT)
        elif side == 2:  # Bottom
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT + ENEMY_SIZE
        else:  # Left
            x = -ENEMY_SIZE
            y = random.randint(0, SCREEN_HEIGHT)
        enemies.append(Enemy(x, y, player.level))

    def create_particles(x, y, color, count):
        for _ in range(count):
            particles.append(Particle(x, y, color))

    def draw_all_objects():
        # Draw particles
        for particle in particles:
            particle.draw(screen)

        # Draw enemy bullets
        for e_bullet in enemy_bullets:
            e_bullet.draw(screen)

        # Draw enemies
        for enemy in enemies:
            enemy.draw(screen)

        # Draw player bullets
        for bullet in bullets:
            bullet.draw(screen)

        # Draw player
        player.draw(screen, keys)

        # Draw crosshair at mouse position
        draw_crosshair(screen, mouse_pos)

    # Start the game timer
    game_timer.start()

    # Game loop
    running = True
    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused
                    if paused:
                        game_timer.pause()
                    else:
                        game_timer.resume()
                if event.key == pygame.K_LSHIFT and not paused and not show_level_up and player.health > 0:
                    player.start_dash(pygame.key.get_pressed())
                if event.key == pygame.K_SPACE and not paused and not show_level_up and player.health > 0:
                    player.perform_impulse(enemies, enemy_bullets, particles)
                if event.key == pygame.K_r and player.health <= 0:
                    reset_game()
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and show_level_up:
                # Check if an upgrade button was clicked
                for i, button in enumerate(upgrade_buttons):
                    if button.collidepoint(event.pos):
                        # Apply the upgrade
                        upgrade_types = [
                            UpgradeType.HEALTH,
                            UpgradeType.SPEED,
                            UpgradeType.FIRE_RATE,
                            UpgradeType.DAMAGE
                        ]
                        player.apply_upgrade(upgrade_types[i])
                        show_level_up = False
                        paused = False
                        game_timer.resume()  # Resume timer after level up
                        break

        # If game is paused or showing level up menu, skip game logic
        if paused or show_level_up or player.health <= 0:
            # Draw everything even when paused
            screen.fill(BACKGROUND)
            draw_background(screen)
            draw_all_objects()

            # Draw timer (will show paused time)
            game_timer.draw(screen)

            # Draw UI
            draw_ui(screen, player, paused)
            draw_abilities_ui(screen, player)

            # Draw level up menu if needed
            if show_level_up:
                upgrade_buttons = draw_upgrade_menu(screen, player.level)

            # Draw game over message if needed
            if player.health <= 0:
                # Stop timer when game over
                game_timer.stop()

                GO_font = pygame.font.Font("fonts/RubikGlitch-Regular.ttf", 69)
                game_over_text = GO_font.render(f"GAME OVER", True, (220, 50, 50))
                screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                                             SCREEN_HEIGHT // 2 - game_over_text.get_height() // 2))

                GO_font = pygame.font.Font("fonts/RubikGlitch-Regular.ttf", 40)
                restart_text = GO_font.render("Press R to Restart or ESC to Quit", True, TEXT_COLOR)
                screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                                           SCREEN_HEIGHT // 2 + 50))

            pygame.display.flip()
            clock.tick(FPS)
            continue

        # Update player dash
        player.update_dash()

        # Update cooldowns
        player.update_cooldowns()

        # Get keyboard input for player movement
        keys = pygame.key.get_pressed()
        player.move(keys)

        # Update player direction based on mouse position
        mouse_pos = pygame.mouse.get_pos()
        player.update_direction(mouse_pos)

        # Auto-shoot if possible
        new_bullet = player.shoot()
        if new_bullet:
            bullets.append(new_bullet)

        # Spawn enemies
        spawn_timer += 1
        # Adjust spawn rate based on player level (more enemies at higher levels)
        spawn_rate = max(30, BASE_ENEMY_SPAWN_RATE - (player.level * 1.8))
        if spawn_timer >= spawn_rate:
            spawn_timer = 0
            spawn_enemy()

        # Update enemies and handle shooting
        for enemy in enemies[:]:
            enemy.move_towards_player(player.x, player.y)

            # Handle enemy shooting
            if enemy.can_shoot_now():
                # Calculate angle to player
                dx = player.x - enemy.x
                dy = player.y - enemy.y
                angle = math.atan2(dy, dx)
                damage = BASE_ENEMY_DAMAGE + (player.level * 0.6)  # Damage scales with level
                enemy_bullets.append(EnemyBullet(enemy.x, enemy.y, angle, damage))

            # Check collision with player (only if not dashing)
            if not player.dashing:
                dist = math.sqrt((enemy.x - player.x) ** 2 + (enemy.y - player.y) ** 2)
                if dist < (enemy.size + player.size // 2) / 2:
                    player.health -= enemy.damage
                    create_particles(enemy.x, enemy.y, (255, 100, 100), 10)
                    enemies.remove(enemy)
                    random.choice(death_sounds).play()

        # Update player bullets
        for bullet in bullets[:]:
            bullet.update()

            # Remove bullets that go off screen
            if bullet.is_off_screen():
                bullets.remove(bullet)
                continue

            # Check collision with enemies
            for enemy in enemies[:]:
                dist = math.sqrt((bullet.x - enemy.x) ** 2 + (bullet.y - enemy.y) ** 2)
                if dist < (bullet.size + enemy.size / 2):
                    enemy.health -= bullet.damage
                    create_particles(bullet.x, bullet.y, (255, 200, 100), 5)

                    # Remove bullet and enemy if health depleted
                    if bullet in bullets:
                        bullets.remove(bullet)
                    if enemy.health <= 0:
                        enemies.remove(enemy)
                        random.choice(death_sounds).play()
                        player.score += 100
                        player.exp += 20
                        create_particles(enemy.x, enemy.y, (255, 100, 50), 15)

                    break  # Break to avoid hitting multiple enemies with one bullet

        # Update enemy bullets
        for e_bullet in enemy_bullets[:]:
            e_bullet.update()

            # Remove bullets that go off screen
            if e_bullet.is_off_screen():
                enemy_bullets.remove(e_bullet)
                continue

            # Check collision with player (only if not dashing)
            if not player.dashing:
                dist = math.sqrt((e_bullet.x - player.x) ** 2 + (e_bullet.y - player.y) ** 2)
                if dist < (e_bullet.size + player.size // 2):
                    player.health -= e_bullet.damage
                    create_particles(e_bullet.x, e_bullet.y, (255, 150, 100), 8)
                    enemy_bullets.remove(e_bullet)

        # Update particles
        for particle in particles[:]:
            particle.update()
            if particle.is_dead():
                particles.remove(particle)

        # Level up check
        if player.exp >= player.exp_to_next:
            player.level += 1
            player.exp = 0
            player.exp_to_next = int(player.exp_to_next * 1.5)
            show_level_up = True
            paused = True  # Pause the game when level up menu appears
            game_timer.pause()  # Pause timer during level up
            upgrade_buttons = []

        # Check for game over
        if player.health <= 0:
            player.health = 0
            create_particles(player.x, player.y, (255, 100, 50), 50)

        # Drawing
        screen.fill(BACKGROUND)
        draw_background(screen)
        draw_all_objects()

        # Draw timer
        game_timer.draw(screen)

        # Draw UI
        draw_ui(screen, player, paused)
        draw_abilities_ui(screen, player)

        # Draw level up menu if needed
        if show_level_up:
            upgrade_buttons = draw_upgrade_menu(screen, player.level)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()