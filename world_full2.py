#    1. Pengaturan layar
#    2. Pengaturan game (waktu, jumlah monster, tombol)
#    3. Kelas Permainan -> alur game (ruangan acak, monster, bos, menang/kalah)
#  Data peta ada di peta.py, teka-teki di teka_teki.py.
import os
import sys
import random
import pygame

pygame.init()


#  1. PENGATURAN LAYAR
# Layar penuh. SCALED membuat game menyesuaikan diri ke monitor apa pun tanpa merusak proporsi.
LEBAR_LAYAR = 1920
TINGGI_LAYAR = 1080
_jalur_logo = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png")
if os.path.exists(_jalur_logo):
    try:
        pygame.display.set_icon(pygame.image.load(_jalur_logo))
    except pygame.error:
        pass
layar = pygame.display.set_mode((LEBAR_LAYAR, TINGGI_LAYAR), pygame.FULLSCREEN | pygame.SCALED)
pygame.display.set_caption("Breakout")
jam = pygame.time.Clock()
FPS = 60

# file-file lain
from monster2_baru import spawn_monster, spawn_bos, posisi_aman, gambar_minimap, gambar_gelap
from monster2_baru import gambar_minimap
from karakter import Pemain
from aturan import ProgressManager
from inventori import Inventori
from teka_teki import buat_teka_teki
from peta import Peta, SEMUA_MAP
import barang
import hud
from menu import jalankan_menu


#  2. PENGATURAN GAME
NOMOR_MAP_BOS = 4
ZOOM_BOS = 1.6          # makin besar, pandangan di arena bos makin luas (1.0 = normal)          
RUANG_ARENA = 3            
JUMLAH_MONSTER = {"slime1": 5, "slime2": 5, "knight": 5}   
BATAS_WAKTU = 600         

TOMBOL_GERAK = [pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_UP, pygame.K_DOWN,
                pygame.K_LEFT, pygame.K_RIGHT, pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_SPACE, pygame.K_j]



