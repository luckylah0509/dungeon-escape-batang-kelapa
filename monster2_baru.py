#  monster2_baru.py  --  MONSTER DAN BOS
#  Gambar diurus tampilan.py (tugas kawan).

#  game jalan 60 frame per detik.
#  60 frame = 1 detik, 30 frame = 0,5 detik.

import pygame, math, random
import tampilan         



#  1. DATA (monster biasa dan bos jadi satu)
monster = {
    'slime1':   {'hp': 120,  'kecepatan': 1.2, 'damage': 8,  'ukuran': 32, 'warna': (220, 60, 60)},
    'slime2':   {'hp': 180,  'kecepatan': 1.5, 'damage': 8, 'ukuran': 32, 'warna': (60, 200, 90)},
    'knight':   {'hp': 250,  'kecepatan': 2.0, 'damage': 8, 'ukuran': 32, 'warna': (70, 110, 230)},
    'skeleton': {'hp': 700,  'kecepatan': 1.4, 'damage': 10, 'ukuran': 40, 'warna': (230, 230, 210)},
    'witch':    {'hp': 900,  'kecepatan': 1.2, 'damage': 8,  'ukuran': 38, 'warna': (160, 80, 220)},
    'kucing':   {'hp': 1200, 'kecepatan': 1.6, 'damage': 12, 'ukuran': 44, 'warna': (240, 170, 60)},
}

lokasi_monster = {'Shadowfang Citadel': 'slime1', 'Abyssal Depths': 'slime2', 'Eternal Ruins': 'knight'}
bos_per_map    = {'Shadowfang Citadel': 'skeleton', 'Abyssal Depths': 'witch', 'Eternal Ruins': 'kucing'}
nama_bos       = {'skeleton': 'RAJA TULANG', 'witch': 'DUKUN KEGELAPAN', 'kucing': 'JENDERAL KUCING'}


def waktu():
    """Jam game dalam milidetik (1000 = 1 detik)."""
    return pygame.time.get_ticks()


def arah_ke(a, b):
    """Arah dari titik a ke titik b."""
    return math.atan2(b[1] - a[1], b[0] - a[0])


def jarak_ke(a, b):
    """Jarak dari titik a ke titik b."""
    return math.hypot(b[0] - a[0], b[1] - a[1])



#  2. MONSTER BIASA
#     diam -> kalau pemain masuk ruangannya: kejar -> kalau menempel: gigit

class Musuh:
    is_boss = False

    def __init__(self, game, x, y, jenis, ruangan):
        data = monster[jenis]   
        self.game = game
        self.jenis = jenis
        self.ruangan = ruangan
        self.hp = data['hp']
        self.max_hp = data['hp']
        self.kecepatan = data['kecepatan']
        self.damage = data['damage']
        self.ukuran = data['ukuran']
        self.warna = data['warna']
        self.hitbox = pygame.Rect(x, y, self.ukuran, self.ukuran)
        self.batas = game.peta.data["ruangan"][ruangan]     
        self.mati = False
        self.induk = None           
        self.hadap_kiri = False
        self.waktu_gigit = 0
        self.waktu_kena = -9999

    def boleh(self, kotak):
        """Boleh berdiri di sini? (masih di ruangannya dan bukan dinding)"""
        return self.batas.contains(kotak) and self.game.peta.bisa_jalan(kotak)

    def geser(self, dx, dy):
        """Pindah tanpa tembus dinding."""
        coba = self.hitbox.move(dx, 0)
        if self.boleh(coba):
            self.hitbox = coba
        coba = self.hitbox.move(0, dy)
        if self.boleh(coba):
            self.hitbox = coba

    def gerak_ke(self, arah, laju):
        """Jalan ke suatu arah. cos = gerak kanan-kiri, sin = gerak atas-bawah."""
        self.geser(round(math.cos(arah) * laju), round(math.sin(arah) * laju))

    def gigit(self):
        """Kalau menempel pemain, lukai pemain. Jeda 0,8 detik."""
        pemain = self.game.pemain
        if self.hitbox.colliderect(pemain.hitbox) and waktu() - self.waktu_gigit > 800:
            pemain.terima_damage(self.damage)
            self.waktu_gigit = waktu()

    def terima_damage(self, jumlah):
        if self.mati:
            return
        self.hp -= jumlah
        self.waktu_kena = waktu()
        if self.hp <= 0:
            self.mati = True
            self.saat_mati()

    def saat_mati(self):
        pass                    

    def update(self):
        pemain = self.game.pemain
        if self.batas.colliderect(pemain.hitbox):        
            jarak = jarak_ke(self.hitbox.center, pemain.hitbox.center)
            if jarak > self.kecepatan:
                arah = arah_ke(self.hitbox.center, pemain.hitbox.center)
                self.gerak_ke(arah, self.kecepatan)
            dx = pemain.hitbox.centerx - self.hitbox.centerx
            if abs(dx) > 4:
                self.hadap_kiri = dx < 0
        self.gigit()

    def draw(self, layar, kamera=None):
        tampilan.gambar_musuh(layar, self)


