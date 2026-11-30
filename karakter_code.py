
import pygame
import os
import math
from PIL import Image, ImageSequence

# PENGATURAN
LAJU_JALAN = 180
LAJU_DASH = 600
LAMA_DASH = 0.15
JEDA_DASH = 0.8

LAMA_SERANG = 0.25
JEDA_SERANG = 0.4
JANGKAUAN_SERANG = 30
RADIUS_SERANG = 45

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# MEMUAT ANIMASI ATTACK
def muat_animasi_serang():

    path = os.path.join(BASE_DIR, "attack.gif")

    if not os.path.exists(path):
        return []

    gif = Image.open(path)
    frames = []

    for frame in ImageSequence.Iterator(gif):

        frame = frame.convert("RGBA")

        gambar = pygame.image.frombytes(
            frame.tobytes(), frame.size, "RGBA"
        ).convert_alpha()

        tinggi = 64
        lebar = round(gambar.get_width() * tinggi / gambar.get_height())

        gambar = pygame.transform.scale(gambar, (lebar, tinggi))
        frames.append(gambar)

    return frames


# CLASS PEMAIN
class Pemain:

    def __init__(self, x, y):

        self.x = float(x)
        self.y = float(y)

        self.hitbox = pygame.Rect(x, y, 28, 28)
        self.hitbox.center = (x, y)

        self.hp = 100
        self.max_hp = 100
        self.damage = 40
        self.bonus_damage = 0

        self.mati = False

        # ARAH HADAP
        self.hadap_x = 0
        self.hadap_y = 1

        # DASH
        self.sisa_dash = 0
        self.jeda_dash = 0
        self.dash_x = 0
        self.dash_y = 0

        # ATTACK
        self.sisa_serang = 0
        self.jeda_serang = 0
        self.animasi_serang = muat_animasi_serang()
        self.lama_animasi = len(self.animasi_serang) * 0.08

        if self.lama_animasi == 0:
            self.lama_animasi = LAMA_SERANG

        self.titik_mouse = None
        self.titik_serang = None

        self.serang_x = 0
        self.serang_y = 1

        # STATUS
        self.state = "diam"
        self.waktu_lalu = pygame.time.get_ticks()

        # DAMAGE DARI MUSUH
        self.sisa_kebal = 0
        self.sisa_kena_hit = 0

    @property
    def rect(self):
        return self.hitbox

    # MENERIMA DAMAGE
    def terima_damage(self, jumlah):

        if self.mati or self.sisa_kebal > 0 or self.sisa_dash > 0:
            return

        self.hp -= jumlah
        self.sisa_kebal = 0.5
        self.sisa_kena_hit = 0.3

        if self.hp <= 0:
            self.hp = 0
            self.mati = True

    # MENAMBAH HP
    def tambah_max_hp(self, jumlah):

        self.max_hp += jumlah
        self.hp += jumlah

    # MENAMBAH DAMAGE
    def tambah_buff(self, jumlah):

        self.bonus_damage += jumlah

    # BERGERAK TANPA MENEMBUS DINDING
    def geser(self, dx, dy, dungeon):

        coba = self.hitbox.copy()
        coba.center = (round(self.x + dx), round(self.y))

        if dungeon.bisa_jalan(coba):
            self.x += dx

        coba = self.hitbox.copy()
        coba.center = (round(self.x), round(self.y + dy))

        if dungeon.bisa_jalan(coba):
            self.y += dy

        self.hitbox.center = (round(self.x), round(self.y))

    # UPDATE PEMAIN
    def update(self, dungeon):

        sekarang = pygame.time.get_ticks()
        dt = min((sekarang - self.waktu_lalu) / 1000, 0.05)
        self.waktu_lalu = sekarang

        self.jeda_dash = max(0, self.jeda_dash - dt)
        self.jeda_serang = max(0, self.jeda_serang - dt)
        self.sisa_serang = max(0, self.sisa_serang - dt)
        self.sisa_kebal = max(0, self.sisa_kebal - dt)
        self.sisa_kena_hit = max(0, self.sisa_kena_hit - dt)

        if self.mati:
            self.state = "mati"
            return

        keys = pygame.key.get_pressed()

        # INPUT GERAK
        arah_x = keys[pygame.K_d] or keys[pygame.K_RIGHT]
        arah_kiri = keys[pygame.K_a] or keys[pygame.K_LEFT]
        arah_y = keys[pygame.K_s] or keys[pygame.K_DOWN]
        arah_atas = keys[pygame.K_w] or keys[pygame.K_UP]

        dx = int(arah_x) - int(arah_kiri)
        dy = int(arah_y) - int(arah_atas)

        # GERAK DIAGONAL
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        if dx != 0 or dy != 0:
            self.hadap_x = dx
            self.hadap_y = dy

        # DASH
        tombol_dash = (
            keys[pygame.K_LSHIFT]
            or keys[pygame.K_RSHIFT]
            or keys[pygame.K_SPACE]
        )

        if tombol_dash and self.jeda_dash <= 0 and self.sisa_dash <= 0:
            self.sisa_dash = LAMA_DASH
            self.jeda_dash = JEDA_DASH
            self.dash_x = self.hadap_x
            self.dash_y = self.hadap_y

        # GERAK
        if self.sisa_dash > 0:

            self.sisa_dash = max(0, self.sisa_dash - dt)

            self.geser(
                self.dash_x * LAJU_DASH * dt,
                self.dash_y * LAJU_DASH * dt,
                dungeon
            )

        elif self.sisa_serang <= 0:

            self.geser(
                dx * LAJU_JALAN * dt,
                dy * LAJU_JALAN * dt,
                dungeon
            )

        # STATUS PEMAIN
        if self.mati:
            self.state = "mati"
        elif self.sisa_kena_hit > 0:
            self.state = "kena_hit"
        elif self.sisa_dash > 0:
            self.state = "dash"
        elif self.sisa_serang > 0:
            self.state = "serang"
        elif dx != 0 or dy != 0:
            self.state = "jalan"
        else:
            self.state = "diam"

    # MEMERIKSA TOMBOL SERANG
    def serang(self, daftar_musuh):

        if self.mati or self.sisa_dash > 0:
            return

        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()

        if (keys[pygame.K_j] or mouse[0]) and self.jeda_serang <= 0:
            self.attack(daftar_musuh)

    # MELAKUKAN SERANGAN
    def attack(self, daftar_musuh):

        self.sisa_serang = self.lama_animasi
        self.jeda_serang = max(JEDA_SERANG, self.lama_animasi)

        # ARAH SERANGAN
        self.serang_x = self.hadap_x
        self.serang_y = self.hadap_y

        if self.titik_mouse is not None:

            dx = self.titik_mouse[0] - self.hitbox.centerx
            dy = self.titik_mouse[1] - self.hitbox.centery

            jarak = math.hypot(dx, dy)

            if jarak > 0:
                self.serang_x = dx / jarak
                self.serang_y = dy / jarak

        # TITIK SERANGAN
        self.titik_serang = (
            self.hitbox.centerx + self.serang_x * JANGKAUAN_SERANG,
            self.hitbox.centery + self.serang_y * JANGKAUAN_SERANG
        )

        # MEMBERIKAN DAMAGE KE MUSUH
        total_damage = self.damage + self.bonus_damage

        for musuh in daftar_musuh:

            jarak = math.hypot(
                musuh.hitbox.centerx - self.titik_serang[0],
                musuh.hitbox.centery - self.titik_serang[1]
            )

            if jarak <= RADIUS_SERANG + musuh.hitbox.w / 2:

                musuh.terima_damage(
                    total_damage,
                    self.hitbox.centerx,
                    self.hitbox.centery
                )

    # MENGGAMBAR PEMAIN
    def draw(self, layar):

        if self.sisa_kebal > 0 and int(self.sisa_kebal * 20) % 2 == 0:
            return

        warna = (240, 220, 80)

        if self.state == "dash":
            warna = (120, 220, 255)
        elif self.state == "serang":
            warna = (255, 255, 255)
        elif self.state == "kena_hit":
            warna = (255, 70, 70)
        elif self.state == "mati":
            warna = (90, 90, 90)

        pygame.draw.rect(layar, warna, self.hitbox)

        # GAMBAR ANIMASI SERANG
        if self.sisa_serang > 0 and self.titik_serang:

            if self.animasi_serang:

                sudah = self.lama_animasi - self.sisa_serang
                nomor = min(
                    int(sudah / 0.08),
                    len(self.animasi_serang) - 1
                )

                gambar = self.animasi_serang[nomor]

                layar.blit(
                    gambar,
                    gambar.get_rect(center=self.titik_serang)
                )

            else:
                pygame.draw.circle(
                    layar,
                    (255, 255, 255),
                    (round(self.titik_serang[0]), round(self.titik_serang[1])),
                    RADIUS_SERANG,
                    2
                )
