"""
This .py file contains the main game loop of the game
"""

from world import *

class Game:
    def __init__(self):
        self.running = True
        self.last_time = time.time()
        self.start_time = pygame.time.get_ticks()
        self.last_equip_time = 0
        self.equip_cooldown = 200

    def cursor(self):
        if not settings.isGamePaused:
            pygame.mouse.set_visible(False)
        cursor.allign()
        cursor.draw()

    def event_handler(self):
        current_time = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    settings.isGamePaused = not settings.isGamePaused
                if event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                    settings.isShifting = True
                
                if event.key == pygame.K_d:
                    settings.isMovingRight = True
                if event.key == pygame.K_a:
                    settings.isMovingLeft = True
                if event.key == pygame.K_w:
                    player.jump = True

                if event.key == pygame.K_e and current_time - self.last_equip_time >= player.equip_cooldown:
                    if player.inventory:
                        player.equip_index = (player.equip_index + 1) % len(player.inventory)
                        player.equipped_item = player.inventory[player.equip_index]
                        fade_text = Fade_text(f"Player equipped {player.equipped_item.type}", FUTURA_24, WHITE, settings.SCREEN_WIDTH // 2, 100)
                        fading_text_group.add(fade_text)
                        self.last_equip_time = current_time
                if event.key == pygame.K_m and current_time - self.last_equip_time >= player.equip_cooldown:
                    player.equip_index = -1
                    player.equipped_item = None
                    self.last_equip_time = current_time
                        
                if event.key == pygame.K_F3 and settings.isShifting:
                    if settings.isInDebugMode:
                        settings.isHitboxShown = False
                        fade_out_text = Fade_text("Debug Mode Disabled!", FUTURA_24, WHITE, settings.SCREEN_WIDTH // 2, 100)
                        fading_text_group.add(fade_out_text)
                    else:
                        fade_out_text = Fade_text("Debug Mode Enabled!", FUTURA_24, WHITE, settings.SCREEN_WIDTH // 2, 100)
                        fading_text_group.add(fade_out_text)
                    settings.isInDebugMode = not settings.isInDebugMode

                if event.key == pygame.K_TAB and settings.isInDebugMode:
                    settings.isHitboxShown = not settings.isHitboxShown
                    if settings.isHitboxShown:
                        fade_out_text = Fade_text("HitBoxes Shown!", FUTURA_24, WHITE, settings.SCREEN_WIDTH // 2, 100)
                        fading_text_group.add(fade_out_text)
                    else:
                        fade_out_text = Fade_text("HitBoxes Hidden!", FUTURA_24, WHITE, settings.SCREEN_WIDTH // 2, 100)
                        fading_text_group.add(fade_out_text)

                if event.key == pygame.K_n:
                    day_night_cycle.cycle_speed *= 100


            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                    settings.isShifting = False

                if event.key == pygame.K_d:
                    settings.isMovingRight = False
                if event.key == pygame.K_a:
                    settings.isMovingLeft = False

                if event.key == pygame.K_n:
                    day_night_cycle.cycle_speed /= 100

            if event.type == pygame.VIDEORESIZE:
                (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT) = screen.get_size()

    def update_player_animation(self):
        if player.in_air:
            player.update_action(2)
        elif settings.isMovingLeft or settings.isMovingRight:
            player.update_action(1)
        else:
            player.update_action(0)

    def draw_hit_boxes(self, obstacle_rects):
        if settings.isHitboxShown:
            [pygame.draw.rect(screen, BLACK, player.hitbox, True, 1)]
            [pygame.draw.rect(screen, RED, slime.hitbox, True, 1) for slime in slime_group]
            [pygame.draw.rect(screen, RED, bullet.hitbox, True, 1) for bullet in bullet_group]
            [pygame.draw.rect(screen, RED, turret.th_hitbox, True, 1) for turret in turret_group]
            [pygame.draw.rect(screen, RED, turret.tb_hitbox, True, 1) for turret in turret_group]
            if player.equipped_item:
                [pygame.draw.rect(screen, BLUE, player.equipped_item.hitbox, True, 1)]
            [pygame.draw.rect(screen, BLUE, (tile.x - true_scroll[0], tile.y - true_scroll[1], TILE_SIZE, TILE_SIZE), True, 1) for tile in obstacle_rects]
        # for slime in slime_group:
        #     pygame.draw.rect(screen, RED, slime, T rue, 1)

    def debug_mode(self):
        y = 0
        if settings.isInDebugMode:
            draw_text(f"World Seed: {seed}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"X: {int(player.rect.centerx / TILE_SIZE)}, Y: {64 - int(player.rect.centery / TILE_SIZE)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"FPS: {round(clock.get_fps())}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"TOD Value: {round(day_night_cycle.time_of_day, 2)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Time: {int(day_night_cycle.hours):02d}:{int(day_night_cycle.minutes):02d}:{int(day_night_cycle.seconds):02d}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Day {settings.day}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Bullet nos: {len(bullet_group)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Turret nos: {len(turret_group)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Slime nos: {len(slime_group)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Total Chunks Loaded: {len(loaded_chunks)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Total Chunks Created: {len(game_map)}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            draw_text(f"Window Resolution: {settings.SCREEN_WIDTH}x{settings.SCREEN_HEIGHT}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)
            if player.inventory:
                draw_text(f"Player Inventory: {[item.type for item in player.inventory]}", FUTURA_24, WHITE, 0, (y := y + 1) * 16)

    def update_groups(self):
        day_night_cycle.update()

        if not settings.isGamePaused:
            obstacle_rects = render_chunks()

            [slime.update(obstacle_rects) for slime in slime_group]
            player.move(settings.isMovingRight, settings.isMovingLeft, obstacle_rects)
            player.update()
            if player.equipped_item:
                player.equipped_item.update()
            [collectible.update() for collectible in collectible_group]
            [bullet.update() for bullet in bullet_group]
            [arrow.update() for arrow in arrow_group]
            [turret.update() for turret in turret_group]
            [text.update() for text in fading_text_group]
            [text.update(obstacle_rects) for text in text_group]

    def draw_groups(self):
        day_night_cycle.draw()

        obstacle_rects = render_chunks()

        [slime.kill()    for slime in slime_group]
        player.draw()
        if player.equipped_item:
            player.equipped_item.draw()
        [collectible.draw() for collectible in collectible_group]
        [bullet.draw() for bullet in bullet_group]
        [turret.draw() for turret in turret_group]
        [text.draw() for text in text_group]
        [text.draw() for text in fading_text_group]
        self.draw_hit_boxes(obstacle_rects)


    # def spawn_slime(self):
    #     current_time = pygame.time.get_ticks()
    #     if current_time - self.start_time > 30000:
    #         rand_multiplier = random.choice([-1, 1])
    #         rand_x = random.randint(0, 3072) * rand_multiplier
    #         rand_y = -random.randint(100, 500)
    #         slime = Slime(player.rect.x + rand_x + true_scroll[0], player.rect.y + rand_y + true_scroll[1])
    #         slime_group.add(slime)
    #         self.start_time = current_time


    def game_loop(self):
        while self.running:
            if not settings.isGamePaused:
                settings.blur_strength = 0
                settings.paused_frame = None

                clock.tick(FPS)
                screen.fill(settings.bg_color)
                self.update_groups()
                self.draw_groups()
                self.update_player_animation()
                self.debug_mode()

                settings.paused_frame = screen.copy()
            else:
                if settings.paused_frame:
                    settings.blur_strength = min(settings.blur_strength + 1, 12)
                    screen_blur = blur_surf(settings.paused_frame, amnt=settings.blur_strength)
                    screen.blit(screen_blur, (0, 0))
            self.event_handler()
            self.cursor()
            pygame.display.update()
        pygame.quit()
