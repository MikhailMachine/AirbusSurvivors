from math import trunc

import pygame
import math
import random
from pygame import mixer

from constants import *


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = PLAYER_SIZE
        self.speed = PLAYER_SPEED
        self.max_health = 50  # Starting health
        self.health = self.max_health
        self.score = 0
        self.level = 1
        self.exp = 0
        self.exp_to_next = 100
        self.direction = 0  # angle in radians
        self.shoot_cooldown = SHOOT_COOLDOWN
        self.cooldown_counter = 0
        self.bullet_damage = 25  # Starting damage
        self.direction_left = True

        # Ability cooldowns
        self.dash_cooldown = 0
        self.impulse_cooldown = 0

        # Dash state
        self.dashing = False
        self.dash_progress = 0
        self.dash_duration = 10  # Frames for dash
        self.dash_start_x = x
        self.dash_start_y = y
        self.dash_target_x = x
        self.dash_target_y = y

        #Player sprite
        self.character = pygame.image.load("textures/ghostofkyiv.png")
        self.character_resize_L = pygame.transform.scale(self.character, (PLAYER_SIZE, PLAYER_SIZE))
        self.character_resize_R = pygame.transform.flip(self.character_resize_L, True, False)

        #Load SFX
        self.dash_FX = pygame.mixer.Sound("SFX\dash.ogg")
        self.impulse_FX = pygame.mixer.Sound("SFX\impulse.ogg")
        self.shot_FX = pygame.mixer.Sound("SFX\shot.ogg")
        self.shot_FX.set_volume(0.15)


    def move(self, keys):
        if self.dashing:
            # Don't move during dash
            return

        # Move player based on keyboard input
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        # Keep player within screen bounds
        self.x = max(self.size // 2, min(SCREEN_WIDTH - self.size // 2, self.x))
        self.y = max(self.size // 2, min(SCREEN_HEIGHT - self.size // 2, self.y))

    def update_direction(self, mouse_pos):
        # Calculate direction to mouse cursor
        dx = mouse_pos[0] - self.x
        dy = mouse_pos[1] - self.y
        self.direction = math.atan2(dy, dx)

    def can_shoot(self):
        if self.cooldown_counter > 0:
            self.cooldown_counter -= 1
            return False
        return True

    def shoot(self):
        if self.can_shoot():
            self.shot_FX.play()
            self.cooldown_counter = self.shoot_cooldown
            from bullet import Bullet  # Import here to avoid circular import
            return Bullet(self.x, self.y, self.direction, self.bullet_damage)
        return None

    def can_dash(self):
        return self.dash_cooldown <= 0 and not self.dashing

    def start_dash(self, keys):
        if self.can_dash():
            self.dash_cooldown = DASH_COOLDOWN
            self.dashing = True
            self.dash_progress = 0
            self.dash_start_x = self.x
            self.dash_start_y = self.y

            # Calculate direction based on pressed keys
            dx = 0
            dy = 0

            # Check which movement keys are pressed
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx = 1
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy = -1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy = 1

            # Normalize diagonal movement to maintain consistent dash distance
            if dx != 0 and dy != 0:
                dx *= 1/(2**0.5)  # 1/sqrt(2) to normalize diagonal
                dy *= 1/(2**0.5)

            # Calculate target position
            self.dash_target_x = self.x + dx * DASH_DISTANCE
            self.dash_target_y = self.y + dy * DASH_DISTANCE

            #Play Dash SFX
            self.dash_FX.play()
            return True
        return False

    def update_dash(self):
        if not self.dashing:
            return

        self.dash_progress += 1
        progress = self.dash_progress / self.dash_duration

        if progress >= 1:
            self.dashing = False
            self.x = self.dash_target_x
            self.y = self.dash_target_y
        else:
            self.x = self.dash_start_x + (self.dash_target_x - self.dash_start_x) * progress
            self.y = self.dash_start_y + (self.dash_target_y - self.dash_start_y) * progress

        # Keep player within screen bounds
        self.x = max(self.size // 2, min(SCREEN_WIDTH - self.size // 2, self.x))
        self.y = max(self.size // 2, min(SCREEN_HEIGHT - self.size // 2, self.y))

    def can_impulse(self):
        return self.impulse_cooldown <= 0

    def perform_impulse(self, enemies, enemy_bullets, particles):
        if self.can_impulse():
            self.impulse_cooldown = IMPULSE_COOLDOWN
            # Create impulse effect particles
            for _ in range(30):
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(0, IMPULSE_RADIUS)
                px = self.x + math.cos(angle) * distance
                py = self.y + math.sin(angle) * distance
                from particle import Particle  # Import here to avoid circular import
                particles.append(Particle(px, py, (100, 200, 255)))

            # Damage enemies in range
            for enemy in enemies[:]:
                dist = math.sqrt((enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2)
                if dist <= IMPULSE_RADIUS:
                    enemy.health -= self.bullet_damage * 2
                    # Create hit particles
                    for _ in range(8):
                        particles.append(Particle(enemy.x, enemy.y, (255, 200, 100)))
                    if enemy.health <= 0:
                        enemies.remove(enemy)
                        self.score += 100
                        self.exp += 20
                        # Create explosion particles
                        for _ in range(15):
                            particles.append(Particle(enemy.x, enemy.y, (255, 100, 50)))

            # Clear enemy bullets in range
            for e_bullet in enemy_bullets[:]:
                dist = math.sqrt((e_bullet.x - self.x) ** 2 + (e_bullet.y - self.y) ** 2)
                if dist <= IMPULSE_RADIUS:
                    enemy_bullets.remove(e_bullet)
                    # Create particle effect
                    for _ in range(5):
                        particles.append(Particle(e_bullet.x, e_bullet.y, (100, 200, 255)))

            # Play impulse SFX
            self.impulse_FX.play()
            return True
        return False

    def update_cooldowns(self):
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        if self.impulse_cooldown > 0:
            self.impulse_cooldown -= 1

    def apply_upgrade(self, upgrade_type):
        # Apply main upgrade
        if upgrade_type == UpgradeType.HEALTH:
            self.max_health += 20
            self.health = self.max_health
        elif upgrade_type == UpgradeType.SPEED:
            self.speed += 0.5
        elif upgrade_type == UpgradeType.FIRE_RATE:
            self.shoot_cooldown = max(5, self.shoot_cooldown - 3)  # Cap at 5 frames
        elif upgrade_type == UpgradeType.DAMAGE:
            self.bullet_damage += 5

        # Apply smaller upgrades to other stats
        if upgrade_type != UpgradeType.HEALTH:
            self.max_health += 5
            self.health = min(self.health + 5, self.max_health)
        if upgrade_type != UpgradeType.SPEED:
            self.speed += 0.1
        if upgrade_type != UpgradeType.FIRE_RATE:
            self.shoot_cooldown = max(5, self.shoot_cooldown - 1)  # Cap at 5 frames
        if upgrade_type != UpgradeType.DAMAGE:
            self.bullet_damage += 1

    def draw(self, surface, keys):

        #flip sprite based on direction
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.direction_left = True
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.direction_left = False

        if self.direction_left:
            surface.blit(self.character_resize_L, (self.x - PLAYER_SIZE // 2, self.y - PLAYER_SIZE // 2))
        else:
            surface.blit(self.character_resize_R, (self.x - PLAYER_SIZE // 2, self.y - PLAYER_SIZE // 2))

        #if keys[pygame.K_UP] or keys[pygame.K_w]:
        #if keys[pygame.K_DOWN] or keys[pygame.K_s]:

        # Draw dash effect if dashing
        if self.dashing:
            pygame.draw.circle(surface, (100, 200, 255), (int(self.x), int(self.y)), self.size // 2, 3)
