import pygame
import config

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