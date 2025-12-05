import pygame
import math
import random
from constants import *


class Enemy:
    def __init__(self, x, y, level):
        self.rotation = 0
        self.x = x
        self.y = y
        self.size = ENEMY_SIZE
        self.speed = ENEMY_SPEED
        self.level = level
        self.damage = BASE_ENEMY_DAMAGE + (level * 0.8)
        self.health = BASE_ENEMY_HEALTH + (level * 2.5)
        self.max_health = self.health
        self.type = random.choice(["fighter", "bomber", "jet"])

        self.shot = pygame.mixer.Sound("SFX/enemy_shot.ogg")
        self.shot.set_volume(0.2)

        # Determine if this enemy can shoot (only at level 5+)
        self.can_shoot = level >= 5 and random.random() < SHOOTING_ENEMY_CHANCE
        self.shoot_cooldown = random.randint(60, 120)  # Random cooldown between 1-2 seconds
        self.current_cooldown = 0

        # Set properties based on type
        if self.type == "fighter":
            self.color = (220, 60, 60)
            self.speed = 2.0 + (level * 0.1)
            self.health = int(self.health * 1.7)

            self.rocket = pygame.image.load("textures/rocket.png")
            self.rocket_re_L = pygame.transform.scale(self.rocket, (self.size * 1.5, self.size))
            self.rocket_re_R = pygame.transform.flip(self.rocket_re_L, False, True)

        elif self.type == "bomber":
            self.color = (180, 40, 40)
            self.size *= 2
            self.speed = 1.2 + (level * 0.1)
            self.health = int(self.health * 2)

            self.oreshnik = pygame.image.load("textures/oreshnik.png")
            self.oreshnik_re_L = pygame.transform.scale(self.oreshnik, (self.size * 1.5, self.size))
            self.oreshnik_re_R = pygame.transform.flip(self.oreshnik_re_L, False, True)

        else:  # jet
            self.color = (200, 80, 80)
            self.size *= 1.5
            self.speed = 2.5 + (level * 0.1)
            self.health = int(self.health * 1.5)

            self.istribitel = pygame.image.load("textures/istribitel.png")
            self.istribitel_re_L = pygame.transform.scale(self.istribitel, (self.size, self.size))
            self.istribitel_re_R = pygame.transform.flip(self.istribitel_re_L, False, True)


    def move_towards_player(self, player_x, player_y):
        # Calculate direction to player
        dx = player_x - self.x
        dy = player_y - self.y
        dist = max(0.1, math.sqrt(dx * dx + dy * dy))  # Avoid division by zero
        dx, dy = dx / dist, dy / dist
        self.rotation = math.degrees(math.atan2(dy, dx))


        # Move towards player
        self.x += dx * self.speed
        self.y += dy * self.speed

    def can_shoot_now(self):
        if not self.can_shoot:
            return False
        if self.current_cooldown <= 0:
            self.shot.play()
            self.current_cooldown = self.shoot_cooldown
            return True
        self.current_cooldown -= 1
        return False

    def draw(self, surface):
        # Draw enemy airplane based on type
        if self.type == "fighter":
            # Fighter jet - narrow and fast
            rotated_image = pygame.transform.rotate(self.rocket_re_L, -self.rotation)
            rect = rotated_image.get_rect(center=(self.x, self.y))
            surface.blit(rotated_image, rect.topleft)

        elif self.type == "bomber":
            # Bomber - wider and slower
            if -90 < self.rotation < 90:
                rotated_image = pygame.transform.rotate(self.oreshnik_re_L, -self.rotation)
            else:
                rotated_image = pygame.transform.rotate(self.oreshnik_re_R, -self.rotation)

            rect = rotated_image.get_rect(center=(self.x, self.y))
            surface.blit(rotated_image, rect.topleft)

        else:  # jet
            # Jet - medium size, fast
            if -90 < self.rotation < 90:
                rotated_image = pygame.transform.rotate(self.istribitel_re_L, -self.rotation)
            else:
                rotated_image = pygame.transform.rotate(self.istribitel_re_R, -self.rotation)

            rect = rotated_image.get_rect(center=(self.x, self.y))
            surface.blit(rotated_image, rect.topleft)



        # Draw health bar
        bar_width = self.size
        bar_height = 5
        pygame.draw.rect(surface, (50, 50, 50),
                         (self.x - bar_width // 2, self.y - self.size // 2 - 10, bar_width, bar_height))
        health_width = max(0, int(bar_width * (self.health / self.max_health)))
        pygame.draw.rect(surface, (0, 200, 0),
                         (self.x - bar_width // 2, self.y - self.size // 2 - 10, health_width, bar_height))

        # Draw shooting indicator if applicable
        if self.can_shoot:
            pygame.draw.circle(surface, (255, 255, 0), (self.x, self.y + self.size // 2 + 5), 4)