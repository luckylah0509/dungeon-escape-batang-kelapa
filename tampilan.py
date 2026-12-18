import os
import math
import pygame

FOLDER = os.path.dirname(os.path.abspath(__file__))



#  NAMA FILE GAMBAR (ubah di sini kalau nama file kalian berbeda)

GAMBAR_MONSTER = {'slime1': 'slime.png', 'slime2': 'slime.png', 'knight': 'slime.png'}
WARNA_MONSTER = {'slime1': (255, 140, 140), 'slime2': (150, 255, 150), 'knight': (150, 170, 255)}

GAMBAR_BOS = {
    'skeleton': {'folder': 'skeleton', 'diam': 'Skeleton_Idle.png', 'jalan': 'Skeleton_Move.png',
                 'serang': 'Skeleton_Idle.png'},
    'witch':    {'folder': 'witch', 'diam': 'Witch_Doctor_Idle.png', 'jalan': 'Witch_Doctor_Move.png',
                 'serang': 'Witch_Doctor_Skill.png'},
    'kucing':   {'folder': 'cat', 'diam': 'cat_idle.png', 'jalan': 'cat_move.png',
                 'serang': 'cat_shooting.png'},
}
TINGGI_BOS = {'skeleton': 72, 'witch': 72, 'kucing': 86}


ANIMASI_STATE = {
    'jalan': 'jalan', 'dash': 'jalan',              
    'pukul': 'serang', 'rapal': 'serang',            
    'tembak': 'serang', 'cakar': 'serang',
}




simpanan = {}
font_simpanan = {}


def font(besar):
    if besar not in font_simpanan:
        font_simpanan[besar] = pygame.font.SysFont(None, besar)
    return font_simpanan[besar]


def ubah_tinggi(gambar, tinggi):
    """Buang bagian transparan, lalu ubah tinggi gambar (lebar ikut menyesuaikan)."""
    gambar = gambar.subsurface(gambar.get_bounding_rect()).copy()
    lebar = round(gambar.get_width() * tinggi / gambar.get_height())
    return pygame.transform.scale(gambar, (lebar, tinggi))


def gambar_monster_dari_file(jenis):
    if jenis in simpanan:
        return simpanan[jenis]
    jalur = os.path.join(FOLDER, "assets", "enemies", GAMBAR_MONSTER[jenis])
    gambar = None
    if os.path.exists(jalur):
        gambar = ubah_tinggi(pygame.image.load(jalur).convert_alpha(), 42)
        gambar.fill(WARNA_MONSTER[jenis], special_flags=pygame.BLEND_RGB_MULT)   # diwarnai
    simpanan[jenis] = gambar
    return gambar


def bersihkan(gambar):
    """Buang piksel yang nyaris transparan (sisa tepi sprite sheet) supaya tidak jadi garis."""
    topeng = pygame.mask.from_surface(gambar, 40)
    bersih = pygame.Surface(gambar.get_size(), pygame.SRCALPHA)
    topeng.to_surface(bersih, setsurface=gambar, unsetcolor=(0, 0, 0, 0))
    return bersih