def spawn_monster(game, daftar, peta, daftar_ruangan):
    """Munculkan monster di ruangan-ruangan yang diminta. Jenisnya sesuai map (lihat lokasi_monster)."""
    hasil = []
    for jenis, jumlah in daftar.items():
        if jenis != lokasi_monster.get(peta.data["nama"]):      
            continue
        jumlah = random.randint(jumlah, jumlah + 5)
        for urutan in range(jumlah):
            ruangan = daftar_ruangan[urutan % len(daftar_ruangan)]     
            area = peta.data["ruangan"][ruangan]
            for coba in range(20):
                x = random.randint(area.left + 20, area.right - 60)
                y = random.randint(area.top + 20, area.bottom - 60)
                m = Musuh(game, x, y, jenis, ruangan)
                if peta.bisa_jalan(m.hitbox):
                    hasil.append(m)
                    break
    return hasil



#  3. PELURU (dipakai witch dan kucing)

class Peluru:
    def __init__(self, x, y, arah, laju, damage, jenis):
        self.x = x
        self.y = y
        self.gerak_x = math.cos(arah) * laju
        self.gerak_y = math.sin(arah) * laju
        self.damage = damage
        self.jenis = jenis          # 'racun' atau 'peluru' (untuk warna di tampilan.py)
        self.besar = 6
        self.hidup = True

    def update(self, game):
        self.x += self.gerak_x
        self.y += self.gerak_y      
        if not game.peta.titik_lantai(self.x, self.y):               
            self.hidup = False
        if game.pemain.hitbox.collidepoint(self.x, self.y):         
            game.pemain.terima_damage(self.damage)
            self.hidup = False



#  4. BOS DASAR
#     Bos = Musuh yang lebih pintar. Semua isi Musuh ikut terbawa.
#     state  = bos sedang apa ("jalan", "dash", ...)
#     hitung = sudah berapa frame di state itu (60 = 1 detik)
class Bos(Musuh):
    is_boss = True

    def __init__(self, game, x, y, jenis, ruangan):
        super().__init__(game, x, y, jenis, ruangan)     
        self.nama = nama_bos[jenis]
        self.state = "jalan"
        self.aktif = False
        self.hadap_kiri = True
        self.hitung = 0
        self.arah = 0           
        self.jarak = 999        
        self.peluru = []

    def ganti(self, state_baru):
        self.state = state_baru
        self.hitung = 0

    def saat_mati(self):
        for m in self.game.musuh:              
            if m.induk is self:
                m.mati = True
        self.game.on_boss_defeated()           

    def update(self):
        pemain = self.game.pemain
        if self.batas.colliderect(pemain.hitbox):          # bos diam kalau pemain belum masuk
            self.aktif = True
            self.hitung += 1
            self.arah = arah_ke(self.hitbox.center, pemain.hitbox.center)
            self.jarak = jarak_ke(self.hitbox.center, pemain.hitbox.center)
            dx = pemain.hitbox.centerx - self.hitbox.centerx
            if abs(dx) > 4:                                # cegah bolak-balik cepat saat sejajar pemain
                self.hadap_kiri = dx < 0
            self.pikir()
            self.gigit()
        elif self.aktif:
            self.aktif = False
            self.ganti("jalan")

        for p in self.peluru:
            p.update(self.game)
        self.peluru = [p for p in self.peluru if p.hidup]   

    def pikir(self):
        pass                    
    def draw(self, layar, kamera=None):
        tampilan.gambar_bos(layar, self)



