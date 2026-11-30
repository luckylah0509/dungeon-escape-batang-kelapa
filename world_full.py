import os
import sys
import math
import pygame
from pygame.locals import *

pygame.init()

screen = pygame.display.set_mode((1280, 720))
S_WIDTH, S_HEIGHT = screen.get_size()
pygame.display.set_caption("Batang kelapa88")

clock = pygame.time.Clock()
FPS = 30

# Folder aset (relatif, tanpa BASE_DIR)
ASSET_DIR = "assets"
MAP_DIR = os.path.join(ASSET_DIR, "maps")
TORCH_DIR = os.path.join(ASSET_DIR, "torch")


# DATA AREA MAP
class DataArea:
    NAMA = ""
    FILE_MAP = ""
    WALKABLE_AREAS = []
    OBSTACLES = []
    TORCHES = []
    ROOM_VIEWS = {}

    TORCH_FILE = ""
    TORCH_FRAME_W, TORCH_FRAME_H = 16, 16
    TORCH_CROP = None
    TORCH_SCALE = 1.0
    TORCH_CLEAR_W, TORCH_CLEAR_H = 26, 36
    TORCH_CLEAR_OX, TORCH_CLEAR_OY = 0, 0
    TORCH_DRAW_OX, TORCH_DRAW_OY = 0, 0
    TORCH_FRAME_MS = 120


# MAP 1
class DataMap1(DataArea):
    NAMA = "Shadowfang Citadel"
    FILE_MAP = "dungeon_map.png"

    # Area lantai yang boleh dilewati (ruangan + lorong)
    WALKABLE_AREAS = [
        pygame.Rect(95, 98, 435, 430),
        pygame.Rect(520, 242, 205, 92),
        pygame.Rect(718, 98, 532, 430),
        pygame.Rect(960, 520, 100, 210),
        pygame.Rect(718, 720, 532, 432),
        pygame.Rect(1245, 912, 200, 96),
        pygame.Rect(1440, 672, 628, 528),
    ]

    # Rintangan: tong, peti, rak, bangku, kuali, lubang, papan
    OBSTACLES = [
        # Ruang 1
        pygame.Rect(100, 470, 42, 56),
        pygame.Rect(432, 462, 48, 64),
        pygame.Rect(480, 48, 48, 94),
        pygame.Rect(432, 150, 42, 40),
        pygame.Rect(96, 95, 96, 40),
        # Ruang 2
        pygame.Rect(722, 470, 98, 56),
        pygame.Rect(1200, 432, 48, 48),
        pygame.Rect(1200, 48, 48, 94),
        pygame.Rect(816, 262, 48, 26),
        pygame.Rect(722, 95, 46, 40),
        pygame.Rect(1152, 95, 48, 40),
        # Ruang 3
        pygame.Rect(720, 672, 48, 94),
        pygame.Rect(780, 702, 48, 64),
        pygame.Rect(1152, 715, 98, 48),
        pygame.Rect(768, 1126, 96, 26),
        pygame.Rect(1203, 1095, 44, 56),
        pygame.Rect(815, 932, 50, 30),
        # Ruang 4
        pygame.Rect(1440, 625, 48, 94),
        pygame.Rect(2016, 625, 48, 94),
        pygame.Rect(1443, 1142, 44, 56),
        pygame.Rect(1490, 1152, 46, 46),
        pygame.Rect(1968, 1152, 48, 46),
        pygame.Rect(2020, 1142, 44, 56),
        pygame.Rect(1680, 932, 50, 30),
    ]

    TORCHES = [
        (204, 48, -48), (396, 48, -48),
        (828, 48, -48), (1116, 48, -48),
        (828, 672, 48), (1116, 672, 48),
        (1548, 624, -48), (1692, 624, -48),
        (1836, 624, -48), (1980, 624, -48),
    ]
    TORCH_FILE = "torch_frames.png"
    TORCH_FRAME_W, TORCH_FRAME_H = 48, 66
    TORCH_CLEAR_W, TORCH_CLEAR_H = 48, 57
    TORCH_CLEAR_OX, TORCH_CLEAR_OY = 12, 15
    TORCH_DRAW_OX, TORCH_DRAW_OY = 12, 15
    TORCH_FRAME_MS = 100

    # Area tampilan kamera tiap ruangan (termasuk tembok)
    ROOM_VIEWS = {
        1: pygame.Rect(82, 38, 460, 548),
        2: pygame.Rect(708, 38, 554, 548),
        3: pygame.Rect(708, 660, 554, 552),
        4: pygame.Rect(1426, 614, 652, 646),
    }