#  3. KELAS PERMAINAN
class Permainan:
    def __init__(self):
        self.berjalan = True
        self.mulai_dari_awal()

    def mulai_dari_awal(self):
        self.pemain = Pemain(0, 0)
        self.tas = Inventori()
        self.progress = ProgressManager()     
        self.state = "bermain"                
        self.alasan_kalah = ""
        self.sisa_waktu = BATAS_WAKTU         
        self.waktu_lalu = pygame.time.get_ticks()
        self.pesan = ""
        self.waktu_pesan_habis = 0
        self.waktu_pindah_map = 0             
        self.lihat_bantuan = False            
        self.lihat_lantai = False             

        # ACAK: urutan 3 map berbeda setiap main
        self.urutan_map = random.sample([1, 2, 3], 3)
        self.urutan_ke = 0
        self.muat_map(self.urutan_map[0])

    def muat_map(self, nomor):
        self.nomor_map = nomor
        self.peta = Peta(SEMUA_MAP[nomor])
        self.dunia = pygame.Surface(self.peta.gambar.get_size())
        self.barang = []
        self.ruangan_bersih = []
        self.teka_teki = None
        self.pintu = None                     

        if nomor == NOMOR_MAP_BOS:
            self.ruang_awal = 1
            self.ruang_monster = []
        else:
            self.acak_ruangan()

        self.ruangan = self.ruang_awal
        self.pemain.pindah_ke(posisi_aman(self.peta, self.ruang_awal, 28))
        self.musuh = spawn_monster(self, JUMLAH_MONSTER, self.peta, self.ruang_monster)

        
        self.kamera = self.peta.data["ruangan"][self.ruangan]
        self.skala_layar = 1
        self.geser_x = 0
        self.geser_y = 0.

    def acak_ruangan(self):
        """Ruang 1 dan 4 ada di ujung. Satu ujung jadi ruang awal, ujung lain terkunci."""
        ujung = [1, 4]
        random.shuffle(ujung)
        self.ruang_awal = ujung[0]
        ruang_terkunci = ujung[1]
        ruang_teka_teki = random.choice([2, 3])

        self.ruang_monster = [2, 3, ruang_terkunci]

        self.pintu = self.peta.data["pintu"][ruang_terkunci]
        self.peta.pintu_terkunci = [self.pintu]

        self.teka_teki = buat_teka_teki(self.peta, ruang_teka_teki)

    def tulis_pesan(self, teks, lama_ms=1500):
        self.pesan = teks
        self.waktu_pesan_habis = pygame.time.get_ticks() + lama_ms

    def change_state(self, state):
        self.state = state

    def spawn_boss_door(self):
        self.tulis_pesan("Pintu bos terbuka!", 2000)

    def enter_boss_room(self):
        """Pilih "Ya": pindah ke ruangan bos."""
        self.map_asal = self.nomor_map
        nama_map_asal = self.peta.data["nama"]
        self.ambil_semua_barang()              
        self.muat_map(NOMOR_MAP_BOS)
        self.musuh = [spawn_bos(self, self.peta, RUANG_ARENA, nama_map_asal)]
        self.tulis_pesan("Bos menunggu di arena!", 2000)

    def kembali_ke_awal(self):
        """Kembali ke ruang awal di map yang sama, monster baru muncul. Stat dan tas tetap."""
        self.pemain.pindah_ke(posisi_aman(self.peta, self.ruang_awal, 28))
        self.pemain.hp = self.pemain.max_hp
        self.ruangan = self.ruang_awal
        self.musuh = spawn_monster(self, JUMLAH_MONSTER, self.peta, self.ruang_monster)
        self.ruangan_bersih = []
        self.progress.boss_door_spawned = False     
        self.tulis_pesan("Kembali ke awal. Monster baru muncul!", 2000)

    
    def on_boss_defeated(self):
        self.progress.on_boss_defeated(self.pemain, self)    
        if self.state == "tamat":
            self.pesan = ""
            return
        self.urutan_ke += 1
        self.map_berikutnya = self.urutan_map[self.urutan_ke]
        self.waktu_pindah_map = pygame.time.get_ticks() + 2500
        self.tulis_pesan("BOS KALAH! Lanjut ke map berikutnya", 2500)

    
    #  RUANGAN, BARANG, PINTU
    def cek_ruangan(self):
        """Kamera pindah ke ruangan tempat pemain berdiri."""
        for nomor, kotak in self.peta.data["ruangan"].items():
            if kotak.collidepoint(self.pemain.hitbox.center):
                self.ruangan = nomor
                break

    def cek_ruangan_bersih(self):
        for nomor in self.ruang_monster:
            if nomor in self.ruangan_bersih:
                continue
            masih_ada_monster = False
            for m in self.musuh:
                if m.ruangan == nomor:
                    masih_ada_monster = True
            if not masih_ada_monster:
                self.ruangan_bersih.append(nomor)
                self.tulis_pesan("Ruangan %d bersih!" % nomor)
                self.progress.on_room_cleared(self.pemain, self)    # buff tiap 2 ruangan
                self.progress.trigger_boss_dialog(self)             # dialog tiap 3 ruangan

    def ambil_semua_barang(self):
        for b in self.barang:
            self.tas.tambah(b.jenis)
        self.barang = []

    def buka_pintu(self):
        """Tombol E: pakai kunci di dekat pintu terkunci."""
        if not self.peta.pintu_terkunci:
            return "Tidak ada pintu terkunci di map ini."
        if not self.pintu.inflate(120, 120).colliderect(self.pemain.hitbox):
            return "Dekati pintu terkunci dulu, baru tekan E."
        if not self.tas.punya('kunci'):
            return "Pintu terkunci! Selesaikan teka-teki untuk dapat Kunci."
        self.tas.isi['kunci'] -= 1
        self.peta.pintu_terkunci = []
        return "Pintu terbuka!"

    #  TOMBOL
    def cek_tombol(self, event):
        if event.type == pygame.QUIT:
            self.berjalan = False
            return

        # saat dialog bos tampil, tombol diurus aturan.py
        if self.progress.dialog_active:
            self.progress.handle_dialog_input(event, self, self)
            sudah_dipilih = not self.progress.dialog_active
            if sudah_dipilih and self.progress.selected_option == 1:     # 1 = "Tidak"
                self.kembali_ke_awal()
            return

        if event.type != pygame.KEYDOWN:
            return
        tombol = event.key

        if tombol == pygame.K_ESCAPE:
            self.berjalan = False
        elif tombol == pygame.K_r:
            self.mulai_dari_awal()
        elif tombol == pygame.K_h:
            self.lihat_bantuan = not self.lihat_bantuan
        elif tombol == pygame.K_F9:
            self.lihat_lantai = not self.lihat_lantai
        elif self.state != "bermain":
            self.tulis_pesan("Permainan sudah berakhir. Tekan R untuk main lagi.")
        elif tombol == pygame.K_1:
            self.tulis_pesan(self.tas.pakai_ramuan(self.pemain))
        elif tombol == pygame.K_2:
            self.tulis_pesan(self.tas.pakai_kristal(self.pemain))
        elif tombol == pygame.K_e:
            self.tulis_pesan(self.buka_pintu())
        elif tombol in TOMBOL_GERAK:
            pass                                   # sudah diurus karakter.py
        else:
            # PERINTAH TIDAK DIKENAL: beri tahu dengan ramah
            nama = pygame.key.name(tombol).upper()
            self.tulis_pesan("Tombol '%s' tidak dipakai. Tekan H untuk bantuan." % nama, 2000)

    #  GERAK (setiap frame)
    def perbarui(self):
        sekarang = pygame.time.get_ticks()
        dt = min((sekarang - self.waktu_lalu) / 1000, 0.1)
        self.waktu_lalu = sekarang

        # setelah bos kalah, tunggu sebentar lalu pindah map
        if self.waktu_pindah_map > 0 and sekarang >= self.waktu_pindah_map:
            self.waktu_pindah_map = 0
            self.muat_map(self.map_berikutnya)

        if self.state != "bermain":
            return

       
        self.sisa_waktu -= dt
        if self.sisa_waktu <= 0:
            self.sisa_waktu = 0
            self.state = "kalah"
            self.alasan_kalah = "WAKTU HABIS!"
            return

        self.pemain.update(self.peta)
        self.pemain.titik_mouse = self.mouse_di_peta()
        self.pemain.serang(self.musuh)
        self.cek_ruangan()

        for m in list(self.musuh):          
            m.update()

       
        masih_hidup = []
        for m in self.musuh:
            if m.mati:
                if not m.is_boss:
                    jatuh = barang.mungkin_jatuh(m)
                    if jatuh:
                        self.barang.append(jatuh)
            else:
                masih_hidup.append(m)
        self.musuh = masih_hidup

        sisa_barang = []
        for b in self.barang:
            if b.kena(self.pemain):
                self.tas.tambah(b.jenis)
                self.tulis_pesan("Dapat %s! (lihat tas di kiri atas)" % b.jenis.capitalize(), 1200)
            else:
                sisa_barang.append(b)
        self.barang = sisa_barang

        # TEKA-TEKI
        if self.teka_teki:
            hasil = self.teka_teki.cek(self.pemain)
            if hasil == 'benar':
                self.tulis_pesan("Benar! Lanjutkan...", 1000)
            elif hasil == 'salah':
                self.tulis_pesan("Urutan salah! Ulangi dari awal.", 1500)
            elif hasil == 'selesai':
                x, y = posisi_aman(self.peta, self.teka_teki.ruangan, 20)
                self.barang.append(barang.Barang(x, y, 'kunci'))
                self.tulis_pesan("Teka-teki selesai! Sebuah KUNCI muncul.", 2500)

        self.cek_ruangan_bersih()
        if self.pemain.mati:
            self.state = "kalah"
            self.alasan_kalah = "HP HABIS!"

    def mouse_di_peta(self):
        """Ubah posisi mouse di layar jadi posisi di peta."""
        mx, my = pygame.mouse.get_pos()
        x = self.kamera.x + (mx - self.geser_x) / self.skala_layar
        y = self.kamera.y + (my - self.geser_y) / self.skala_layar
        return (x, y)

    #  GAMBAR (setiap frame)
    def gambar_semua(self):
        
        self.dunia.blit(self.peta.gambar, (0, 0))
        if self.lihat_lantai:
            for kotak in self.peta.data["lantai"]:
                pygame.draw.rect(self.dunia, (0, 255, 0), kotak, 2)
            for kotak in self.peta.data["rintangan"]:
                pygame.draw.rect(self.dunia, (255, 0, 0), kotak, 2)
        for pintu in self.peta.pintu_terkunci:
            pygame.draw.rect(self.dunia, (110, 70, 30), pintu)                 
            pygame.draw.rect(self.dunia, (60, 35, 15), pintu, 3)
            pygame.draw.circle(self.dunia, (255, 215, 0), pintu.center, 5)       
        if self.teka_teki:
            self.teka_teki.draw(self.dunia)
        for b in self.barang:
            b.draw(self.dunia)
        for m in self.musuh:
            m.draw(self.dunia)
        self.pemain.draw(self.dunia)

        # arena bos: pandangan dilebarkan supaya lebih mudah melihat serangan bos
        if self.nomor_map == NOMOR_MAP_BOS:
            self.skala_cahaya = ZOOM_BOS
            self.kamera = pygame.Rect(0, 0, int(400 * ZOOM_BOS), int(225 * ZOOM_BOS))
        else:
            self.skala_cahaya = 1.0
            self.kamera = pygame.Rect(0, 0, 400, 225)
        self.kamera.center = self.pemain.hitbox.center
        self.kamera = self.kamera.clamp(self.dunia.get_rect()).clip(self.dunia.get_rect())
        self.skala_layar = min(LEBAR_LAYAR / self.kamera.w, TINGGI_LAYAR / self.kamera.h)
        lebar = int(self.kamera.w * self.skala_layar)
        tinggi = int(self.kamera.h * self.skala_layar)
        self.geser_x = (LEBAR_LAYAR - lebar) // 2
        self.geser_y = (TINGGI_LAYAR - tinggi) // 2
        potongan = self.dunia.subsurface(self.kamera)
        layar.fill((0, 0, 0))
        layar.blit(pygame.transform.scale(potongan, (lebar, tinggi)), (self.geser_x, self.geser_y))
        gambar_gelap(self)

        gambar_minimap(self)
        hud.gambar_hud(layar, self)
        self.progress.draw_dialog(layar)
        pygame.display.flip()

    #  PUTARAN UTAMA GAME
    def jalankan(self):
        self.gambar_semua()                    # gambar sekali dulu supaya kamera siap
        while self.berjalan:
            jam.tick(FPS)
            for event in pygame.event.get():
                self.cek_tombol(event)
            self.perbarui()
            self.gambar_semua()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    if jalankan_menu(layar, jam, FPS) == "keluar":
        pygame.quit()
        sys.exit()
    # resolusi bisa berubah lewat menu: ambil ukuran layar yang baru
    layar = pygame.display.get_surface()
    LEBAR_LAYAR, TINGGI_LAYAR = layar.get_size()
    game = Permainan()
    game.jalankan()