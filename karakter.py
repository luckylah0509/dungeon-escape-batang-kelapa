#  karakter.py  --  PEMAIN
#  Tombol:  WASD / panah   = jalan
#           SHIFT / SPASI  = dash
#           J / klik kiri  = serang ke arah mouse
#  dt = berapa detik sejak frame lalu. Laju ditulis "piksel per detik".
import os
import math
import pygame

FOLDER = os.path.dirname(os.path.abspath(__file__))


LAJU_JALAN = 180          
LAJU_DASH = 600           
LAMA_DASH = 0.15          
JEDA_DASH = 0.8           
LAMA_SERANG = 0.25        
JEDA_SERANG = 0.4         
JARAK_SERANG = 30         
RADIUS_SERANG = 45        
LAMA_KEBAL = 0.5          


def muat_gambar_pemain():
    """Baca assets/player/hal_jordan.png. Kalau tidak ada, pemain digambar kotak."""
    jalur = os.path.join(FOLDER, "assets", "player", "hal_jordan.png")
    if not os.path.exists(jalur):
        return None
    gambar = pygame.image.load(jalur).convert_alpha()
    gambar = gambar.subsurface(gambar.get_bounding_rect()).copy()      # buang bagian transparan
    lebar = round(gambar.get_width() * 44 / gambar.get_height())       # tinggi dibuat 44 piksel
    return pygame.transform.scale(gambar, (lebar, 44))


