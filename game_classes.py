"""
This .py file contains the classes of the entities and objects involved in the Game.
"""
import math
import time

import pygame

import game
import settings
from settings import *


class WorldEntity(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.pos = pygame.Vector2(x, y)
        self.image = None
        self.rect = None
        self.hitbox = None

    def sync_rect(self):
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.hitbox.center = (
            int(self.rect.centerx - true_scroll[0]),
            int(self.rect.centery - true_scroll[1])
        )


class DayNightCycle:
    def __init__(self):
        self.ttiad = 72
        self.time_of_day = 0
        self.cycle_speed = 0.001
        self.overlay_surface = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)

        self.seconds = 86400 * self.time_of_day // self.ttiad
        self.hours, rem = divmod(self.seconds, 3600)
        self.minutes, self.seconds = divmod(rem, 60)
        self.hours %= 24

    def update(self):
        self.overlay_surface = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT), pygame.SRCALPHA)
        self.time_of_day += self.cycle_speed
        if self.time_of_day > self.ttiad:
            self.time_of_day = 0
            settings.day += 1

        self.seconds = 86400 * self.time_of_day // self.ttiad
        self.hours, rem = divmod(self.seconds, 3600)
        self.minutes, self.seconds = divmod(rem, 60)
        self.hours %= 24

    def draw(self):
        if self.time_of_day < self.ttiad * 20 / 100:
            tint = DARK_SKY
            alpha = 255
        elif self.time_of_day < ((self.ttiad * 20 / 100) + 1.2):
            tint = (255, 140, 0)
            if self.time_of_day < (self.ttiad * 20 / 100 + 0.6):
                alpha = 127 + int(127 * (self.time_of_day - ((self.ttiad * 20 / 100) + 0.6)) * 1.675)
            else:
                settings.bg_color = lerp_color(settings.bg_color, CYAN, (self.time_of_day - ((self.ttiad * 20 / 100) + 0.6)) * 0.5)
                alpha = int(127 * (((self.ttiad * 20 / 100) + 1.2) - self.time_of_day) * 1.675)
        elif self.time_of_day < self.ttiad * 70 / 100:
            tint = (0, 0, 0)
            alpha = 0
        elif self.time_of_day < ((self.ttiad * 70 / 100) + 1.2):
            tint = (255, 140, 0)
            if self.time_of_day < (self.ttiad * 70 / 100 + 0.6):
                alpha = 127 + int(127 * (self.time_of_day - (self.ttiad * 70 / 100 + 0.6)) * 1.675)
            else:
                settings.bg_color = lerp_color(settings.bg_color, DARK_SKY, (self.time_of_day - (self.ttiad * 70 / 100 + 0.6)) * 0.5)
                alpha = int(127 * ((self.ttiad * 70 / 100 + 1.2) - self.time_of_day) * 1.675)
        else:
            tint = DARK_SKY
            alpha = 255

        self.overlay_surface.fill((*tint, alpha))
        screen.blit(self.overlay_surface, (0, 0))


class Fade_text(pygame.sprite.Sprite):
    def __init__(self, text, font, color, x, y, fade_duration=1):
        pygame.sprite.Sprite.__init__(self)
        fading_text_group.empty()
        self.x, self.y = x, y
        self.text = text
        self.font = font
        self.color = color
        self.image = self.font.render(self.text, True, self.color)
        self.rect = self.image.get_rect(center=(x, y))
        self.fade_duration = fade_duration
        self.alpha = 255
        self.fade_rate = self.alpha / (self.fade_duration * 60)

    def update(self):
        self.y -= 0.5
        self.rect.centery = self.y
        if self.alpha > 0:
            self.alpha -= self.fade_rate
            if self.alpha < 0:
                self.alpha = 0
            self.image.set_alpha(self.alpha)
        else:
            self.kill()

    def draw(self):
        screen.blit(self.image, self.rect)