# MAP 2
class DataMap2(DataArea):
    NAMA = "Abyssal Depths"
    FILE_MAP = "dungeon_map_2.png"

    WALKABLE_AREAS = [
        pygame.Rect(95, 92, 525, 228),
        pygame.Rect(298, 318, 95, 280),
        pygame.Rect(393, 548, 90, 50),
        pygame.Rect(480, 428, 325, 270),
        pygame.Rect(800, 548, 120, 50),
        pygame.Rect(918, 408, 367, 290),
        pygame.Rect(1056, 296, 70, 114),
        pygame.Rect(895, 92, 390, 206),
    ]

    OBSTACLES = [
        # Ruang 1
        pygame.Rect(95, 90, 52, 18),
        pygame.Rect(320, 60, 30, 52),
        pygame.Rect(484, 88, 26, 22),
        pygame.Rect(592, 60, 28, 52),
        pygame.Rect(292, 115, 24, 20),
        pygame.Rect(537, 170, 40, 20),
        pygame.Rect(95, 285, 24, 31),
        pygame.Rect(292, 283, 28, 33),
        pygame.Rect(484, 285, 24, 31),
        pygame.Rect(513, 285, 26, 31),
        # Ruang 2
        pygame.Rect(482, 405, 30, 52),
        pygame.Rect(517, 420, 30, 36),
        pygame.Rect(748, 428, 52, 28),
        pygame.Rect(540, 550, 32, 22),
        pygame.Rect(513, 652, 58, 18),
        pygame.Rect(776, 642, 25, 32),
        # Ruang 3
        pygame.Rect(918, 382, 30, 54),
        pygame.Rect(1256, 382, 30, 54),
        pygame.Rect(1055, 550, 36, 22),
        pygame.Rect(918, 666, 25, 32),
        pygame.Rect(945, 672, 26, 25),
        pygame.Rect(1258, 666, 25, 32),
        pygame.Rect(1230, 672, 27, 25),
        # Ruang 4
        pygame.Rect(902, 88, 26, 22),
        pygame.Rect(1230, 88, 27, 22),
        pygame.Rect(1256, 60, 28, 52),
        pygame.Rect(902, 262, 25, 31),
        pygame.Rect(931, 270, 26, 23),
    ]

    TORCHES = [
        (162, 60, 47),
        (533, 61, -69),
        (957, 61, 210),
        (1197, 63, -207),
        (967, 386, 179),
        (1227, 387, -92),
        (727, 407, -148),
        (545, 409, 92),
    ]
    TORCH_FILE = "torch_frames_2.png"
    TORCH_FRAME_W, TORCH_FRAME_H = 16, 16
    TORCH_SCALE = 1.5
    TORCH_CLEAR_W, TORCH_CLEAR_H = 26, 36
    TORCH_CLEAR_OX, TORCH_CLEAR_OY = 5, 6
    TORCH_DRAW_OX, TORCH_DRAW_OY = 4, 0
    TORCH_FRAME_MS = 120

    ROOM_VIEWS = {
        1: pygame.Rect(75, 38, 565, 316),
        2: pygame.Rect(465, 388, 355, 345),
        3: pygame.Rect(900, 366, 405, 367),
        4: pygame.Rect(880, 38, 425, 292),
    }


