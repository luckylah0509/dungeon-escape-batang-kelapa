#  HIJAU  = Ramuan  (pakai dengan tombol 1)
#  MERAH  = Kristal (pakai dengan tombol 2)
#  KUNING = Kunci   (muncul setelah teka-teki selesai, pakai dengan E)
import random
import pygame

PELUANG_JATUH = 0.7      
PELUANG_RAMUAN = 0.75     
WARNA = {'ramuan': (70, 230, 110), 'kristal': (255, 70, 60), 'kunci': (255, 215, 0)}


class Barang:
    def __init__(self, x, y, jenis):
        self.x = x
        self.y = y
        self.jenis = jenis                      
        self.kotak = pygame.Rect(x - 8, y - 8, 16, 16)

    def kena(self, pemain):
        return self.kotak.colliderect(pemain.hitbox)

    def draw(self, layar):
        pygame.draw.circle(layar, WARNA[self.jenis], (self.x, self.y), 7)
        pygame.draw.circle(layar, (255, 255, 255), (self.x, self.y), 2)


def mungkin_jatuh(monster):
    if random.random() > PELUANG_JATUH:
        return None
    if random.random() < PELUANG_RAMUAN:
        jenis = 'ramuan'
    else:
        jenis = 'kristal'
    x, y = monster.hitbox.center
    return Barang(x, y, jenis)