class Pemain:
    def __init__(self, x, y):
        self.hitbox = pygame.Rect(0, 0, 28, 28)
        self.x = x                  
        self.y = y
        self.hitbox.center = (x, y)

        self.hp = 100
        self.max_hp = 100
        self.damage = 40
        self.bonus_damage = 0
        self.mati = False

        self.hadap_x = 0            
        self.hadap_y = 1
        self.serang_x = 1           
        self.serang_y = 0
        self.titik_mouse = None     
        self.titik_serang = None

        
        self.sisa_dash = 0
        self.jeda_dash = 0
        self.sisa_serang = 0
        self.jeda_serang = 0
        self.sisa_kebal = 0

        self.state = "diam"
        self.gambar = muat_gambar_pemain()
        self.waktu_lalu = pygame.time.get_ticks()

    @property
    def rect(self):                 
        return self.hitbox

    def pindah_ke(self, titik):
        self.x, self.y = titik
        self.hitbox.center = titik

    
    #  stat
    def terima_damage(self, jumlah):
        if self.mati or self.sisa_kebal > 0 or self.sisa_dash > 0:     
            return
        self.hp = self.hp - jumlah
        self.sisa_kebal = LAMA_KEBAL
        if self.hp <= 0:
            self.hp = 0
            self.mati = True

    def tambah_max_hp(self, jumlah):        
        self.max_hp = self.max_hp + jumlah
        self.hp = self.hp + jumlah

    def tambah_buff(self, jumlah):          
        self.bonus_damage = self.bonus_damage + jumlah

    
    #  ablity
    def geser(self, dx, dy, peta):
        """Pindah tanpa tembus dinding. X dan Y dicek terpisah."""
        coba = self.hitbox.copy()
        coba.center = (round(self.x + dx), round(self.y))
        if peta.bisa_jalan(coba):
            self.x = self.x + dx
        coba.center = (round(self.x), round(self.y + dy))
        if peta.bisa_jalan(coba):
            self.y = self.y + dy
        self.hitbox.center = (round(self.x), round(self.y))

    def update(self, peta):
        sekarang = pygame.time.get_ticks()
        dt = (sekarang - self.waktu_lalu) / 1000
        self.waktu_lalu = sekarang
        if dt > 0.05:
            dt = 0.05

        self.jeda_dash -= dt
        self.jeda_serang -= dt
        self.sisa_serang -= dt
        self.sisa_kebal -= dt

        if self.mati:
            self.state = "mati"
            return

        tombol = pygame.key.get_pressed()
        arah_x = 0
        arah_y = 0
        if tombol[pygame.K_a] or tombol[pygame.K_LEFT]:
            arah_x = -1
        if tombol[pygame.K_d] or tombol[pygame.K_RIGHT]:
            arah_x = 1
        if tombol[pygame.K_w] or tombol[pygame.K_UP]:
            arah_y = -1
        if tombol[pygame.K_s] or tombol[pygame.K_DOWN]:
            arah_y = 1

        if arah_x != 0 and arah_y != 0:
            arah_x = arah_x * 0.7071
            arah_y = arah_y * 0.7071
        if arah_x != 0 or arah_y != 0:
            self.hadap_x = arah_x
            self.hadap_y = arah_y

        tombol_dash = tombol[pygame.K_LSHIFT] or tombol[pygame.K_SPACE]
        if tombol_dash and self.jeda_dash <= 0:
            self.sisa_dash = LAMA_DASH
            self.jeda_dash = JEDA_DASH

        if self.sisa_dash > 0:
            self.sisa_dash -= dt
            self.geser(self.hadap_x * LAJU_DASH * dt, self.hadap_y * LAJU_DASH * dt, peta)
        elif self.sisa_serang <= 0:                      # saat menebas, pemain diam
            self.geser(arah_x * LAJU_JALAN * dt, arah_y * LAJU_JALAN * dt, peta)

        if self.sisa_dash > 0:
            self.state = "dash"
        elif self.sisa_serang > 0:
            self.state = "serang"
        elif arah_x != 0 or arah_y != 0:
            self.state = "jalan"
        else:
            self.state = "diam"


    #  SERANG
    def serang(self, daftar_musuh):
        """Kalau J atau klik kiri ditekan, panggil attack()."""
        tombol = pygame.key.get_pressed()[pygame.K_j] or pygame.mouse.get_pressed()[0]
        if tombol and self.jeda_serang <= 0 and not self.mati and self.sisa_dash <= 0:
            self.attack(daftar_musuh)

    def attack(self, daftar_musuh):
        self.sisa_serang = LAMA_SERANG
        self.jeda_serang = JEDA_SERANG

        if self.titik_mouse:
            dx = self.titik_mouse[0] - self.hitbox.centerx
            dy = self.titik_mouse[1] - self.hitbox.centery
            panjang = math.hypot(dx, dy)
            if panjang > 0:
                self.serang_x = dx / panjang
                self.serang_y = dy / panjang

        self.titik_serang = (self.hitbox.centerx + self.serang_x * JARAK_SERANG,
                             self.hitbox.centery + self.serang_y * JARAK_SERANG)
        for m in daftar_musuh:
            jarak = math.hypot(m.hitbox.centerx - self.titik_serang[0],
                               m.hitbox.centery - self.titik_serang[1])
            if jarak <= RADIUS_SERANG + m.hitbox.w / 2:
                m.terima_damage(self.damage + self.bonus_damage)

    #  GAMBAR
    def draw(self, layar):
        if self.sisa_kebal > 0 and not self.mati and int(self.sisa_kebal * 20) % 2 == 0:
            return

        if self.gambar:
            gambar = self.gambar
            menghadap_kiri = self.hadap_x < 0
            if self.sisa_serang > 0:                     
                menghadap_kiri = self.serang_x < 0
            if menghadap_kiri:
                gambar = pygame.transform.flip(gambar, True, False)
            if self.mati:
                gambar = gambar.copy()
                gambar.fill((110, 110, 110), special_flags=pygame.BLEND_RGB_MULT)   # abu-abu
            layar.blit(gambar, gambar.get_rect(midbottom=(self.hitbox.centerx, self.hitbox.bottom + 2)))
        else:
            pygame.draw.rect(layar, (240, 220, 80), self.hitbox)

        if self.sisa_serang > 0 and self.titik_serang:
            kemajuan = 1 - self.sisa_serang / LAMA_SERANG          
            sudut = math.atan2(-self.serang_y, self.serang_x)       
            awal = sudut - 1.2 + kemajuan * 1.4
            kotak = pygame.Rect(0, 0, 110, 110)                     
            kotak.center = self.hitbox.center
            pygame.draw.arc(layar, (255, 255, 255), kotak, awal, awal + 1.0, 4)