#  BOS 1: SKELETON (Map 1)
#  jalan (pemain dekat)-> pukul -> jalan
#  jalan (2 detik)-> tanda_dash (garis merah) -> dash --> capek -> jalan
class BosSkeleton(Bos):
    def pikir(self):
        pemain = self.game.pemain

        if self.state == "jalan":
            if self.jarak > self.kecepatan:
                self.gerak_ke(self.arah, self.kecepatan)
            if self.jarak < 70 and self.hitung > 60:
                self.ganti("pukul")
            elif self.hitung > 120:
                self.arah_dash = self.arah          
                self.ganti("tanda_dash")

        elif self.state == "pukul":                 # ancang 0,4 detik, lalu pukul
            if self.hitung == 24 and self.jarak < 80:
                pemain.terima_damage(15)
            if self.hitung > 50:
                self.ganti("jalan")

        elif self.state == "tanda_dash":            
            if self.hitung > 48:
                self.ganti("dash")

        elif self.state == "dash":                 
            self.gerak_ke(self.arah_dash, 9)
            if self.hitbox.colliderect(pemain.hitbox):
                pemain.terima_damage(20)
                self.ganti("capek")
            if self.hitung > 30:
                self.ganti("capek")

        elif self.state == "capek":                
            if self.hitung > 60:
                self.ganti("jalan")



#  BOS 2: WITCH (Map 2)
#  jalan (menjaga jarak) --(2 detik)--> rapal --> tembak_cincin ATAU panggil --> jalan

class BosWitch(Bos):
    def pikir(self):
        if self.state == "jalan":
            if self.jarak < 150:
                self.gerak_ke(self.arah + math.pi, self.kecepatan)   
            elif self.jarak > 250:
                self.gerak_ke(self.arah, self.kecepatan)             
            if self.hitung > 120:
                self.ganti("rapal")

        elif self.state == "rapal":                 # baca mantra 0,5 detik
            if self.hitung == 30:
                if random.random() < 0.7:           # 70% tembak, 30% panggil monster
                    self.tembak_cincin()
                else:
                    self.panggil()
            if self.hitung > 50:
                self.ganti("jalan")

    def tembak_cincin(self):
        x, y = self.hitbox.center
        for i in range(8):                          # 8 peluru ke 8 arah
            arah = i * math.pi / 4
            self.peluru.append(Peluru(x, y, arah, 2.5, 8, "racun"))

    def panggil(self):
        x, y = self.hitbox.center
        for i in range(2):                          # 2 slime kecil
            m = Musuh(self.game, x + random.randint(-60, 60), y + random.randint(-60, 60), "slime2", self.ruangan)
            if m.boleh(m.hitbox):
                m.induk = self
                self.game.musuh.append(m)



#  BOS 3: KUCING (Map 3) -- hybrid
#  jalan --(1 detik, pemain dekat)--> cakar --> jalan
#  jalan --(1 detik, pemain jauh)---> tembak (5 peluru) --> jalan
class BosKucing(Bos):
    def pikir(self):
        pemain = self.game.pemain

        if self.state == "jalan":
            if self.jarak > self.kecepatan:
                self.gerak_ke(self.arah, self.kecepatan)
            if self.hitung > 60:
                if self.jarak < 80:
                    self.ganti("cakar")
                else:
                    self.ganti("tembak")

        elif self.state == "cakar":                 # ancang 0,4 detik, lalu cakar
            if self.hitung == 24 and self.jarak < 90:
                pemain.terima_damage(18)
            if self.hitung > 45:
                self.ganti("jalan")

        elif self.state == "tembak":                # 1 peluru tiap 9 frame
            if self.hitung % 9 == 0:
                x, y = self.hitbox.center
                self.peluru.append(Peluru(x, y, self.arah, 4, 5, "peluru"))
            if self.hitung >= 45:
                self.ganti("jalan")