# MAP 3
class DataMap3(DataArea):
    NAMA = "Eternal Ruins"
    FILE_MAP = "dungeon_map_3.png"

    WALKABLE_AREAS = [
        pygame.Rect(163, 112, 400, 158),
        pygame.Rect(333, 262, 45, 245),
        pygame.Rect(163, 500, 412, 152),
        pygame.Rect(575, 520, 125, 58),
        pygame.Rect(711, 468, 389, 187),
        pygame.Rect(905, 320, 50, 150),
        pygame.Rect(775, 157, 325, 163),
    ]

    OBSTACLES = [
        # Ruang 1
        pygame.Rect(442, 100, 45, 31),
        pygame.Rect(515, 104, 22, 30),
        pygame.Rect(538, 104, 22, 30),
        pygame.Rect(539, 201, 22, 28),
        pygame.Rect(455, 236, 56, 32),
        pygame.Rect(166, 108, 72, 40),
        pygame.Rect(163, 200, 66, 70),
        # Ruang 3
        pygame.Rect(447, 494, 24, 22),
        pygame.Rect(516, 468, 24, 44),
        pygame.Rect(551, 498, 22, 32),
        pygame.Rect(162, 535, 24, 45),
        pygame.Rect(165, 622, 25, 28),
        pygame.Rect(198, 626, 28, 24),
        pygame.Rect(243, 634, 20, 16),
        pygame.Rect(526, 614, 24, 34),
        pygame.Rect(550, 612, 24, 36),
        # Ruang 4
        pygame.Rect(713, 462, 26, 28),
        pygame.Rect(741, 452, 26, 30),
        pygame.Rect(778, 455, 26, 28),
        pygame.Rect(1078, 528, 22, 34),
        pygame.Rect(1020, 600, 75, 45),
        pygame.Rect(758, 617, 50, 36),
        pygame.Rect(715, 622, 22, 26),
        # Ruang 2
        pygame.Rect(991, 142, 26, 28),
        pygame.Rect(1044, 138, 30, 32),
        pygame.Rect(1062, 288, 28, 28),
    ]

    TORCHES = [
        (228, 56, 34),
        (398, 56, -34),
        (402, 437, 21),
        (983, 92, -49),
        (981, 407, -24),
    ]
    TORCH_FILE = "torch_frames_3.png"
    TORCH_FRAME_W, TORCH_FRAME_H = 48, 66
    TORCH_CROP = (12, 5, 27, 42)
    TORCH_SCALE = 0.59
    TORCH_CLEAR_W, TORCH_CLEAR_H = 26, 36
    TORCH_CLEAR_OX, TORCH_CLEAR_OY = -1, 11
    TORCH_DRAW_OX, TORCH_DRAW_OY = -6, 0
    TORCH_FRAME_MS = 120

    ROOM_VIEWS = {
        1: pygame.Rect(147, 45, 432, 240),
        2: pygame.Rect(759, 75, 357, 260),
        3: pygame.Rect(147, 422, 444, 247),
        4: pygame.Rect(695, 386, 421, 287),
    }


# MAP 4: ruangan bos
class Datamap4(DataArea):
    NAMA = "Final bos"
    FILE_MAP = "ruangan_bos.png"

    WALKABLE_AREAS = [
        # Ruang batu (pintu masuk)
        pygame.Rect(48, 280, 160, 160),
        # Lorong rumput
        pygame.Rect(208, 314, 500, 92),
        # Arena boss
        pygame.Rect(820, 90, 240, 70),
        pygame.Rect(770, 160, 340, 60),
        pygame.Rect(715, 220, 480, 260),
        pygame.Rect(1190, 280, 48, 130),
        pygame.Rect(705, 480, 490, 60),
        pygame.Rect(740, 540, 440, 50),
        pygame.Rect(800, 590, 260, 25),
    ]

    # Rintangan: 5 pilar di arena
    OBSTACLES = [
        pygame.Rect(838, 154, 28, 63),
        pygame.Rect(1046, 154, 28, 63),
        pygame.Rect(1150, 308, 28, 64),
        pygame.Rect(838, 460, 28, 64),
        pygame.Rect(1046, 460, 28, 64),
    ]

    TORCHES = [
        (83, 244, 0),
        (180, 244, 0),
    ]
    TORCH_FILE = "torch_frames_4.png"
    TORCH_FRAME_W, TORCH_FRAME_H = 48, 66
    TORCH_CROP = (12, 5, 27, 42)
    TORCH_SCALE = 0.59
    TORCH_CLEAR_W, TORCH_CLEAR_H = 26, 36
    TORCH_CLEAR_OX, TORCH_CLEAR_OY = -1, 11
    TORCH_DRAW_OX, TORCH_DRAW_OY = -6, 0
    TORCH_FRAME_MS = 120

    ROOM_VIEWS = {
        1: pygame.Rect(20, 230, 240, 265),
        2: pygame.Rect(200, 260, 520, 200),
        3: pygame.Rect(690, 60, 580, 580),
        4: pygame.Rect(690, 60, 580, 580),   # sama dengan 3, supaya tombol 4 tidak error
    }


