"""
hud.py - HUD bergaya pixel art: HP, tas, timer, pesan, layar Cara Main, dialog bos,
dan layar menang / kalah. Semua digambar di kanvas kecil (lihat piksel.py) lalu diperbesar,
jadi otomatis tajam di 1280x720 maupun 1920x1080.
Fungsi yang dipanggil game:
    gambar_hud(layar, game)
    gambar_dialog_bos(layar, terpilih, opsi)
"""
import pygame
import piksel as P
from piksel import (INK, BATU_G, BATU_1, BATU_2, TULANG, REDUP, EMAS, EMAS_T, EMAS_G, MERAH, MERAH_G)
from barang import WARNA
from inventori import PULIH_RAMUAN, TAMBAH_KRISTAL

_jejak = {"nilai": None}
_pesan = {}
_akhir = {"state": None, "mulai": 0}


# ---------- bagian HUD ----------
def gambar_hp_bos(k, game):
    """Bar darah bos di atas layar (menempel di layar, tidak ikut peta). Mengembalikan y bawahnya."""
    bos = None
    for m in game.musuh:
        if getattr(m, "is_boss", False) and not m.mati:
            bos = m
            break
    if bos is None:
        return 0
    nama = str(bos.nama).upper()
    pw = max(150, P.lebar_teks(nama) + 20)
    px, py, ph = (P.W - pw) // 2, 29, 24
    P.panel(k, (px, py, pw, ph), MERAH_G, 235)
    P.teks(k, nama, P.W // 2, py + 4, TULANG, 1, "tengah", BATU_G)
    bx, by, bw, bh = px + 8, py + 14, pw - 16, 6
    P._isi(k, INK, bx, by, bw, bh)
    P._isi(k, MERAH_G, bx + 1, by + 1, bw - 2, bh - 2)
    isi = int((bw - 2) * max(0.0, min(1.0, bos.hp / bos.max_hp)))
    P._isi(k, MERAH, bx + 1, by + 1, isi, bh - 2)
    P._isi(k, (255, 140, 130), bx + 1, by + 1, isi, 1)
    return py + ph


def gambar_info_peta(k, game):
    nama = str(game.peta.data["nama"])
    lebar = max(P.lebar_teks(nama), P.lebar_teks("RUANG %d" % game.ruangan)) + 14
    P.panel(k, (6, 6, lebar, 25), alpha=225)
    P.teks(k, nama, 12, 11, EMAS_T, 1, bayangan=BATU_G)
    P.teks(k, "RUANG %d" % game.ruangan, 12, 20, REDUP, 1)


def gambar_waktu(k, game):
    total = max(0, int(game.sisa_waktu))
    isi = "%d:%02d" % (total // 60, total % 60)
    warna = TULANG
    if total < 60:
        warna = MERAH if (pygame.time.get_ticks() // 450) % 2 == 0 else (255, 160, 150)
    lebar = P.lebar_teks(isi, 2) + 16
    P.panel(k, ((P.W - lebar) // 2, 5, lebar, 21), alpha=230)
    P.teks(k, isi, P.W // 2, 5 + 4, warna, 2, "tengah", BATU_G)


def gambar_hp(k, game):
    p = game.pemain
    rasio = max(0.0, min(1.0, p.hp / p.max_hp)) if p.max_hp else 0.0
    if _jejak["nilai"] is None or _jejak["nilai"] < rasio:
        _jejak["nilai"] = rasio
    else:
        _jejak["nilai"] = max(rasio, _jejak["nilai"] - 0.004)
    px, py, pw, ph = 6, P.H - 36, 120, 30
    P.panel(k, (px, py, pw, ph), alpha=230)
    P.ikon_hati(k, px + 6, py + 6)
    bx, by, bw, bh = px + 17, py + 5, 96, 8
    P._isi(k, INK, bx, by, bw, bh)
    P._isi(k, MERAH_G, bx + 1, by + 1, bw - 2, bh - 2)
    dalam = bw - 2
    P._isi(k, (236, 170, 160), bx + 1, by + 1, int(dalam * _jejak["nilai"]), bh - 2)
    isi = int(dalam * rasio)
    P._isi(k, MERAH, bx + 1, by + 1, isi, bh - 2)
    P._isi(k, (255, 140, 130), bx + 1, by + 1, isi, 1)
    P.teks(k, "%d/%d" % (p.hp, p.max_hp), bx, py + 18, TULANG, 1, bayangan=BATU_G)
    P.ikon_pedang(k, bx + 56, py + 18)
    P.teks(k, "%d" % (p.damage + p.bonus_damage), bx + 67, py + 18, EMAS_T, 1, bayangan=BATU_G)


def gambar_tas(k, game):
    urutan = [("ramuan", "1"), ("kristal", "2"), ("kunci", "E")]
    uk, jr = 24, 4
    total = len(urutan) * uk + (len(urutan) - 1) * jr
    x0 = (P.W - total) // 2
    y0 = P.H - uk - 7
    P.panel(k, (x0 - 5, y0 - 5, total + 10, uk + 10), alpha=230)
    for i, (jenis, tombol) in enumerate(urutan):
        jumlah = game.tas.isi.get(jenis, 0)
        ada = jumlah > 0
        kt = (x0 + i * (uk + jr), y0, uk, uk)
        P.slot(k, kt, ada)
        P.ikon(k, jenis, kt[0] + uk // 2, kt[1] + 9, WARNA[jenis], ada)
        P.teks(k, tombol, kt[0] + 3, kt[1] + 3, EMAS if ada else BATU_2)
        if ada:
            P.teks(k, "x%d" % jumlah, kt[0] + uk - 3, kt[1] + uk - 10, TULANG, 1, "kanan", INK)


def gambar_petunjuk_bantuan(k):
    lw = P.lebar_teks("BANTUAN")
    x = P.W - 8 - lw
    P.teks(k, "BANTUAN", x, P.H - 16, REDUP, 1, bayangan=BATU_G)
    P.keycap(k, "H", x - 14, P.H - 18)


def _kotak_teks(k, baris, cy, warna, alpha=255):
    """Panel kecil berisi beberapa baris teks, ditengahkan. Alpha dipakai untuk fade."""
    lw = max(P.lebar_teks(b) for b in baris)
    w, h = lw + 16, 8 * len(baris) + 7
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    P.panel(s, (0, 0, w, h), alpha=235)
    for i, b in enumerate(baris):
        P.teks(s, b, w // 2, 4 + i * 8, warna, 1, "tengah", BATU_G)
    if alpha < 255:
        s.set_alpha(alpha)
    k.blit(s, ((P.W - w) // 2, cy))


def gambar_pesan(k, game, y=29):
    sekarang = pygame.time.get_ticks()
    if not game.pesan or sekarang >= game.waktu_pesan_habis:
        return
    kunci = (game.pesan, game.waktu_pesan_habis)
    if _pesan.get("kunci") != kunci:
        _pesan["kunci"] = kunci
        _pesan["mulai"] = sekarang
    masuk = min(1.0, (sekarang - _pesan["mulai"]) / 250)
    keluar = min(1.0, (game.waktu_pesan_habis - sekarang) / 350)
    a = int(255 * max(0.0, min(masuk, keluar)))
    baris = P.bungkus(str(game.pesan), (P.W - 40) // 6)
    _kotak_teks(k, baris, y, EMAS_T, a)


def gambar_petunjuk_teka_teki(k, game):
    tt = game.teka_teki
    if not tt or tt.selesai or game.ruangan != tt.ruangan:
        return
    baris = P.bungkus(str(tt.petunjuk()), (P.W - 40) // 6)
    h = 8 * len(baris) + 7
    _kotak_teks(k, baris, P.H - 24 - 10 - 8 - h, (240, 214, 140))


# ---------- layar Cara Main ----------
_KONTROL = [
    (["W", "A", "S", "D"], "JALAN"),
    (["SHIFT"], "DASH ATAU SPASI"),
    (["J"], "SERANG ATAU KLIK"),
    (["1"], "RAMUAN: HP +%d" % PULIH_RAMUAN),
    (["2"], "KRISTAL: DAMAGE +%d" % TAMBAH_KRISTAL),
    (["E"], "BUKA PINTU TERKUNCI"),
    (["R"], "MAIN DARI AWAL"),
    (["H"], "BUKA TUTUP BANTUAN"),
    (["ESC"], "JEDA (ATAU P)"),
]
_TUJUAN = [
    "Kalahkan semua monster di setiap ruangan.",
    "Injak tombol warna sesuai petunjuk di dinding untuk mendapat Kunci.",
    "Tiap 3 ruangan bersih, pintu bos terbuka.",
    "Kalahkan 3 bos sebelum waktu 10 menit habis.",
    "Tiap 2 ruangan bersih, HP maksimal bertambah.",
]


def gambar_bantuan_layar(k, tutup="TEKAN H UNTUK MENUTUP"):
    pw, ph = 410, 204
    px, py = (P.W - pw) // 2, (P.H - ph) // 2
    P.panel(k, (px, py, pw, ph), EMAS_G, 250, paku=True)
    P.teks(k, "CARA MAIN", P.W // 2, py + 10, EMAS_T, 2, "tengah", BATU_G)
    P._isi(k, EMAS_G, px + 14, py + 29, pw - 28, 1)

    kx = px + 14
    P.teks(k, "KONTROL", kx, py + 36, REDUP, 1)
    y = py + 48
    for tombol_list, ket in _KONTROL:
        x = kx
        for t in tombol_list:
            x += P.keycap(k, t, x, y) + 2
        P.teks(k, ket, kx + 56, y + 2, TULANG, 1)
        y += 14

    P._isi(k, BATU_1, px + 208, py + 36, 1, ph - 62)

    tx = px + 218
    P.teks(k, "TUJUAN", tx, py + 36, REDUP, 1)
    y = py + 49
    for i, isi in enumerate(_TUJUAN, 1):
        P._isi(k, INK, tx, y, 9, 9)
        P._isi(k, EMAS_G, tx + 1, y + 1, 7, 7)
        P.teks(k, str(i), tx + 2, y + 1, TULANG, 1)
        baris = P.bungkus(isi, 29)
        for j, b in enumerate(baris):
            P.teks(k, b, tx + 14, y + 1 + j * 9, TULANG, 1)
        y += max(9, 9 * len(baris)) + 5
    P.teks(k, tutup, P.W // 2, py + ph - 15, REDUP, 1, "tengah")


def gambar_bantuan(k, tutup="TEKAN H UNTUK MENUTUP"):
    P.gelapkan(k, 170)
    gambar_bantuan_layar(k, tutup)


# ---------- dialog masuk room bos ----------
def gambar_dialog_bos(layar, terpilih, opsi):
    P.atur(layar.get_size())
    k = P.kanvas()
    pw, ph = 230, 96
    px, py = (P.W - pw) // 2, (P.H - ph) // 2
    P.gelapkan(k, 130)
    P.panel(k, (px, py, pw, ph), MERAH, 248)
    P.teks(k, "PINTU BOS TERBUKA", P.W // 2, py + 10, MERAH, 1, "tengah", BATU_G)
    P._isi(k, MERAH_G, px + 14, py + 22, pw - 28, 1)
    P.teks(k, "MASUK ROOM BOS?", P.W // 2, py + 30, TULANG, 2, "tengah", BATU_G)
    n, lb, jarak = len(opsi), 62, 16
    x0 = (P.W - (n * lb + (n - 1) * jarak)) // 2
    for i, o in enumerate(opsi):
        P.tombol(k, x0 + i * (lb + jarak), py + 60, lb, 20, str(o), i == terpilih, pygame.time.get_ticks() / 1000.0)
    P.tampil(layar, k)


# ---------- layar menang / kalah ----------
_WARNA_MENANG = [(255, 236, 150), (255, 228, 130), (250, 208, 96), (240, 190, 70), (236, 172, 60), (224, 146, 46), (196, 112, 36)]
_WARNA_KALAH = [(255, 160, 150), (244, 120, 110), (230, 90, 86), (214, 64, 64), (190, 50, 56), (160, 40, 52), (120, 30, 48)]


def gambar_akhir(k, game):
    sekarang = pygame.time.get_ticks()
    if _akhir["state"] != game.state:
        _akhir["state"] = game.state
        _akhir["mulai"] = sekarang
    t = min(1.0, (sekarang - _akhir["mulai"]) / 900.0)
    menang = game.state == "tamat"
    P.gelapkan(k, int(150 * t))

    s = pygame.Surface((P.W, P.H), pygame.SRCALPHA)
    cy = P.H // 2
    garis = EMAS if menang else MERAH
    s.fill((12, 10, 20, 238), (0, cy - 50, P.W, 100))
    s.fill(garis, (0, cy - 50, P.W, 1))
    s.fill(garis, (0, cy + 49, P.W, 1))
    s.fill((garis[0] // 2, garis[1] // 2, garis[2] // 2), (0, cy - 47, P.W, 1))
    s.fill((garis[0] // 2, garis[1] // 2, garis[2] // 2), (0, cy + 46, P.W, 1))
    P.judul(s, "KAMU MENANG" if menang else "KAMU KALAH", P.W // 2, cy - 38, 4, 2,
            _WARNA_MENANG if menang else _WARNA_KALAH)
    if menang:
        total = int(game.sisa_waktu)
        ket = "KETIGA BOS TELAH DIKALAHKAN. SISA WAKTU %d:%02d" % (total // 60, total % 60)
    else:
        ket = (game.alasan_kalah or "Coba lagi").upper()
    P.teks(s, ket, P.W // 2, cy - 2, TULANG, 1, "tengah", BATU_G)
    if t >= 1.0:
        total_w = 10 + 4 + P.lebar_teks("MAIN LAGI") + 24 + 22 + 4 + P.lebar_teks("KELUAR")
        x = (P.W - total_w) // 2
        x += P.keycap(s, "R", x, cy + 22) + 4
        x += P.teks(s, "MAIN LAGI", x, cy + 24, TULANG, 1) + 24
        x += P.keycap(s, "ESC", x, cy + 22) + 4
        P.teks(s, "KELUAR", x, cy + 24, TULANG, 1)
    s.set_alpha(int(255 * t))
    k.blit(s, (0, 0))


# ---------- fungsi utama (dipanggil world_full2.py) ----------
def gambar_hud(layar, game):
    P.atur(layar.get_size())
    k = P.kanvas()
    gambar_info_peta(k, game)
    gambar_waktu(k, game)
    gambar_hp(k, game)
    gambar_tas(k, game)
    gambar_petunjuk_teka_teki(k, game)
    gambar_petunjuk_bantuan(k)
    bawah = gambar_hp_bos(k, game)
    gambar_pesan(k, game, bawah + 3 if bawah else 29)
    if game.lihat_bantuan:
        gambar_bantuan(k)
    if game.state in ("kalah", "tamat"):
        gambar_akhir(k, game)
    else:
        _akhir["state"] = None
    P.tampil(layar, k)