class Popup_text(pygame.sprite.Sprite):
    def __init__(self, text, font, color, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.x, self.y = x, y
        self.text = text
        self.font = font
        self.color = color
        self.text_image = self.font.render(self.text, True, self.color)
        self.text_rect = self.text_image.get_rect(center=(self.x, self.y))
        self.hitbox = self.text_rect
        self.speed = random.choice([-1, 0, 1])
        self.vel_y = -4
        self.width = self.text_image.get_width()
        self.height = self.text_image.get_height()

    def update(self, tile_rects):
        self.hitbox = pygame.Rect(self.text_rect.x - true_scroll[0], self.text_rect.y - true_scroll[1], self.width, self.height)
        self.move(tile_rects)

    def move(self, tile_rects):
        dx, dy = self.speed, 0

        self.vel_y += 0.2
        if self.vel_y > 12:
            self.vel_y = 12
        dy += self.vel_y

        for tile_rect in tile_rects:
            if tile_rect.colliderect(self.text_rect.x, self.text_rect.y + dy, self.width, self.height):
                if self.vel_y > 0:
                    self.kill()

        self.text_rect.x += dx
        self.text_rect.y += dy

    def draw(self):
        screen.blit(self.text_image, self.hitbox)


class Cursor:
    def __init__(self):
        self.image = cursor_image
        self.image = pygame.transform.scale(self.image, (16, 16))
        self.hitbox = self.image.get_rect()

    def allign(self):
        self.hitbox.center = pygame.mouse.get_pos()

    def draw(self):
        if pygame.mouse.get_focused():
            screen.blit(self.image, self.hitbox)


class Player(WorldEntity):
    def __init__(self, x, y, speed, scale):
        super().__init__(x, y)
        self.type = "Player"
        self.base_speed = speed
        self.direction = 1
        self.vel_y = 0
        self.jump = False
        self.in_air = True
        self.flip = False

        self.inventory = []
        self.equipped_item = None
        self.equip_index = -1
        self.equip_cooldown = 200

        self.anime_list = []
        self.frame_index = 0
        self.action_id = 0
        self.update_time = pygame.time.get_ticks()
        anime_types = ["Idle", "Run", "Jump"]
        for anime in anime_types:
            temp_list = []
            num_of_frames = len(os.listdir(f"assets/images/Characters/Player/{anime}"))
            for i in range(num_of_frames):
                image = pygame.image.load(f"assets/images/Characters/Player/{anime}/{i}.png")
                image = pygame.transform.scale(image, (image.get_width() * scale, image.get_height() * scale))
                temp_list.append(image)
            self.anime_list.append(temp_list)
        self.image = self.anime_list[self.action_id][self.frame_index]
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.rect = self.image.get_rect(center = (x, y))
        self.hitbox = self.rect.copy()
        self.pos = pygame.Vector2(self.rect.x, self.rect.y)

    def update(self):
        self.update_anime()
        self.sync_rect()

        self.image = slime_overlap_tint(0, 0, self.rect, self.image, flip=self.flip)

    def move(self, moving_right, moving_left, tile_rects):
        dx, dy = 0, 0

        if moving_right:
            dx = self.base_speed
            self.direction = 1
            self.flip = False
        if moving_left:
            dx = -self.base_speed
            self.direction = -1
            self.flip = True

        if self.jump and not self.in_air:
            self.vel_y = -12
            self.in_air = True
            self.jump = False

        self.vel_y = min(self.vel_y + 0.4, 12)
        dy += self.vel_y

        temp_rect = self.rect.copy()
        temp_rect.x += dx
        for tile in tile_rects:
            if tile.colliderect(temp_rect):
                dx = 0
                break

        temp_rect = self.rect.copy()
        temp_rect.y += dy
        for tile in tile_rects:
            if tile.colliderect(temp_rect):
                if self.vel_y > 0:
                    dy = tile.top - self.rect.bottom - 1
                    self.in_air = False
                elif self.vel_y < 0:
                    dy = tile.bottom - self.rect.top + 1
                self.vel_y = 0
                break

        for slime in slime_group:
            if slime.rect.colliderect(player.rect):
                dx *= 0.5
                dy *= 0.5

        self.pos.x += dx
        self.pos.y += dy

        self.rect.x = int(self.pos.x)
        self.rect.y = int(self.pos.y)

    def update_anime(self):
        ANIMATION_COOLDOWN = (32 if self.action_id == 1 else 100)

        self.image = self.anime_list[self.action_id][self.frame_index]
        if pygame.time.get_ticks() - self.update_time > ANIMATION_COOLDOWN:
            self.frame_index += 1
            self.update_time = pygame.time.get_ticks()
            if self.frame_index >= len(self.anime_list[self.action_id]):
                self.frame_index = 0

    def update_action(self, new_action_id):
        if new_action_id != self.action_id:
            self.action_id = new_action_id
            self.frame_index = 0
            self.update_time = pygame.time.get_ticks()

    def draw(self):
        screen.blit(pygame.transform.flip(self.image, self.flip, False), (self.hitbox.x, self.hitbox.y))


class Slime(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.type = "Slime"
        self.x, self.y = x, y
        self.image = pygame.image.load("assets/images/Tiles/slime.png")
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.hitbox = self.rect.copy()
        self.jump = False
        self.in_air = True
        self.vel_y = 0
        self.base_vel_y = 0.4
        self.last_jump_time = 0
        self.start_time = pygame.time.get_ticks()
        self.jump_interval = 3000
        self.width = self.image.get_width()
        self.height = self.image.get_height()

    def update(self, tile_rects):
        self.hitbox = pygame.Rect(self.rect.x - true_scroll[0], self.rect.y - true_scroll[1], self.width, self.height)
        if abs(player.rect.centerx - self.rect.centerx) < 1000:
            self.ai()
            self.move(tile_rects)

    def ai(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_jump_time > self.jump_interval:
            self.jump = True
            self.last_jump_time = current_time

        # if current_time - self.start_time > 100000:
        #     self.kill()

    def move(self, tile_rects):
        dx, dy = 0, 0

        if self.jump and not self.in_air:
            self.vel_y = -12
            self.jump = False
            self.in_air = True

        if self.in_air:
            pos_multiplier = ((player.rect.centerx - self.rect.centerx) / abs(player.rect.centerx - self.rect.centerx) if player.rect.centerx - self.rect.centerx != 0 else 1)
            dx = pos_multiplier * (6 if abs(player.rect.centerx - self.rect.centerx) >= 6 else abs(player.rect.centerx - self.rect.centerx))
        else:
            dx = 0

        self.vel_y += self.base_vel_y
        if self.vel_y > 12:
            self.vel_y = 12
        dy += self.vel_y

        for tile_rect in tile_rects:
            if tile_rect.colliderect(self.rect.x + dx, self.rect.y, self.width, self.height):
                dx = 0
            if tile_rect.colliderect(self.rect.x, self.rect.y + dy, self.width, self.height):
                if self.vel_y < 0:
                    self.vel_y = 0
                    dy = tile_rect.bottom - self.rect.top
                elif self.vel_y > 0:
                    self.vel_y = -1
                    dy = tile_rect.top - self.rect.bottom
                    self.in_air = False

        for bullet in bullet_group:
            if self.rect.colliderect(bullet.rect):
                bullet.pos.x += dx
                bullet.pos.y += dy

        self.rect.x += dx
        self.rect.y += dy

    def draw(self):
        screen.blit(self.image, self.hitbox)


class Bullet(WorldEntity):
    def __init__(self, x, y, angle):
        super().__init__(x, y)
        self.type = "Bullet"
        self.image = bullet_image
        self.x, self.y = x, y
        self.rect = self.image.get_rect(center=(self.x, self.y))
        self.hitbox = self.rect.copy()
        self.hitbox.center = (self.rect.centerx - true_scroll[0], self.rect.centery - true_scroll[1])
        self.angle = angle
        self.speed = 2
        self.is_seeker = random.choice(range(16)) == 1
        self.cnt_down = 0
        self.dist_travelled = 0

    def update(self):
        if self.is_seeker:
            dx = player.rect.centerx - self.pos.x
            dy = player.rect.centery - self.pos.y
            if dx or dy:
                self.angle = math.atan2(dy, dx)

        move = pygame.Vector2(math.cos(self.angle), math.sin(self.angle)) * self.speed

        self.image = pygame.transform.rotate(bullet_image, -math.degrees(self.angle) - 90)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.hitbox = self.rect.copy()
        self.sync_rect()

        self.image = image_tinter(self.image, (255, 128, 128, 128)) if self.is_seeker else self.image
        move.x, move.y, self.image = slime_overlap_tint(move.x, move.y, self.rect, self.image, True)

        self.pos += move
        self.dist_travelled += self.speed

        if self.dist_travelled > 2048:
            self.kill()

        if self.rect.colliderect(player.rect):
            self.kill()
            text = Popup_text("-1HP", FUTURA_20, WHITE, player.rect.centerx, player.rect.centery - 8)
            text_group.add(text)

        if player.equipped_item:
            if player.equipped_item.type == "Shield":
                if self.rect.colliderect(player.equipped_item.rect):
                    self.kill()
                    player.equipped_item.durability -= 2

    def draw(self):
        screen.blit(self.image, self.hitbox)


class Arrow(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.type = "Arrow"
        self.image = pygame.image.load("assets/images/Tiles/bullet.png")
        self.x, self.y = x, y
        self.speed = 5
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        self.move()

    def move(self):
        self.rect.centerx = self.x - true_scroll[0]
        self.rect.centery = self.y - true_scroll[1]

    def draw(self):
        screen.blit(self.image, self.rect)


class Turret(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.type = "Turret"
        self.x, self.y = x, y
        self.angle = 0
        self.tb_image = turret_body_image
        self.tb_rect = self.tb_image.get_rect(center=(self.x + TILE_SIZE / 2, self.y + TILE_SIZE / 2))
        self.th_image = turret_head_image
        self.th_rect = self.th_image.get_rect(center=(self.x + TILE_SIZE / 2, self.y + TILE_SIZE / 2))
        self.tb_hitbox = self.tb_rect.copy()
        self.th_hitbox = self.th_rect.copy()
        self.shoot_cooldown = 64
        self.player_distance = 0

    def update(self):
        self.tb_hitbox = self.tb_rect.copy()
        self.th_hitbox = self.th_rect.copy()
        self.tb_hitbox.center = (int(self.tb_rect.centerx - true_scroll[0]), int(self.tb_rect.centery - true_scroll[1]))
        self.th_hitbox.center = (int(self.th_rect.centerx - true_scroll[0]), int(self.th_rect.centery - true_scroll[1]))

        self.player_distance = math.sqrt((self.tb_rect.centerx - player.rect.centerx) ** 2 +
                                         (self.tb_rect.centery - player.rect.centery) ** 2)

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.player_distance <= TILE_SIZE * 32:
            self.shoot()

        x_dist = player.rect.x - self.x
        y_dist = player.rect.y - self.y

        self.angle = math.atan2(y_dist, x_dist)
        if abs(x_dist) < 911 and abs(y_dist) < 911:
            self.th_image = pygame.transform.rotate(turret_head_image, -math.degrees(self.angle) - 85)
            self.th_rect = self.th_image.get_rect()

        self.th_rect.centerx = self.tb_rect.centerx - 2
        self.th_rect.centery = self.tb_rect.centery + 4

    def shoot(self):
        if self.shoot_cooldown == 0:
            self.shoot_cooldown = 256
            bullet = Bullet(self.tb_rect.centerx + 1, self.tb_rect.centery, self.angle)
            bullet_group.add(bullet)

    def draw(self):
        screen.blit(self.th_image, self.th_hitbox)
        screen.blit(self.tb_image, self.tb_hitbox)


class Dagger(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.type = "Dagger"
        self.x, self.y = player.rect.centerx, player.rect.centery
        self.image = dagger_image
        self.rect = self.image.get_rect(center=(self.x - self.image.get_width() // 2, self.y))
        self.hitbox = self.rect.copy()

    def update(self):
        self.x, self.y = player.rect.centerx, player.rect.centery
        self.rect = self.image.get_rect(center=(self.x + self.image.get_width() // 2, self.y))
        self.hitbox = self.rect.copy()
        self.hitbox.center = (self.rect.centerx - true_scroll[0], self.rect.centery - true_scroll[1])

    def draw(self):
        screen.blit(self.image, self.hitbox)


class Shield(WorldEntity):
    def __init__(self):
        super().__init__(player.pos.x, player.pos.y)
        self.type = "Shield"
        self.image = shield_image
        self.hitbox = self.image.get_rect(center=(0, 0))
        self.rect = self.hitbox.copy()
        self.durability = 16

    def update(self):
        direction = pygame.Vector2(
            cursor.hitbox.centerx - player.hitbox.centerx,
            cursor.hitbox.centery - player.hitbox.centery
        )

        if direction.length() != 0:
            direction = direction.normalize()

        self.pos = player.pos + direction * 48

        angle = math.degrees(math.atan2(-direction.y, direction.x))
        self.image = pygame.transform.rotate(shield_image, angle)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.hitbox = self.rect.copy()
        self.sync_rect()

        if self.durability <= 0:
            i = player.inventory.index(self)
            player.inventory.pop(i)

            if player.inventory:
                player.equip_index %= len(player.inventory)
                player.equipped_item = player.inventory[player.equip_index]
            else:
                player.equip_index = -1
                player.equipped_item = None
            self.kill()

        self.image = slime_overlap_tint(1, 0, self.rect, self.image, strange=True)

    def draw(self):
        screen.blit(self.image, self.hitbox)


class Collectible(pygame.sprite.Sprite):
    def __init__(self, type, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.type = type
        self.rect = pygame.Rect(x, y, 32, 32)
        self.hitbox = self.rect.copy()
        self.image = pygame.Surface((32, 32))
        
    def update(self):
        self.hitbox = self.rect.copy()
        self.hitbox.center = (int(self.rect.centerx - true_scroll[0]), int(self.rect.centery - true_scroll[1]))

        if self.type == "shield":
            color = CYAN
        elif self.type == "dagger":
            color = RED

        self.image.fill(color)

        if self.rect.colliderect(player.rect) and len(player.inventory) < 9:
            if self.type == "shield":
                shield = Shield()
                player.inventory.append(shield)
            elif self.type == "dagger":
                dagger = Dagger()
                player.inventory.append(dagger)
            self.kill()

    def draw(self):
        screen.blit(self.image, self.hitbox)


player = Player(spawn_point[0] * TILE_SIZE, spawn_point[1] * TILE_SIZE, 5, 2)
# player = Player(0, 0, 5, 2)
cursor = Cursor()

day_night_cycle = DayNightCycle()
