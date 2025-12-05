import pygame
import math
import random
from constants import *


def draw_background(surface):
    image = pygame.image.load("textures/kiyiv.png")
    surface.blit(image, (0, 0))

def draw_ui(surface, player, paused):
    # Draw UI background
    ui_rect = pygame.Rect(10, 10, 250, 150)
    pygame.draw.rect(surface, UI_BG, ui_rect, border_radius=10)
    pygame.draw.rect(surface, UI_BORDER, ui_rect, 2, border_radius=10)

    # Health bar
    bar_x, bar_y = 20, 25
    bar_width, bar_height = 200, 20
    pygame.draw.rect(surface, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
    health_width = max(0, int(bar_width * (player.health / player.max_health)))
    pygame.draw.rect(surface, (200, 50, 50), (bar_x, bar_y, health_width, bar_height))
    pygame.draw.rect(surface, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height), 2)

    # Health text
    font = pygame.font.Font("fonts/Geo-Regular.ttf", 20)
    health_text = font.render(f"Health: {round(player.health)}/{player.max_health}", True, TEXT_COLOR)
    surface.blit(health_text, (bar_x, bar_y - 2))

    # Score
    score_text = font.render(f"Score: {player.score}", True, TEXT_COLOR)
    surface.blit(score_text, (20, 60))

    # Level
    level_text = font.render(f"Level: {player.level}", True, TEXT_COLOR)
    surface.blit(level_text, (20, 90))

    # Experience bar
    exp_bar_x, exp_bar_y = 130, 90
    exp_bar_width, exp_bar_height = 120, 10
    pygame.draw.rect(surface, (50, 50, 50), (exp_bar_x, exp_bar_y, exp_bar_width, exp_bar_height))
    exp_width = max(0, int(exp_bar_width * (player.exp / player.exp_to_next)))
    pygame.draw.rect(surface, (50, 200, 50), (exp_bar_x, exp_bar_y, exp_width, bar_height))
    pygame.draw.rect(surface, (100, 100, 100), (exp_bar_x, exp_bar_y, exp_bar_width, bar_height), 1)

    # Stats
    stats_text = font.render(f"DMG: {player.bullet_damage} SPD: {player.speed:.1f} FR: {player.shoot_cooldown}", True,
                             TEXT_COLOR)
    surface.blit(stats_text, (20, 120))

    # Pause indicator
    if paused:
        pause_font = pygame.font.SysFont(None, 48)
        pause_text = pause_font.render("PAUSED", True, (255, 255, 100))
        surface.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2,
                                  SCREEN_HEIGHT // 2 - pause_text.get_height() // 2))


def draw_abilities_ui(surface, player):
    # Draw ability cooldowns at top right
    ability_width = 200
    ability_height = 80
    ability_x = SCREEN_WIDTH - ability_width - 10
    ability_y = 10

    pygame.draw.rect(surface, ABILITY_BG, (ability_x, ability_y, ability_width, ability_height), border_radius=10)
    pygame.draw.rect(surface, UI_BORDER, (ability_x, ability_y, ability_width, ability_height), 2, border_radius=10)

    # Dash ability
    dash_y = ability_y + 15
    dash_width = ability_width - 40
    dash_height = 20
    pygame.draw.rect(surface, (50, 50, 50), (ability_x + 20, dash_y, dash_width, dash_height))
    if player.dash_cooldown > 0:
        dash_progress = 1 - (player.dash_cooldown / DASH_COOLDOWN)
        pygame.draw.rect(surface, (50, 150, 200), (ability_x + 20, dash_y, dash_width * dash_progress, dash_height))
    else:
        pygame.draw.rect(surface, (50, 200, 100), (ability_x + 20, dash_y, dash_width, dash_height))
    pygame.draw.rect(surface, (100, 100, 100), (ability_x + 20, dash_y, dash_width, dash_height), 2)

    font = pygame.font.Font("fonts/Geo-Regular.ttf", 20)
    dash_text = font.render("DASH [LSHIFT]", True, TEXT_COLOR)
    surface.blit(dash_text, (ability_x + 25, dash_y - 2))

    # Impulse ability
    impulse_y = dash_y + 35
    pygame.draw.rect(surface, (50, 50, 50), (ability_x + 20, impulse_y, dash_width, dash_height))
    if player.impulse_cooldown > 0:
        impulse_progress = 1 - (player.impulse_cooldown / IMPULSE_COOLDOWN)
        pygame.draw.rect(surface, (200, 50, 100),
                         (ability_x + 20, impulse_y, dash_width * impulse_progress, dash_height))
    else:
        pygame.draw.rect(surface, (200, 100, 50), (ability_x + 20, impulse_y, dash_width, dash_height))
    pygame.draw.rect(surface, (100, 100, 100), (ability_x + 20, impulse_y, dash_width, dash_height), 2)

    impulse_text = font.render("IMPULSE [SPACE]", True, TEXT_COLOR)
    surface.blit(impulse_text, (ability_x + 25, impulse_y - 2))


