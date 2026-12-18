"""
menu.py - menu utama "Breakout" bergaya pixel art.
Isi: MULAI, CARA MAIN, KELUAR. Game berjalan layar penuh.
Fungsi yang dipanggil game:  jalankan_menu(layar, jam, fps=60)  ->  "mulai" atau "keluar"
"""
import math
import os
import random
import sys
import pygame
import piksel as P
import hud
import suara
from piksel import INK, TULANG, EMAS, EMAS_T, KAYU, KAYU_T

OPSI = ["MULAI", "CARA MAIN", "KELUAR"]

# Tata letak dirancang di kotak 426x240 lalu ditengahkan di kanvas (kanvas 1080p sedikit lebih besar)
DW, DH = 426, 240
BTN_W, BTN_H = 160, 20
Y_JUDUL, Y_SUB, Y_GARIS, Y_BTN, JARAK_BTN = 22, 74, 90, 102, 24
WARNA_JUDUL = [(255, 238, 156), (255, 230, 134), (250, 210, 98), (242, 192, 72), (238, 174, 60),
               (226, 148, 46), (198, 114, 36)]
SEMBUNYI = (100, 92, 140)


# ---------- latar, vignette, obor, bara ----------
def _buat_latar(lw, lh):
    cw, ch = int(lw * 1.1) + 2, int(lh * 1.1) + 2
    gambar = None
    dasar = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    for jalur in (os.path.join(dasar, "assets", "maps", "map1.png"),
                  os.path.join("assets", "maps", "map1.png")):
        try:
            gambar = pygame.image.load(jalur).convert()
            break
        except Exception:
            pass
    if gambar is not None:
        iw, ih = gambar.get_size()
        s = max(cw / iw, ch / ih)
        gambar = pygame.transform.smoothscale(gambar, (int(iw * s) + 1, int(ih * s) + 1))
        x0, y0 = (gambar.get_width() - cw) // 2, (gambar.get_height() - ch) // 2
        sub = gambar.subsurface((x0, y0, cw, ch)).copy()
        kecil = pygame.transform.smoothscale(sub, (cw // 2, ch // 2))   # bikin tampak berpiksel
        sub = pygame.transform.scale(kecil, (cw, ch))
    else:
        sub = pygame.Surface((cw, ch))
        for yy in range(ch):
            sub.fill((24 + 8 * yy // ch, 20 + 6 * yy // ch, 38), (0, yy, cw, 1))
        for by in range(0, ch, 14):
            sub.fill((34, 30, 50), (0, by, cw, 1))
            for bx in range(-(by // 14 % 2) * 12, cw, 24):
                sub.fill((34, 30, 50), (bx, by, 1, 14))
    gelap = pygame.Surface((cw, ch))
    gelap.fill((10, 8, 22))
    gelap.set_alpha(190)
    sub.blit(gelap, (0, 0))
    return sub


def _buat_vignette(lw, lh):
    s = pygame.Surface((lw, lh), pygame.SRCALPHA)
    for i, a in enumerate([200, 150, 105, 66, 34, 0]):
        pygame.draw.rect(s, (4, 3, 10, a), (i * 9, i * 9, lw - 2 * i * 9, lh - 2 * i * 9),
                         border_radius=max(0, 34 - i * 5))
    return s


def _buat_glow():
    s = pygame.Surface((96, 96), pygame.SRCALPHA)
    for r, a in [(46, 8), (37, 12), (27, 18), (18, 26), (10, 36)]:
        pygame.draw.circle(s, (255, 150, 60, a), (48, 48), r)
    return s


_API = [
    ["....r....", "...ror...", "...roor..", "..roooor.", "..rooyor.", ".rooyyoor",
     ".rooyyoor", ".roooyoor", "..roooor.", "...rrrr.."],
    [".....r...", "....ror..", "...rooor.", "..roooor.", ".rooyoor.", ".rooyyoor",
     ".roooyoor", ".roooyoor", "..roooor.", "...rrrr.."],
]
_PAL_API = {"r": (214, 76, 40), "o": (255, 156, 48), "y": (255, 226, 120)}


def _obor(k, cx, y, t, glow, fase):
    frame = _API[int(t * 7 + fase) % 2]
    g = glow
    g.set_alpha(int(190 + 60 * math.sin(t * 9 + fase)))
    k.blit(g, (cx - 48, y + 2 - 48))
    P.sprite(k, frame, _PAL_API, cx - 4, y)
    # penahan logam dan batang kayu
    P._isi(k, INK, cx - 6, y + 10, 13, 6)
    P._isi(k, (112, 104, 138), cx - 5, y + 11, 11, 4)
    P._isi(k, (150, 142, 176), cx - 5, y + 11, 11, 1)
    P._isi(k, INK, cx - 3, y + 16, 7, 26)
    P._isi(k, KAYU, cx - 2, y + 16, 5, 25)
    P._isi(k, KAYU_T, cx - 2, y + 16, 1, 25)


class Bara:
    def __init__(self, lw, lh):
        self.lw, self.lh = lw, lh
        self.reset(True)

    def reset(self, awal=False):
        r = random.random
        self.x = r() * self.lw
        self.y = r() * self.lh if awal else self.lh + r() * 10
        self.v = 4 + r() * 10
        self.fase = r() * 6.28
        self.sway = 2 + r() * 5
        self.warna = random.choice([(255, 170, 60), (255, 210, 100), (240, 120, 50)])
        self.besar = 2 if r() < 0.18 else 1

    def gerak(self, dt):
        self.y -= self.v * dt
        self.fase += dt * 1.5
        if self.y < -4:
            self.reset()

    def gambar(self, k, t):
        tw = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 3 + self.fase * 2))
        c = tuple(int(v * tw) for v in self.warna)
        k.fill(c, (int(self.x + math.sin(self.fase) * self.sway), int(self.y), self.besar, self.besar),
               special_flags=pygame.BLEND_RGB_ADD)


class Aset:
    """Semua gambar yang bergantung ukuran kanvas. Dibuat ulang saat resolusi berganti."""

    def __init__(self):
        self.lw, self.lh = P.W, P.H
        self.latar = _buat_latar(self.lw, self.lh)
        self.vignette = _buat_vignette(self.lw, self.lh)
        self.glow = _buat_glow()
        self.bara = [Bara(self.lw, self.lh) for _ in range(40)]


# ---------- tata letak ----------
def _asal():
    return (P.W - DW) // 2, (P.H - DH) // 2


def _kotak_opsi(i):
    ox, oy = _asal()
    return pygame.Rect(ox + (DW - BTN_W) // 2, oy + Y_BTN + JARAK_BTN * i, BTN_W, BTN_H)


def _gambar_judul(k, t):
    ox, oy = _asal()
    cx = P.W // 2
    P.judul(k, "BREAKOUT", cx, oy + Y_JUDUL, 6, 2, WARNA_JUDUL)
    P.teks(k, "KABUR DARI DUNGEON", cx, oy + Y_SUB, EMAS, 1, "tengah", None, 3)
    y = oy + Y_GARIS
    P._isi(k, (170, 112, 42), cx - 62, y + 1, 52, 1)
    P._isi(k, (170, 112, 42), cx + 11, y + 1, 52, 1)
    for dx, dy in ((0, 0), (-1, 1), (1, 1), (0, 2), (0, 1)):
        P._isi(k, EMAS, cx + dx, y + dy, 1, 1)


# ---------- program menu ----------
def jalankan_menu(layar, jam, fps=60):
    P.atur(layar.get_size())
    aset = Aset()
    suara.mulai_musik_menu()

    pilihan, mode = 0, "menu"
    mulai_ticks = pygame.time.get_ticks()
    keluar_mulai = None
    hasil = None

    def pilih(i):
        nonlocal mode, keluar_mulai, hasil
        if OPSI[i] == "MULAI":
            keluar_mulai = pygame.time.get_ticks()
            suara.henti_musik(500)
        elif OPSI[i] == "CARA MAIN":
            mode = "bantuan"
        else:
            hasil = "keluar"

    while True:
        dt = min(0.05, jam.tick(fps) / 1000.0)
        t = (pygame.time.get_ticks() - mulai_ticks) / 1000.0

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if keluar_mulai is not None:
                continue
            if mode == "bantuan":
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE, pygame.K_h):
                    mode = "menu"
                elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    mode = "menu"
                continue
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_UP, pygame.K_w):
                    pilihan = (pilihan - 1) % len(OPSI)
                elif e.key in (pygame.K_DOWN, pygame.K_s):
                    pilihan = (pilihan + 1) % len(OPSI)
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_j):
                    pilih(pilihan)
                elif e.key == pygame.K_ESCAPE:
                    hasil = "keluar"
            elif e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                if e.type == pygame.MOUSEBUTTONDOWN and e.button != 1:
                    continue
                pos = P.ke_kanvas(e.pos)
                for i in range(len(OPSI)):
                    if _kotak_opsi(i).collidepoint(pos):
                        pilihan = i
                        if e.type == pygame.MOUSEBUTTONDOWN:
                            pilih(i)
                        break

        if hasil == "keluar":
            suara.henti_musik(200)
            return "keluar"

        # ----- gambar di kanvas kecil, lalu diperbesar -----
        k = P.kanvas(False)
        lat = aset.latar
        sx, sy = lat.get_width() - P.W, lat.get_height() - P.H
        k.blit(lat, (0, 0), (int(sx / 2 + math.sin(t * 0.25) * sx / 2.4),
                             int(sy / 2 + math.cos(t * 0.21) * sy / 2.4), P.W, P.H))
        ox, oy = _asal()
        _obor(k, ox + 75, oy + 96, t, aset.glow, 0.0)
        _obor(k, ox + 351, oy + 96, t, aset.glow, 1.3)
        for b in aset.bara:
            b.gerak(dt)
            b.gambar(k, t)
        k.blit(aset.vignette, (0, 0))

        if mode == "menu":
            _gambar_judul(k, t)
            for i in range(len(OPSI)):
                r = _kotak_opsi(i)
                P.tombol(k, r.x, r.y, r.w, r.h, OPSI[i], i == pilihan, t)
            petunjuk = "W/S ATAU PANAH: PILIH   ENTER: OK"
            P.teks(k, petunjuk, P.W // 2, P.H - 11, SEMBUNYI, 1, "tengah")
            P.teks(k, "PYTHON + PYGAME", 6, P.H - 11, SEMBUNYI, 1)
            P.teks(k, "V1.0", P.W - 6, P.H - 11, SEMBUNYI, 1, "kanan")
        else:
            hud.gambar_bantuan(k, "TEKAN ESC ATAU ENTER UNTUK KEMBALI")

        layar.fill((0, 0, 0))
        P.tampil(layar, k)

        sekarang = pygame.time.get_ticks()
        alpha = 0
        masuk = (sekarang - mulai_ticks) / 800.0
        if masuk < 1:
            alpha = int(255 * (1 - masuk))
        if keluar_mulai is not None:
            ke = (sekarang - keluar_mulai) / 500.0
            alpha = max(alpha, int(255 * min(1.0, ke)))
            if ke >= 1:
                return "mulai"
        if alpha > 0:
            fade = pygame.Surface(layar.get_size())
            fade.set_alpha(alpha)
            layar.blit(fade, (0, 0))
        pygame.display.flip()