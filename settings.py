"""
This .py file contains the essential functions, variables and groups involved in the game.
"""

# Add imports here
import pygame
import os
import sys
import time
import random
import math
import noise

from opensimplex import OpenSimplex

pygame.init()

# Set window resolution and initialize game window
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = int(SCREEN_WIDTH * 0.75)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Ninja: The Runner")

# Set and control FPS
clock = pygame.time.Clock()
FPS = 60

day = 0
# spawn_point = (67108811, 0);
spawn_point = (0, 0)
noise_cache={}
seed = random.randint(0, sys.maxsize)
random.seed(seed)
simplex = OpenSimplex(seed)

# Add colors here
BLACK = (0, 0, 0)
GREY = (127, 127, 127)
WHITE = (255, 255, 255)
CYAN = (97, 118, 140)
DARK_SKY = (32, 32, 32)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Add fonts here
FUTURA_24 = pygame.font.SysFont("FUTURA", 24)
FUTURA_20 = pygame.font.SysFont("FUTURA", 20)

# Game map variables
TILE_SIZE = 32
CHUNK_SIZE = 8

# Add images' path here
CURSOR_IMAGE_PATH = "assets/images/Cursor/cursor.png"
BULLET_IMAGE_PATH = "assets/images/Tiles/bullet.png"
SHIELD_IMAGE_PATH = "assets/images/Tiles/shield.png"
DAGGER_IMAGE_PATH = "assets/images/Equipments/Dager/dager_1.png"
TURRET_BODY_IMAGE_PATH = "assets/images/Tiles/turret_body.png"
TURRET_HEAD_IMAGE_PATH = "assets/images/Tiles/turret_head.png"
GRASS_IMAGE_PATH = "assets/images/Tiles/grass.png"
DIRT_IMAGE_PATH = "assets/images/Tiles/dirt.png"
PLANT_IMAGE_PATH = "assets/images/Tiles/plant.png"

# Load images here
cursor_image = pygame.image.load(CURSOR_IMAGE_PATH)

bullet_image = pygame.image.load(BULLET_IMAGE_PATH)
shield_image = pygame.image.load(SHIELD_IMAGE_PATH)
dagger_image = pygame.image.load(DAGGER_IMAGE_PATH)

turret_body_image = pygame.image.load(TURRET_BODY_IMAGE_PATH)
turret_body_image = pygame.transform.scale(turret_body_image, (TILE_SIZE, TILE_SIZE))
turret_head_image = pygame.image.load(TURRET_HEAD_IMAGE_PATH)
turret_head_image = pygame.transform.scale(turret_head_image, (turret_head_image.get_width(), turret_head_image.get_height()))

grass_image = pygame.image.load(GRASS_IMAGE_PATH)
dirt_image = pygame.image.load(DIRT_IMAGE_PATH)
plant_image = pygame.image.load(PLANT_IMAGE_PATH)

tile_index = {
    1 : grass_image,
    2 : dirt_image,
    3 : plant_image,
}

# Game camera variables
true_scroll = [spawn_point[0] * TILE_SIZE, spawn_point[1] * TILE_SIZE]
bg_color = DARK_SKY
blur_strength = 0
paused_frame = None

# Add groups here
text_group = pygame.sprite.Group()
fading_text_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
turret_group = pygame.sprite.Group()
slime_group = pygame.sprite.Group()
arrow_group = pygame.sprite.Group()
collectible_group = pygame.sprite.Group()

# Add player movement variables here
isMovingRight = False
isMovingLeft = False

# Add game control variables here
isShifting = False
isInDebugMode = True
isHitboxShown = False
isGamePaused = False

def blur_surface(surface, amt):
    if amt < 1:
        raise ValueError(f"Arg amt should be greater than or equal to 1. Passed vqalue is {amt}")
    scale = 1.0 / float(amt)
    surf_size = surface.get_size()
    scale_size = (int(surf_size[0] * scale), int(surf_size[1] * scale))
    surf = pygame.transform.smoothscale(surface, scale_size)
    surf = pygame.transform.smoothscale(surf, surf_size)

    return surf


def lerp_color(start_color, end_color, t):
    """Linearly interpolates between two colors."""
    rtn_color = (
        int(start_color[0] + (end_color[0] - start_color[0]) * t),
        int(start_color[1] + (end_color[1] - start_color[1]) * t),
        int(start_color[2] + (end_color[2] - start_color[2]) * t)
    )
    return rtn_color


# Add game essential functions here
def draw_text(text, font, color, x, y, centralize=False):
    image = font.render(text, True, color)
    image_rect = image.get_rect(center=(SCREEN_WIDTH // 2, y))
    if centralize:
        screen.blit(image, image_rect)
    else:
        screen.blit(image, (x, y))


def fractal_noise(x, y, octaves=1, persistence=0.64, lacunarity=2.0, scale=0.1):
    key = (x, y, octaves, persistence, lacunarity, scale)
    if key in noise_cache:
        return noise_cache[key]

    total, frequency, amplitude, max_value = 0, 1.0, 1.0, 0
    for _ in range(octaves):
        total += simplex.noise2(x * frequency * scale, y * frequency * scale) * amplitude
        max_value += amplitude
        amplitude *= persistence
        frequency *= lacunarity

    result = (total / max_value + 1) / 2
    noise_cache[key] = result
    return result


def slime_overlap_tint(move_x, move_y, rect, image, affect_movement=False, strange=False, flip=False, tint_color=(0, 128, 0, 128)):
    image = pygame.transform.flip(image, flip, False)
    for slime in slime_group:
        if slime.rect.colliderect(rect):
            move_x = move_x * 0.5
            move_y = move_y * 0.5

            intersect_rect = slime.rect.clip(rect)
            offset = (intersect_rect.x - rect.x, intersect_rect.y - rect.y)
            tinted_image = pygame.Surface(image.get_size(), pygame.SRCALPHA)
            tinted_image.blit(image, (0, 0))
            tint_mask = pygame.Surface(intersect_rect.size, pygame.SRCALPHA)
            tint_mask.fill(tint_color)
            tinted_image.blit(tint_mask, offset, special_flags=pygame.BLEND_RGB_MULT)
            image = tinted_image.convert_alpha()

    if affect_movement:
        return [move_x, move_y, image]
    else:
        return pygame.transform.flip(image, flip, False)


def image_tinter(image, tint_color=(0, 0, 0, 0), flip=False):
    image = pygame.transform.flip(image, flip, False)

    tinted_image = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    tinted_image.blit(image, (0, 0))

    tint_mask = pygame.Surface(image.get_size(), pygame.SRCALPHA)
    tint_mask.fill(tint_color)

    tinted_image.blit(tint_mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

    image = tinted_image.convert_alpha()

    return pygame.transform.flip(image, flip, False)


def blur_surf(surf, amnt=4):
    if amnt <= 0:
        return surf.copy()

    scale = 1.0 / amnt
    w, h = surf.get_size()
    small = pygame.transform.smoothscale(surf, (int(w * scale), int(h * scale)))
    return pygame.transform.smoothscale(small, (w, h))
