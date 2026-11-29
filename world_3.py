import os
import sys
import pygame
from pygame.locals import *

pygame.init()

FULLSCREEN_MODE = False

if FULLSCREEN_MODE:
    screen = pygame.display.set_mode((0, 0), FULLSCREEN)
else:
    screen = pygame.display.set_mode((1280, 720))
S_WIDTH, S_HEIGHT = screen.get_size()

pygame.display.set_caption("Batang kelapa88")

clock = pygame.time.Clock()
FPS = 30

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# DATA AREA MAP dengan koordinat piksel asli map
# Area lantai yang boleh dilewati (ruangan + lorong)
class DataArea:
    WALKABLE_AREAS = [
        # Ruang 1
        pygame.Rect(163, 112, 400, 158),
        # Lorong ruang 1
        pygame.Rect(333, 262, 45, 245),
        # Ruang 3
        pygame.Rect(163, 500, 412, 152),
        # Penghubung ruang 3
        pygame.Rect(575, 520, 125, 58),
        # Ruang 4
        pygame.Rect(711, 468, 389, 187),
        # Lorong ruang 2
        pygame.Rect(905, 320, 50, 150),
        # Ruang 2
        pygame.Rect(775, 157, 325, 163),
    ]

    # Rintangan: tong, peti, rak, bangku, lubang, papan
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

    # (x, y, dx)
    # dx = geser ke kiri/kanan untuk menyalin tembok polos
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
    TORCH_FRAME_MS = 120

    # DATA KAMERA PER RUANGAN
    # Area tampilan kamera tiap ruangan (termasuk tembok)
    ROOM_VIEWS = {
        1: pygame.Rect(147, 45, 432, 240),
        2: pygame.Rect(759, 75, 357, 260),
        3: pygame.Rect(147, 422, 444, 247),
        4: pygame.Rect(695, 386, 421, 287),
    }

# KELAS PETA DUNGEON
class PetaDungeon:

    def __init__(self, filename):
        path = os.path.join(BASE_DIR, filename)
        self.image = pygame.image.load(path).convert()
        self.width, self.height = self.image.get_size()

        self.torch_frame = []
        fw, fh = DataArea.TORCH_FRAME_W, DataArea.TORCH_FRAME_H
        cx, cy, cw, ch = DataArea.TORCH_CROP
        try:
            sheet = pygame.image.load(
                os.path.join(BASE_DIR, DataArea.TORCH_FILE)).convert_alpha()
            for i in range(sheet.get_width() // fw):
                frame = sheet.subsurface((i * fw, 0, fw, fh)).copy()
                frame = frame.subsurface((cx, cy, cw, ch)).copy()
                if DataArea.TORCH_SCALE != 1.0:
                    frame = pygame.transform.scale(
                        frame, (round(cw * DataArea.TORCH_SCALE),
                                round(ch * DataArea.TORCH_SCALE)))
                self.torch_frame.append(frame)
        except (pygame.error, FileNotFoundError):
            print(DataArea.TORCH_FILE, "tidak ditemukan, obor tidak dianimasikan")

        if self.torch_frame:
            self._hapus_obor_statis()

    def _hapus_obor_statis(self):
        for x, y, dx in DataArea.TORCHES:
            area = pygame.Rect(x - DataArea.TORCH_CLEAR_OX, y - DataArea.TORCH_CLEAR_OY,
                               DataArea.TORCH_CLEAR_W, DataArea.TORCH_CLEAR_H)
            tembok = self.image.subsurface(area.move(dx, 0)).copy()
            self.image.blit(tembok, area.topleft)

    def gambar_obor(self, surface):
        if not self.torch_frame:
            return
        geser_x = (self.torch_frame[0].get_width() - DataArea.TORCH_CROP[2]) // 2
        tick = pygame.time.get_ticks() // DataArea.TORCH_FRAME_MS
        for i, (x, y, dx) in enumerate(DataArea.TORCHES):
            frame = self.torch_frame[(tick + i * 3) % len(self.torch_frame)]
            surface.blit(frame, (x - geser_x, y))

    def gambar(self, surface):
        surface.blit(self.image, (0, 0))
        self.gambar_obor(surface)

    def gambar_debug(self, surface):
        for area in DataArea.WALKABLE_AREAS:
            pygame.draw.rect(surface, (0, 255, 0), area, 2)
        for obs in DataArea.OBSTACLES:
            pygame.draw.rect(surface, (255, 0, 0), obs, 2)

# KELAS KAMERA
class Kamera:

    def __init__(self, map_w, map_h, start_room):
        self.map_rect = pygame.Rect(0, 0, map_w, map_h)
        r = DataArea.ROOM_VIEWS[start_room]
        self.view = [float(r.x), float(r.y), float(r.w), float(r.h)]

    def tentukan_target(self, room_id):
        return DataArea.ROOM_VIEWS[room_id].clip(self.map_rect)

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
        self.dungeon = PetaDungeon("dungeon_map_3.png")
        self.running = True

        self.world = pygame.Surface((self.dungeon.width, self.dungeon.height))

        self.ruangan = 1
        self.camera = Kamera(self.dungeon.width, self.dungeon.height, self.ruangan)
        self.camera.perbarui(self.ruangan, snap=True)

    def jalankan(self):
        while self.running:
            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == QUIT:
                    print("Keluar: jendela ditutup (event QUIT)")
                    self.running = False
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        print("Keluar: tombol ESC ditekan")
                        self.running = False
                    if event.key in (K_1, K_2, K_3, K_4):
                        self.ruangan = event.key - K_0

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

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    import traceback
    try:
        game = Permainan()
        game.jalankan()
    except SystemExit:
        pass
    except Exception:
        pesan = traceback.format_exc()
        print(pesan)
        with open(os.path.join(BASE_DIR, "error.txt"), "w") as f:
            f.write(pesan)
        pygame.quit()
        input("Terjadi error (tersimpan di error.txt). Tekan Enter untuk menutup...")