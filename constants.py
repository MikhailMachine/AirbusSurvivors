import pygame

# Screen dimensions
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700

# Colors
BACKGROUND = (10, 20, 40)
PLAYER_COLOR = (0, 150, 255)
ENEMY_COLOR = (220, 60, 60)
BULLET_COLOR = (255, 215, 0)
ENEMY_BULLET_COLOR = (255, 100, 100)
TEXT_COLOR = (220, 220, 220)
UI_BG = (30, 30, 50, 180)
UI_BORDER = (80, 120, 200)
UPGRADE_BG = (40, 40, 70, 200)
UPGRADE_HOVER = (60, 60, 100, 220)
PAUSE_BG = (0, 0, 0, 180)
ABILITY_BG = (20, 20, 40, 180)
ABILITY_COOLDOWN = (80, 80, 120, 180)

# Game constants
FPS = 60
PLAYER_SIZE = 50
ENEMY_SIZE = 25
BULLET_SIZE = 8
ENEMY_BULLET_SIZE = 6
PLAYER_SPEED = 3  # Starting speed
ENEMY_SPEED = 1.5
BULLET_SPEED = 7
ENEMY_BULLET_SPEED = 5  # Fixed speed regardless of level
SPAWN_RATE = 60  # frames between enemy spawns
SHOOT_COOLDOWN = 25  # Starting cooldown
DASH_COOLDOWN = FPS * 2  # 2 seconds in frames
IMPULSE_COOLDOWN = FPS * 3  # 3 seconds in frames
DASH_DISTANCE = 100  # Distance of dash
IMPULSE_RADIUS = 110  # Radius of impulse
BASE_ENEMY_SPAWN_RATE = 60  # Starting spawn rate
BASE_ENEMY_DAMAGE = 10  # Starting enemy damage
BASE_ENEMY_HEALTH = 30  # Starting enemy health
SHOOTING_ENEMY_CHANCE = 0.3  # 30% chance for enemies to be shooters at level 5+

from enum import Enum

class UpgradeType(Enum):
    HEALTH = "Health"
    SPEED = "Speed"
    FIRE_RATE = "Fire Rate"
    DAMAGE = "Damage"