def draw_crosshair(surface, pos):
    # Draw a crosshair at the mouse position
    pygame.draw.line(surface, (200, 200, 100), (pos[0] - 15, pos[1]), (pos[0] + 15, pos[1]), 2)
    pygame.draw.line(surface, (200, 200, 100), (pos[0], pos[1] - 15), (pos[0], pos[1] + 15), 2)
    pygame.draw.circle(surface, (200, 200, 100), pos, 10, 2)


def draw_upgrade_menu(surface, player_level):
    # Draw upgrade menu background
    menu_width = 450
    menu_height = 400
    menu_x = (SCREEN_WIDTH - menu_width) // 2
    menu_y = (SCREEN_HEIGHT - menu_height) // 2

    pygame.draw.rect(surface, UPGRADE_BG, (menu_x, menu_y, menu_width, menu_height), border_radius=15)
    pygame.draw.rect(surface, UI_BORDER, (menu_x, menu_y, menu_width, menu_height), 3, border_radius=15)

    # Title
    font = pygame.font.SysFont(None, 48)
    title = font.render("LEVEL UP!", True, (255, 255, 100))
    surface.blit(title, (menu_x + (menu_width - title.get_width()) // 2, menu_y + 20))

    # Subtitle
    font = pygame.font.SysFont(None, 28)
    subtitle = font.render(f"Choose an upgrade for Level {player_level}", True, TEXT_COLOR)
    surface.blit(subtitle, (menu_x + (menu_width - subtitle.get_width()) // 2, menu_y + 70))

    # Upgrade options
    upgrades = [
        ("Health: +20 max HP", "Increases your maximum health"),
        ("Speed: +0.5 movement", "Makes you faster"),
        ("Fire Rate: -3 cooldown", "Shoots more frequently"),
        ("Damage: +5 per bullet", "More powerful shots")
    ]

    button_height = 50
    button_margin = 10
    total_button_height = len(upgrades) * button_height + (len(upgrades) - 1) * button_margin
    start_y = menu_y + 120

    for i, (title, desc) in enumerate(upgrades):
        button_y = start_y + i * (button_height + button_margin)
        button_rect = pygame.Rect(menu_x + 25, button_y, menu_width - 50, button_height)

        # Draw button
        mouse_pos = pygame.mouse.get_pos()
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(surface, UPGRADE_HOVER, button_rect, border_radius=8)
        else:
            pygame.draw.rect(surface, (60, 60, 90), button_rect, border_radius=8)

        pygame.draw.rect(surface, UI_BORDER, button_rect, 2, border_radius=8)

        # Draw button text
        font = pygame.font.SysFont(None, 24)
        text = font.render(title, True, TEXT_COLOR)
        surface.blit(text, (button_rect.centerx - text.get_width() // 2,
                            button_rect.centery - text.get_height() // 2))

    return [pygame.Rect(menu_x + 25, start_y + i * (button_height + button_margin),
                        menu_width - 50, button_height) for i in range(len(upgrades))]