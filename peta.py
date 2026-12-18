#  Tekan F9 di dalam game untuk melihat kotak lantai (hijau) dan rintangan (merah).
import os
import sys
import pygame

FOLDER = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


MAP_1 = {
    "nama": "Shadowfang Citadel",
    "gambar": "map1.png",          # dari folder assets/maps
    "skala": 1,                     # gambar map1.png (2208 x 1344) dipakai ukuran aslinya

    # lantai yang boleh diinjak (ruangan + lorong)
    "lantai": [
        pygame.Rect(95, 98, 435, 430),
        pygame.Rect(520, 242, 205, 92),
        pygame.Rect(718, 98, 532, 430),
        pygame.Rect(960, 520, 100, 210),
        pygame.Rect(718, 720, 532, 432),
        pygame.Rect(1245, 912, 200, 96),
        pygame.Rect(1440, 672, 628, 528),
    ],

    # rintangan (tong, peti, meja, pilar, ...)
    "rintangan": [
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
        # pygame.Rect(815, 932, 50, 30),
        # Ruang 4
        pygame.Rect(1440, 625, 48, 94),
        pygame.Rect(2016, 625, 48, 94),
        pygame.Rect(1443, 1142, 44, 56),
        pygame.Rect(1490, 1152, 46, 46),
        pygame.Rect(1968, 1152, 48, 46),
        pygame.Rect(2020, 1142, 44, 56),
        # pygame.Rect(1680, 932, 50, 30),
    ],

    # kotak kamera tiap ruangan (nomor ruangan: kotak)
    "ruangan": {
        1: pygame.Rect(82, 38, 460, 548),
        2: pygame.Rect(708, 38, 554, 548),
        3: pygame.Rect(708, 660, 554, 552),
        4: pygame.Rect(1426, 614, 652, 646),
    },

    # pintu tiap ruangan ujung (yang terkunci dipilih acak saat main)
    "pintu": {
        1: pygame.Rect(530, 242, 16, 92),
        4: pygame.Rect(1424, 912, 16, 96),
    },
}

MAP_2 = {
    "nama": "Abyssal Depths",
    "gambar": "map2.png",          # dari folder assets/maps
    "skala": 1.5,                 

    # lantai yang boleh diinjak (ruangan + lorong)
    "lantai": [
        pygame.Rect(248, 150, 596, 252),   # Ruang 1 (kiri atas)
        pygame.Rect(500, 402, 66, 348),   # Lorong ruang 1 ke ruang 2
        pygame.Rect(243, 750, 624, 225),   # Ruang 2 (kiri bawah)
        pygame.Rect(860, 784, 210, 75),   # Lorong ruang 2 ke ruang 3
        pygame.Rect(1065, 705, 585, 274),   # Ruang 3 (kanan bawah)
        pygame.Rect(1354, 480, 78, 225),   # Lorong ruang 3 ke ruang 4
        pygame.Rect(1160, 240, 490, 240),   # Ruang 4 (kanan atas)
    ],

    # rintangan (tong, peti, meja, pilar, ...)
    "rintangan": [
        pygame.Rect(664, 150, 68, 45),   # Meja ruang 1
        pygame.Rect(777, 150, 66, 45),   # Tong ruang 1
        pygame.Rect(682, 356, 82, 38),   # Bangku ruang 1
        pygame.Rect(810, 300, 33, 93),   # Tong ruang 1
        pygame.Rect(244, 936, 90, 39),   # Peti ruang 2
        pygame.Rect(788, 930, 80, 45),   # Tong ruang 2
        pygame.Rect(1140, 930, 68, 50),   # Bangku ruang 3
        pygame.Rect(1522, 915, 128, 64),   # Batu ruang 3
        pygame.Rect(1485, 210, 128, 45),   # Peti ruang 4
    ],

    # kotak kamera tiap ruangan (nomor ruangan: kotak)
    "ruangan": {
        1: pygame.Rect(210, 57, 668, 382),
        2: pygame.Rect(210, 622, 686, 390),
        3: pygame.Rect(1035, 570, 650, 447),
        4: pygame.Rect(1128, 102, 556, 408),
    },

    # pintu tiap ruangan ujung (yang terkunci dipilih acak saat main)
    "pintu": {
        1: pygame.Rect(500, 404, 66, 16),
        4: pygame.Rect(1354, 482, 78, 16),
    },
}