#  5. MEMUNCULKAN BOS
def posisi_aman(peta, ruangan, ukuran):
    area = peta.data["ruangan"][ruangan]
    kotak = pygame.Rect(0, 0, ukuran, ukuran)
    kotak.center = area.center
    for coba in range(300):
        if peta.bisa_jalan(kotak):
            return kotak.center
        kotak.center = (random.randint(area.left + ukuran, area.right - ukuran),
                        random.randint(area.top + ukuran, area.bottom - ukuran))
    return area.center


def spawn_bos(game, peta, ruangan, nama_map):
    jenis = bos_per_map[nama_map]
    ukuran = monster[jenis]['ukuran']
    x, y = posisi_aman(peta, ruangan, ukuran)
    x = x - ukuran // 2           
    y = y - ukuran // 2           

    if jenis == 'skeleton':
        return BosSkeleton(game, x, y, jenis, ruangan)
    elif jenis == 'witch':
        return BosWitch(game, x, y, jenis, ruangan)
    else:
        return BosKucing(game, x, y, jenis, ruangan)

simpan_peta = {}   # supaya gambar peta kecil cukup dibuat sekali per map

def gambar_minimap(game):
    layar = pygame.display.get_surface()
    peta = game.peta

    # ukur seluruh area dari gabungan semua ruangan
    ruang = list(peta.data["ruangan"].values())
    area = ruang[0].unionall(ruang[1:])
    f = layar.get_height() / 720.0          # ikut resolusi layar
    skala = 180 * f / max(area.width, area.height)
    lebar = int(area.width * skala)
    tinggi = int(area.height * skala)

    # gambar lantai (hanya saat pertama kali)
    nama = (peta.data["nama"], round(f, 2))
    if nama not in simpan_peta:
        dasar = pygame.Surface((lebar, tinggi))
        dasar.fill((30, 30, 30))
        for kx in range(0, lebar, 3):
            for ky in range(0, tinggi, 3):
                if peta.titik_lantai(area.x + kx / skala, area.y + ky / skala):
                    dasar.fill((130, 130, 130), (kx, ky, 3, 3))
        simpan_peta[nama] = dasar

    mini = simpan_peta[nama].copy()

    # ubah posisi asli jadi posisi di peta kecil
    def titik(pos):
        return (int((pos[0] - area.x) * skala), int((pos[1] - area.y) * skala))


    # player = hijau
    pygame.draw.circle(mini, (50, 220, 80), titik(game.pemain.hitbox.center), 4)

    # tempel di pojok kanan atas
    x = layar.get_width() - lebar - 10
    layar.blit(mini, (x, 10))
    pygame.draw.rect(layar, (255, 255, 255), (x, 10, lebar, tinggi), 2)

simpan_gelap = None
terang_simpan = 0

def gambar_gelap(game):
    global simpan_gelap, terang_simpan
    layar = pygame.display.get_surface()
    lebar = layar.get_width()
    tinggi = layar.get_height()

    f = tinggi / 720.0 * getattr(game, "skala_cahaya", 1.0)   # ikut resolusi layar dan zoom bos
    TERANG = int(200 * f)   # jari-jari area yang terang penuh
    GELAP = int(360 * f)    # lewat dari sini gelap total

    # buat lapisan gelap berlubang (dibuat ulang jika resolusi berubah)
    if simpan_gelap is None or simpan_gelap.get_width() != lebar * 2 or terang_simpan != TERANG:
        simpan_gelap = pygame.Surface((lebar * 2, tinggi * 2), pygame.SRCALPHA)
        simpan_gelap.fill((0, 0, 0, 255))
        terang_simpan = TERANG
        for r in range(GELAP, TERANG - 1, -4):
            pekat = int(255 * (r - TERANG) / (GELAP - TERANG))
            pygame.draw.circle(simpan_gelap, (0, 0, 0, pekat), (lebar, tinggi), r)

    # cari posisi pemain di layar
    x = game.geser_x + (game.pemain.hitbox.centerx - game.kamera.x) * game.skala_layar
    y = game.geser_y + (game.pemain.hitbox.centery - game.kamera.y) * game.skala_layar

    # taruh lubang terang tepat di pemain
    layar.blit(simpan_gelap, (int(x) - lebar, int(y) - tinggi))