def potong_sheet(jalur, tinggi):
    """Sprite sheet -> daftar baris, tiap baris daftar gambar (kotak 128 x 128)."""
    sheet = pygame.image.load(jalur).convert_alpha()
    baris_baris = []
    for baris in range(sheet.get_height() // 128):
        satu_baris = []
        for kolom in range(sheet.get_width() // 128):
            kotak = sheet.subsurface((kolom * 128, baris * 128, 128, 128))
            kotak = bersihkan(kotak)
            if kotak.get_bounding_rect().w > 0:                  # lewati kotak kosong
                satu_baris.append(ubah_tinggi(kotak, tinggi))
        baris_baris.append(satu_baris)
    return baris_baris


def animasi_bos_dari_file(jenis):
    """Hasil: {'diam': baris_baris, 'jalan': ..., 'serang': ...}. Kosong kalau file tidak ada."""
    if jenis in simpanan:
        return simpanan[jenis]
    info = GAMBAR_BOS[jenis]
    animasi = {}
    for nama in ('diam', 'jalan', 'serang'):
        jalur = os.path.join(FOLDER, "assets", "bosses", info['folder'], info[nama])
        if os.path.exists(jalur):
            animasi[nama] = potong_sheet(jalur, TINGGI_BOS[jenis])
    simpanan[jenis] = animasi
    return animasi

def jadi_putih(gambar):
    """Gambar putih (untuk kedip saat kena pukul)."""
    putih = gambar.copy()
    topeng = pygame.mask.from_surface(gambar, 127)          # hanya bagian yang jelas terlihat
    lapis = topeng.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 255))
    lapis = lapis.convert()
    putih.blit(lapis, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
    return putih


def bayangan(layar, x, y, lebar):
    kotak = pygame.Rect(0, 0, lebar, lebar // 3)
    kotak.center = (x, y)
    pygame.draw.ellipse(layar, (20, 20, 25), kotak)


def bar_nyawa(layar, x, y, lebar, hp, max_hp):
    pygame.draw.rect(layar, (0, 0, 0), (x, y, lebar, 5))
    pygame.draw.rect(layar, (255, 40, 40), (x, y, int(lebar * max(hp, 0) / max_hp), 5))


def tulis(layar, teks, besar, warna, titik):
    t = font(besar).render(teks, True, warna)
    layar.blit(t, t.get_rect(midbottom=titik))

def gambar_musuh(layar, m):
    bayangan(layar, m.hitbox.centerx, m.hitbox.bottom, m.ukuran)
    gambar = gambar_monster_dari_file(m.jenis)
    baru_kena = pygame.time.get_ticks() - m.waktu_kena < 120
    if gambar:
        if m.hadap_kiri:
            gambar = pygame.transform.flip(gambar, True, False)
        if baru_kena:
            gambar = jadi_putih(gambar)
        kotak = gambar.get_rect(midbottom=(m.hitbox.centerx, m.hitbox.bottom + 2))
        layar.blit(gambar, kotak)
        atas = kotak.top
    else:
        pygame.draw.rect(layar, m.warna, m.hitbox)
        atas = m.hitbox.top
    bar_nyawa(layar, m.hitbox.x, atas - 8, m.ukuran, m.hp, m.max_hp)


def gambar_tanda_serangan(layar, bos):
    """Peringatan sebelum bos menyerang."""
    tengah = bos.hitbox.center
    if bos.state == "tanda_dash":                    # garis merah arah dash skeleton
        ujung = (tengah[0] + math.cos(bos.arah_dash) * 270,
                 tengah[1] + math.sin(bos.arah_dash) * 270)
        pygame.draw.line(layar, (150, 20, 20), tengah, ujung, bos.ukuran)
        pygame.draw.line(layar, (255, 60, 60), tengah, ujung, 3)
    if bos.state in ("pukul", "cakar") and bos.hitung < 24:   # lingkaran jangkauan pukulan
        pygame.draw.circle(layar, (255, 60, 60), tengah, 85, 3)
    if bos.state == "rapal":                         # lingkaran ungu witch membaca mantra
        pygame.draw.circle(layar, (170, 90, 255), tengah, 15 + bos.hitung, 3)


def frame_bos(bos):
    """Pilih gambar bos sesuai state, arah, dan waktu."""
    animasi = animasi_bos_dari_file(bos.jenis)
    nama = ANIMASI_STATE.get(bos.state, 'diam')
    if nama not in animasi:
        nama = 'diam'
    if nama not in animasi:
        return None
    baris_baris = animasi[nama]

    if len(baris_baris) >= 4:
        # sheet 4 baris arah: 0 bawah, 1 kiri, 2 kanan, 3 atas
        dx, dy = math.cos(bos.arah), math.sin(bos.arah)
        if abs(dx) > abs(dy):
            baris = baris_baris[2] if dx > 0 else baris_baris[1]
        else:
            baris = baris_baris[0] if dy > 0 else baris_baris[3]
    else:
        baris = baris_baris[0]

    nomor = (pygame.time.get_ticks() // 120) % len(baris)       # ganti gambar tiap 0,12 detik
    gambar = baris[nomor]
    if len(baris_baris) < 4 and bos.hadap_kiri:                 # sheet 1 baris: dibalik
        gambar = pygame.transform.flip(gambar, True, False)
    return gambar


def gambar_bos(layar, bos):
    if bos.mati:
        return
    gambar_tanda_serangan(layar, bos)
    bayangan(layar, bos.hitbox.centerx, bos.hitbox.bottom, int(bos.ukuran * 1.4))

    gambar = frame_bos(bos)
    baru_kena = pygame.time.get_ticks() - bos.waktu_kena < 120
    if gambar:
        if baru_kena:
            gambar = jadi_putih(gambar)
        kotak = gambar.get_rect(midbottom=(bos.hitbox.centerx, bos.hitbox.bottom + 4))
        layar.blit(gambar, kotak)
    else:
        kotak = bos.hitbox
        pygame.draw.rect(layar, bos.warna, bos.hitbox)

    # tulisan di atas kepala
    if bos.state in ("pukul", "tanda_dash", "rapal", "cakar"):
        tulis(layar, "!", 40, (255, 60, 60), (kotak.centerx, kotak.top - 2))
    if bos.state == "capek":
        tulis(layar, "lelah...", 20, (180, 200, 255), (kotak.centerx, kotak.top - 2))

    for p in bos.peluru:
        if p.jenis == "racun":
            warna = (120, 255, 100)
        else:
            warna = (255, 230, 90)
        pygame.draw.circle(layar, warna, (int(p.x), int(p.y)), p.besar)

    # bar darah dan nama bos digambar di hud.py (menempel di layar, bukan di peta)