"""
This .py file contains the functions required for world generation.
"""
import pygame

import settings

from game_classes import *

start_time = pygame.time.get_ticks()

game_map = {}
loaded_chunks = []
obstacle_rects = []


def generate_chunk(x, y):
    chunk_surface = pygame.Surface((CHUNK_SIZE * TILE_SIZE, CHUNK_SIZE * TILE_SIZE), pygame.SRCALPHA)
    chunk_data = []
    obstacles = []

    for y_pos in range(CHUNK_SIZE):
        for x_pos in range(CHUNK_SIZE):
            target_x = x * CHUNK_SIZE + x_pos
            target_y = y * CHUNK_SIZE + y_pos
            tile_type = 0

            height = round(fractal_noise(target_x, 0, octaves=6, persistence=0.5, lacunarity=0.5) * 16)

            if target_y == 8 - height:
                tile_type = 1
            elif target_y > 8 - height:
                tile_type = 2
            elif target_y == 7 - height:
                if random.randint(1, 4) == 1:
                    tile_type = 3
                if random.randint(1, 16) == 1:
                    tile_type = 4

            if random.randint(1, 32) == 1 and target_y == 7 - height:
                eq_type = random.choice(["shield", "dagger"])
                collectible = Collectible(eq_type, target_x * TILE_SIZE, target_y * TILE_SIZE)
                collectible_group.add(collectible)

            # if abs(target_x) == 2000000000 / TILE_SIZE:
            #     tile_type = 2
            # if abs(target_x) > 2000000000 / TILE_SIZE:
            #     tile_type = 0

            if tile_type != 0:
                chunk_data.append(((target_x, target_y), tile_type))

                if tile_type <= 3:
                    tile_image = tile_index[tile_type]
                    tile_image = pygame.transform.scale(tile_image, (TILE_SIZE, TILE_SIZE))
                    chunk_surface.blit(tile_image, (x_pos * TILE_SIZE, y_pos * TILE_SIZE))
                    if tile_type <= 2:
                        obstacles.append(pygame.Rect(int(target_x * TILE_SIZE), int(target_y * TILE_SIZE), TILE_SIZE, TILE_SIZE))
                else:
                    turret = Turret(target_x * TILE_SIZE, target_y * TILE_SIZE)
                    if turret not in turret_group:
                        turret_group.add(turret)

    return {"tiles": chunk_data, "surface": chunk_surface, "chunk_pos": (x, y), "obstacles": obstacles}


def render_chunks():
    global visible_surface, obstacle_rects
    loaded_chunks.clear()

    true_scroll[0] += int((player.pos.x - true_scroll[0] - settings.SCREEN_WIDTH // 2) / 20)
    true_scroll[1] += int((player.pos.y - true_scroll[1] - settings.SCREEN_HEIGHT // 2) / 20)

    obstacle_rects.clear()
    chunk_height = int(settings.SCREEN_HEIGHT / (CHUNK_SIZE * TILE_SIZE)) + 2
    chunk_width = int(settings.SCREEN_WIDTH / (CHUNK_SIZE * TILE_SIZE)) + 3

    for y in range(chunk_height):
        for x in range(chunk_width):
            target_x = x + int(true_scroll[0] / (CHUNK_SIZE * TILE_SIZE)) - 1
            target_y = y + int(true_scroll[1] / (CHUNK_SIZE * TILE_SIZE)) - 1
            target_chunk = f"({target_x},{target_y})"

            if target_chunk not in game_map:
                game_map[target_chunk] = generate_chunk(target_x, target_y)

            gen_chunk = game_map[target_chunk]
            loaded_chunks.append(gen_chunk)

    for chunk in loaded_chunks:
        chunk_data, chunk_surface, chunk_pos = chunk["tiles"], chunk["surface"], chunk["chunk_pos"]
        obstacle_rects.extend(chunk["obstacles"])

        if chunk_data:
            chunk_x = chunk_pos[0] * CHUNK_SIZE * TILE_SIZE - true_scroll[0]
            chunk_y = chunk_pos[1] * CHUNK_SIZE * TILE_SIZE - true_scroll[1]

            if -CHUNK_SIZE * TILE_SIZE < chunk_x < settings.SCREEN_WIDTH and \
                -CHUNK_SIZE * TILE_SIZE < chunk_y < settings.SCREEN_HEIGHT:
                screen.blit(chunk_surface, (chunk_x, chunk_y))

    return tuple(obstacle_rects)