# Daftar map
DAFTAR_MAP = {
    1: DataMap1,
    2: DataMap2,
    3: DataMap3,
    4: Datamap4,
}
MAP_AWAL = 1


# KELAS PETA DUNGEON
class PetaDungeon:

    def __init__(self, data):
        self.data = data
        self.image = pygame.image.load(
            os.path.join(MAP_DIR, data.FILE_MAP)).convert()
        self.width, self.height = self.image.get_size()

        self.torch_frame = []
        fw, fh = data.TORCH_FRAME_W, data.TORCH_FRAME_H
        cx, cy, cw, ch = data.TORCH_CROP or (0, 0, fw, fh)
        try:
            sheet = pygame.image.load(
                os.path.join(TORCH_DIR, data.TORCH_FILE)).convert_alpha()
            for i in range(sheet.get_width() // fw):
                frame = sheet.subsurface((i * fw, 0, fw, fh)).copy()
                frame = frame.subsurface((cx, cy, cw, ch)).copy()
                if data.TORCH_SCALE != 1.0:
                    frame = pygame.transform.scale(
                        frame, (round(cw * data.TORCH_SCALE),
                                round(ch * data.TORCH_SCALE)))
                self.torch_frame.append(frame)
        except (pygame.error, FileNotFoundError):
            print(data.TORCH_FILE, "tidak ditemukan, obor tidak dianimasikan")

        if 0 < len(self.torch_frame) < 2:
            print(data.TORCH_FILE, "hanya berisi 1 frame, cek TORCH_FRAME_W")

        # Cahaya api dengan beberapa ukuran, dipilih bergantian agar berkedip
        self.glows = [self._buat_glow(r) for r in (26, 30, 34, 38, 34, 30)]

        if self.torch_frame:
            self._hapus_obor_statis()

    def _buat_glow(self, radius):
        surf = pygame.Surface((radius * 2, radius * 2))
        for r in range(radius, 0, -2):
            k = (1 - r / radius) ** 2
            warna = (int(130 * k), int(65 * k), int(10 * k))
            pygame.draw.circle(surf, warna, (radius, radius), r)
        return surf

    def _hapus_obor_statis(self):
        d = self.data
        for x, y, dx in d.TORCHES:
            area = pygame.Rect(x - d.TORCH_CLEAR_OX, y - d.TORCH_CLEAR_OY,
                               d.TORCH_CLEAR_W, d.TORCH_CLEAR_H)
            tembok = self.image.subsurface(area.move(dx, 0)).copy()
            self.image.blit(tembok, area.topleft)

    def gambar_obor(self, surface):
        if not self.torch_frame:
            return
        d = self.data
        ms = pygame.time.get_ticks()
        tick = ms // d.TORCH_FRAME_MS
        for i, (x, y, dx) in enumerate(d.TORCHES):
            frame = self.torch_frame[(tick + i * 3) % len(self.torch_frame)]
            pos = (x - d.TORCH_DRAW_OX, y - d.TORCH_DRAW_OY)
            surface.blit(frame, pos)

            # Cahaya berkedip di sekitar api (tiap obor fasenya beda)
            kedip = (math.sin(ms / 80 + i * 1.7) + math.sin(ms / 130 + i)) / 4 + 0.5
            glow = self.glows[int(kedip * (len(self.glows) - 1))]
            cx = pos[0] + frame.get_width() // 2
            cy = pos[1] + frame.get_height() // 3
            surface.blit(glow, glow.get_rect(center=(cx, cy)),
                         special_flags=BLEND_RGB_ADD)

    def gambar(self, surface):
        surface.blit(self.image, (0, 0))
        self.gambar_obor(surface)

    def titik_bisa_dilewati(self, x, y):
        for area in self.data.WALKABLE_AREAS:
            if area.collidepoint(x, y):
                return True
        return False

    def bisa_jalan(self, rect):
        points = [
            rect.topleft, rect.topright,
            rect.bottomleft, rect.bottomright,
            rect.midtop, rect.midbottom,
            rect.midleft, rect.midright,
        ]
        for x, y in points:
            px = min(x, rect.right - 1)
            py = min(y, rect.bottom - 1)
            if not self.titik_bisa_dilewati(px, py):
                return False

        if rect.collidelist(self.data.OBSTACLES) != -1:
            return False

        return True

    def gambar_debug(self, surface):
        for area in self.data.WALKABLE_AREAS:
            pygame.draw.rect(surface, (0, 255, 0), area, 2)
        for obs in self.data.OBSTACLES:
            pygame.draw.rect(surface, (255, 0, 0), obs, 2)


# KELAS KAMERA
class Kamera:

    def __init__(self, map_w, map_h, room_views, start_room):
        self.map_rect = pygame.Rect(0, 0, map_w, map_h)
        self.room_views = room_views
        r = room_views[start_room]
        self.view = [float(r.x), float(r.y), float(r.w), float(r.h)]

    def tentukan_target(self, room_id):
        return self.room_views[room_id].clip(self.map_rect)

    def perbarui(self, room_id, snap=False):
        t = self.tentukan_target(room_id)
        for i, v in enumerate((t.x, t.y, t.w, t.h)):
            if snap:
                self.view[i] = v
            else:
                self.view[i] += (v - self.view[i]) * 0.12
                if abs(v - self.view[i]) < 0.5:
                    self.view[i] = v

    def ambil_rect(self):
        x, y, w, h = self.view
        r = pygame.Rect(round(x), round(y), max(1, round(w)), max(1, round(h)))
        return r.clip(self.map_rect)


# KELAS PERMAINAN
class Permainan:

    def __init__(self):
        self.running = True
        self.font = pygame.font.Font(None, 28)
        self.font_tombol = pygame.font.Font(None, 26)

        self.cache_dungeon = {}

        self.muat_map(MAP_AWAL)

    def muat_map(self, nomor):
        if nomor not in DAFTAR_MAP:
            return
        self.nomor_map = nomor
        self.data = DAFTAR_MAP[nomor]

        if nomor not in self.cache_dungeon:
            self.cache_dungeon[nomor] = PetaDungeon(self.data)
        self.dungeon = self.cache_dungeon[nomor]

        self.world = pygame.Surface((self.dungeon.width, self.dungeon.height))
        self.ruangan = 1
        self.camera = Kamera(self.dungeon.width, self.dungeon.height,
                             self.data.ROOM_VIEWS, self.ruangan)
        self.camera.perbarui(self.ruangan, snap=True)

    def gambar_info(self):
        teks = "%s | Ruang %d" % (self.data.NAMA, self.ruangan)
        label = self.font.render(teks, True, (255, 255, 255), (0, 0, 0))
        screen.blit(label, (8, 8))

    def jalankan(self):
        while self.running:
            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == QUIT:
                    self.running = False

                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        self.running = False

                    # F1-F4 untuk berpindah antar-map
                    tombol_map = {
                        K_F1: 1,
                        K_F2: 2,
                        K_F3: 3,
                        K_F4: 4
                    }
                    if event.key in tombol_map:
                        self.muat_map(tombol_map[event.key])

                    # Tombol 1-4 tetap digunakan untuk berpindah ruangan
                    if event.key in (K_1, K_2, K_3, K_4):
                        nomor = event.key - K_0
                        if nomor in self.data.ROOM_VIEWS:
                            self.ruangan = nomor
            self.dungeon.gambar(self.world)

            self.camera.perbarui(self.ruangan)
            view = self.camera.ambil_rect()

            bagian = self.world.subsurface(view)
            screen.fill((0, 0, 0))
            scale = min(S_WIDTH / view.w, S_HEIGHT / view.h)
            size = (int(view.w * scale), int(view.h * scale))
            scaled = pygame.transform.scale(bagian, size)
            screen.blit(scaled, ((S_WIDTH - size[0]) // 2,
                                 (S_HEIGHT - size[1]) // 2))

            self.gambar_info()
            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    try:
        game = Permainan()
        game.jalankan()
    except SystemExit:
        pass
