#  Di satu ruangan ada 3 tombol lantai: merah, biru, hijau.
#  Injak sesuai urutan petunjuk. Kalau benar semua, KUNCI muncul.
#  Kalau salah, semua tombol mati lagi dan harus mulai dari awal.
#  Petunjuk:  "api" = merah,  "langit" = biru,  "daun" = hijau
import random
import pygame

WARNA = {'merah': (220, 50, 50), 'biru': (60, 110, 230), 'hijau': (50, 190, 80)}
KATA_PETUNJUK = {'merah': 'api', 'biru': 'langit', 'hijau': 'daun'}


class TekaTeki:
    def __init__(self, ruangan, posisi_tiga_tombol):
        self.ruangan = ruangan
        self.tombol = {}                                # warna -> kotak di lantai
        warna_warna = ['merah', 'biru', 'hijau']
        for i in range(3):
            kotak = pygame.Rect(0, 0, 30, 30)
            kotak.center = posisi_tiga_tombol[i]
            self.tombol[warna_warna[i]] = kotak

        self.urutan = random.sample(warna_warna, 3)     
        self.langkah = 0                                
        self.sedang_diinjak = None                      
        self.selesai = False

    def petunjuk(self):
        kata = []
        for w in self.urutan:
            kata.append(KATA_PETUNJUK[w])
        return "Petunjuk di dinding: '" + ", lalu ".join(kata) + "'"

    def cek(self, pemain):
        if self.selesai:
            return None
        injak = None
        for warna, kotak in self.tombol.items():
            if kotak.colliderect(pemain.hitbox):
                injak = warna

        if injak == self.sedang_diinjak:
            return None
        self.sedang_diinjak = injak
        if injak is None:
            return None

        if injak == self.urutan[self.langkah]:
            self.langkah += 1
            if self.langkah == 3:
                self.selesai = True
                return 'selesai'
            return 'benar'
        else:
            self.langkah = 0
            return 'salah'

    def draw(self, layar):
        for warna, kotak in self.tombol.items():
            sudah_benar = warna in self.urutan[:self.langkah] or self.selesai
            if sudah_benar:
                pygame.draw.rect(layar, (255, 255, 255), kotak)       
            pygame.draw.rect(layar, WARNA[warna], kotak.inflate(-8, -8))
            pygame.draw.rect(layar, (30, 30, 30), kotak, 2)


def buat_teka_teki(peta, ruangan):
    """Taruh 3 tombol di tempat acak di lantai ruangan (saling berjauhan)."""
    kotak_ruang = peta.data["ruangan"][ruangan]
    posisi = []
    while len(posisi) < 3:
        titik = (random.randint(kotak_ruang.left + 40, kotak_ruang.right - 40),
                 random.randint(kotak_ruang.top + 40, kotak_ruang.bottom - 40))
        cek = pygame.Rect(0, 0, 40, 40)
        cek.center = titik
        jauh = True
        for t in posisi:
            if abs(t[0] - titik[0]) < 70 and abs(t[1] - titik[1]) < 70:
                jauh = False
        if peta.bisa_jalan(cek) and jauh:
            posisi.append(titik)
    return TekaTeki(ruangan, posisi)
