import pygame
import config
import hud

class Trap:
    def __init__(self, x, y, width=16, height=16):
        self.rect = pygame.Rect(x, y, width, height)
        self.damage = getattr(config, 'TRAP_DAMAGE', 10)
        self.cooldown_max = getattr(config, 'TRAP_COOLDOWN', 1.0)
        self.timer = 0.0

    def update(self, dt, player):
        if self.timer > 0:
            self.timer -= dt

        if self.rect.colliderect(player.rect) and self.timer <= 0:
            player.terima_damage(self.damage)
            self.timer = self.cooldown_max

    def draw(self, screen, sprite=None):
        if sprite:
            screen.blit(sprite, self.rect)
        else:
            pygame.draw.rect(screen, (180, 40, 40), self.rect)

class ProgressManager:
    def __init__(self):
        self.rooms_cleared = 0
        self.bosses_defeated = 0
        self.boss_door_spawned = False
        
        self.dialog_active = False
        self.selected_option = 0
        self.options = ["Ya", "Tidak"]

    def on_room_cleared(self, player, world):
        self.rooms_cleared += 1

        if self.rooms_cleared % 2 == 0:
            bonus_hp = getattr(config, 'HP_BONUS_AMOUNT', 10)
            player.tambah_max_hp(bonus_hp)

        if self.rooms_cleared % 3 == 0:
            self.boss_door_spawned = True
            world.spawn_boss_door()

    def on_boss_defeated(self, player, game):
        self.bosses_defeated += 1
        self.boss_door_spawned = False
        
        bonus_dmg = getattr(config, 'DAMAGE_BUFF_AMOUNT', 3)
        player.tambah_buff(bonus_dmg)

        if self.bosses_defeated >= 3:
            game.change_state("tamat")

    def trigger_boss_dialog(self, game):
        if self.boss_door_spawned and not self.dialog_active:
            self.dialog_active = True
            self.selected_option = 0
            game.change_state("dialog")

    def handle_dialog_input(self, event, game, world):
        if not self.dialog_active:
            return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                self.selected_option = 1 - self.selected_option
            
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                self.dialog_active = False
                if self.selected_option == 0:
                    game.change_state("bermain")
                    world.enter_boss_room()
                else:
                    game.change_state("bermain")

    def draw_dialog(self, screen):
        if not self.dialog_active:
            return
        hud.gambar_dialog_bos(screen, self.selected_option, self.options)