MAP_3 = {
    "nama": "Eternal Ruins",
    "gambar": "map3.jpg",          # dari folder assets/maps
    "skala": 0.6,                 # gambar dikecilkan jadi 0,6 kali

    # lantai yang boleh diinjak (ruangan + lorong)
    "lantai": [
        pygame.Rect(103, 99, 593, 258),   # Ruang 1 (kiri atas)
        pygame.Rect(333, 357, 108, 312),   # Lorong turun dari ruang 1
        pygame.Rect(441, 606, 102, 63),   # Sambungan lorong ke ruang 2
        pygame.Rect(541, 489, 362, 294),   # Ruang 2 (tengah)
        pygame.Rect(903, 606, 129, 63),   # Sambungan ruang 2 ke ruang 3
        pygame.Rect(1030, 465, 413, 315),   # Ruang 3 (kanan bawah)
        pygame.Rect(1182, 331, 81, 135),   # Lorong ruang 3 ke ruang 4
        pygame.Rect(1009, 99, 434, 232),   # Ruang 4 (kanan atas)
    ],

    # rintangan (tong, peti, meja, pilar, ...)
    "rintangan": [
        # pygame.Rect(606, 621, 36, 18),   # Lubang ruang 2
        # pygame.Rect(1185, 618, 39, 19),   # Lubang ruang 3
        pygame.Rect(603, 192, 42, 21),   # Bangku ruang 1
        pygame.Rect(576, 733, 66, 21),   # Bangku ruang 2
        pygame.Rect(871, 723, 27, 33),   # Tong ruang 2
    ],

    # kotak kamera tiap ruangan (nomor ruangan: kotak)
    "ruangan": {
        1: pygame.Rect(84, 42, 630, 354),
        2: pygame.Rect(318, 432, 606, 396),
        3: pygame.Rect(1011, 408, 453, 414),
        4: pygame.Rect(990, 42, 474, 327),
    },

    # pintu tiap ruangan ujung (yang terkunci dipilih acak saat main)
    "pintu": {
        1: pygame.Rect(333, 359, 108, 14),
        4: pygame.Rect(1182, 333, 81, 14),
    },
}

MAP_BOS = {
    "nama": "Final bos",
    "gambar": "arena.png",          # dari folder assets/maps
    "skala": 2,                 # gambar dibesarkan 2 kali

    # lantai yang boleh diinjak (ruangan + lorong)
    "lantai": [
        # Ruang batu (pintu masuk)
        pygame.Rect(64, 350, 160, 158),
        # Pintu ruang batu + lorong rumput
        pygame.Rect(220, 380, 20, 94),
        pygame.Rect(234, 382, 490, 92),
        # Arena bos (pulau, dibagi per lapisan mengikuti bentuknya)
        pygame.Rect(900, 164, 136, 24),
        pygame.Rect(858, 188, 208, 24),
        pygame.Rect(810, 212, 284, 24),
        pygame.Rect(774, 236, 348, 24),
        pygame.Rect(752, 260, 400, 24),
        pygame.Rect(742, 284, 436, 24),
        pygame.Rect(734, 308, 464, 24),
        pygame.Rect(732, 332, 482, 24),
        pygame.Rect(730, 356, 498, 24),
        pygame.Rect(728, 380, 512, 24),
        pygame.Rect(718, 404, 530, 24),
        pygame.Rect(718, 428, 534, 24),
        pygame.Rect(720, 452, 530, 24),
        pygame.Rect(722, 476, 518, 24),
        pygame.Rect(724, 500, 502, 24),
        pygame.Rect(728, 524, 478, 24),
        pygame.Rect(736, 548, 448, 24),
        pygame.Rect(748, 572, 416, 24),
        pygame.Rect(762, 596, 382, 24),
        pygame.Rect(780, 620, 344, 24),
        pygame.Rect(810, 644, 286, 24),
    ],

    # rintangan (tong, peti, meja, pilar)
    "rintangan": [
        pygame.Rect(854, 224, 26, 60),
        pygame.Rect(1062, 224, 26, 60),
        pygame.Rect(1166, 378, 26, 60),
        pygame.Rect(854, 530, 26, 60),
        pygame.Rect(1062, 530, 26, 60),
    ],

    # kotak kamera tiap ruangan (nomor ruangan: kotak)
    "ruangan": {
        1: pygame.Rect(30, 290, 230, 270),    # ruang batu
        2: pygame.Rect(220, 320, 510, 220),   # lorong
        3: pygame.Rect(690, 110, 590, 600),   # arena bos
        4: pygame.Rect(690, 110, 590, 600),   # sama dengan 3
    },
}

SEMUA_MAP = {1: MAP_1, 2: MAP_2, 3: MAP_3, 4: MAP_BOS}




#  KELAS PETA
class Peta:
    def __init__(self, data):
        self.data = data
        jalur = os.path.join(FOLDER, "assets", "maps", data["gambar"])
        gambar = pygame.image.load(jalur).convert()

        lebar = round(gambar.get_width() * data["skala"])
        tinggi = round(gambar.get_height() * data["skala"])
        self.gambar = pygame.transform.scale(gambar, (lebar, tinggi))
        self.pintu_terkunci = []      

    def titik_lantai(self, x, y):
        """Apakah titik (x, y) ada di lantai?"""
        for kotak in self.data["lantai"]:
            if kotak.collidepoint(x, y):
                return True
        return False

    def bisa_jalan(self, kotak):
        """Boleh berdiri di sini? Dicek 8 titik di pinggir kotak, dan tidak kena rintangan."""
        titik_titik = [kotak.topleft, kotak.topright, kotak.bottomleft, kotak.bottomright,
                       kotak.midtop, kotak.midbottom, kotak.midleft, kotak.midright]
        for x, y in titik_titik:
            if not self.titik_lantai(min(x, kotak.right - 1), min(y, kotak.bottom - 1)):
                return False
        if kotak.collidelist(self.data["rintangan"]) != -1:
            return False
        if kotak.collidelist(self.pintu_terkunci) != -1:         
            return False
        return True


