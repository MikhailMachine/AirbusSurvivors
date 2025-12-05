import pygame
import math
from constants import *


class Bullet:
    def __init__(self, x, y, angle, damage):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = BULLET_SPEED
        self.size = BULLET_SIZE
        self.damage = damage

    def update(self):
        # Move bullet in the direction of its angle
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, BULLET_COLOR, (int(self.x), int(self.y)), self.size)

    def is_off_screen(self):
        return (self.x < 0 or self.x > SCREEN_WIDTH or
                self.y < 0 or self.y > SCREEN_HEIGHT)


class EnemyBullet:
    def __init__(self, x, y, angle, damage):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = ENEMY_BULLET_SPEED  # Fixed speed regardless of level
        self.size = ENEMY_BULLET_SIZE
        self.damage = damage

    def update(self):
        # Move bullet in the direction of its angle
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, ENEMY_BULLET_COLOR, (int(self.x), int(self.y)), self.size)

    def is_off_screen(self):
        return (self.x < 0 or self.x > SCREEN_WIDTH or
                self.y < 0 or self.y > SCREEN_HEIGHT)