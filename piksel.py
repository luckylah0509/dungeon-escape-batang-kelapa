"""
piksel.py - perkakas kecil untuk menggambar UI bergaya pixel art.

Cara kerjanya: semua UI digambar di kanvas kecil (426 x 240) lalu diperbesar
3x tanpa penghalusan (nearest neighbour). Hasilnya piksel UI selalu tajam dan
seragam, mirip game dungeon pixel pada umumnya. Font 5x7 ditanam di file ini,
jadi tidak perlu file font atau instalasi apa pun.
"""
import pygame

# ---------------- ukuran kanvas (menyesuaikan resolusi layar) ----------------
# 1280x720  -> kanvas 426x240, tiap piksel jadi 3x3 (1278 px, ditengahkan)
# 1920x1080 -> kanvas 480x270, tiap piksel jadi 4x4 (pas 1920x1080)
SKALA, W, H = 3, 426, 240
OFFSET_X, OFFSET_Y = 1, 0
_ukuran_layar = None


def atur(ukuran):
    """Sesuaikan kanvas dengan ukuran layar. Aman dipanggil tiap frame."""
    global SKALA, W, H, OFFSET_X, OFFSET_Y, _ukuran_layar
    ukuran = tuple(ukuran)
    if ukuran == _ukuran_layar:
        return
    lw, lh = ukuran
    if lh >= 1000:
        W, H, SKALA = 480, 270, 4
    else:
        W, H, SKALA = 426, 240, 3
    OFFSET_X = (lw - W * SKALA) // 2
    OFFSET_Y = (lh - H * SKALA) // 2
    _ukuran_layar = ukuran


atur((1280, 720))

# ---------------- palet (sedikit warna, dipakai berulang) ----------------
INK = (16, 13, 24)
BATU_G = (20, 17, 30)       # batu paling gelap
BATU_0 = (30, 26, 42)       # isi panel
BATU_1 = (52, 46, 72)
BATU_2 = (92, 84, 118)      # sisi terang
TULANG = (232, 220, 196)    # teks utama
REDUP = (150, 140, 160)
EMAS = (240, 190, 70)
EMAS_T = (255, 228, 130)
EMAS_G = (160, 100, 38)
MERAH = (214, 64, 64)
MERAH_G = (120, 30, 48)
HIJAU = (96, 196, 96)
KAYU = (110, 70, 40)
KAYU_T = (160, 106, 58)

# ---------------- font bitmap 5x7 ----------------
_G = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####",
    "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.####",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "####./....#/....#/.###./....#/....#/####.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": ".###./#..../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./..#../.#.../.#.../.#...",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/....#/.###.",
    ".": "...../...../...../...../...../.##../.##..",
    ",": "...../...../...../...../.##../..#../.#...",
    ":": "...../.##../.##../...../.##../.##../.....",
    ";": "...../.##../.##../...../.##../..#../.#...",
    "!": "..#../..#../..#../..#../..#../...../..#..",
    "?": ".###./#...#/....#/...#./..#../...../..#..",
    "-": "...../...../...../#####/...../...../.....",
    "+": "...../..#../..#../#####/..#../..#../.....",
    "/": "....#/....#/...#./..#../.#.../#..../#....",
    "(": "...#./..#../.#.../.#.../.#.../..#../...#.",
    ")": ".#.../..#../...#./...#./...#./..#../.#...",
    "'": "..#../..#../.#.../...../...../...../.....",
    "%": "##..#/##..#/...#./..#../.#.../#..##/#..##",
    "=": "...../...../#####/...../#####/...../.....",
    ">": "#..../.#.../..#../...#./..#../.#.../#....",
    "<": "....#/...#./..#../.#.../..#../...#./....#",
    "_": "...../...../...../...../...../...../#####",
    "*": "...../#.#.#/.###./#####/.###./#.#.#/.....",
}
_ADV_SPASI = 4

_cache_huruf = {}


def _huruf(ch, warna, skala):
    kunci = (ch, warna, skala)
    s = _cache_huruf.get(kunci)
    if s is None:
        pola = _G.get(ch, _G["?"]).split("/")
        s = pygame.Surface((5 * skala, 7 * skala), pygame.SRCALPHA)
        for cy, baris in enumerate(pola):
            for cx, c in enumerate(baris):
                if c == "#":
                    s.fill(warna, (cx * skala, cy * skala, skala, skala))
        _cache_huruf[kunci] = s
    return s


def lebar_teks(isi, skala=1, jarak=0):
    total = 0
    for ch in isi.upper():
        total += (_ADV_SPASI if ch == " " else 6) * skala + jarak
    return max(0, total - skala - jarak)


def teks(k, isi, x, y, warna=TULANG, skala=1, rata="kiri", bayangan=None, jarak=0):
    """Gambar teks di kanvas k. Mengembalikan lebar teks (dalam piksel kanvas)."""
    isi = str(isi).upper()
    lebar = lebar_teks(isi, skala, jarak)
    if rata == "tengah":
        x -= lebar // 2
    elif rata == "kanan":
        x -= lebar
    if bayangan:
        teks(k, isi, x, y + skala, bayangan, skala, "kiri", None, jarak)
    cx = x
    for ch in isi:
        if ch == " ":
            cx += _ADV_SPASI * skala + jarak
            continue
        k.blit(_huruf(ch, warna, skala), (cx, y))
        cx += 6 * skala + jarak
    return lebar


def bungkus(isi, maks_char):
    """Bungkus teks menjadi baris-baris selebar maks_char karakter."""
    baris, sekarang = [], ""
    for kata in isi.upper().split():
        if sekarang and len(sekarang) + 1 + len(kata) > maks_char:
            baris.append(sekarang)
            sekarang = kata
        else:
            sekarang = (sekarang + " " + kata).strip()
    if sekarang:
        baris.append(sekarang)
    return baris


# ---------------- kanvas ----------------
_kanvas = {}
_besar = {}


def kanvas(transparan=True):
    """Kanvas kerja (dipakai ulang tiap frame supaya hemat memori)."""
    kunci = (W, H, transparan)
    k = _kanvas.get(kunci)
    if k is None:
        k = pygame.Surface((W, H), pygame.SRCALPHA if transparan else 0)
        _kanvas[kunci] = k
    if transparan:
        k.fill((0, 0, 0, 0))
    return k


def tampil(layar, k):
    """Perbesar kanvas (SKALA x) tanpa penghalusan lalu tempel ke layar."""
    atur(layar.get_size())
    alpha = bool(k.get_flags() & pygame.SRCALPHA)
    kunci = (W, H, alpha)
    if kunci not in _besar:
        _besar[kunci] = pygame.Surface((W * SKALA, H * SKALA), pygame.SRCALPHA if alpha else 0)
    besar = _besar[kunci]
    pygame.transform.scale(k, (W * SKALA, H * SKALA), besar)
    layar.blit(besar, (OFFSET_X, OFFSET_Y))


def ke_kanvas(pos_layar):
    """Ubah koordinat layar (mouse) menjadi koordinat kanvas."""
    return ((pos_layar[0] - OFFSET_X) // SKALA, (pos_layar[1] - OFFSET_Y) // SKALA)


# ---------------- bentuk dasar ----------------
def _isi(k, warna, x, y, w, h):
    if w > 0 and h > 0:
        k.fill(warna, (x, y, w, h))


def panel(k, kotak, aksen=None, alpha=232, paku=False):
    """Panel batu: sudut terpotong, sisi terang di atas-kiri, gelap di bawah-kanan."""
    x, y, w, h = kotak
    _isi(k, BATU_0 + (alpha,), x + 1, y + 1, w - 2, h - 2)
    # garis luar (sudut dipotong 1 piksel)
    _isi(k, INK, x + 1, y, w - 2, 1)
    _isi(k, INK, x + 1, y + h - 1, w - 2, 1)
    _isi(k, INK, x, y + 1, 1, h - 2)
    _isi(k, INK, x + w - 1, y + 1, 1, h - 2)
    # bevel
    _isi(k, BATU_2, x + 2, y + 1, w - 4, 1)
    _isi(k, BATU_2, x + 1, y + 2, 1, h - 4)
    _isi(k, BATU_G, x + 2, y + h - 2, w - 4, 1)
    _isi(k, BATU_G, x + w - 2, y + 2, 1, h - 4)
    if aksen:
        _isi(k, aksen, x + 4, y + 3, w - 8, 1)
        _isi(k, aksen, x + 4, y + h - 4, w - 8, 1)
        _isi(k, aksen, x + 3, y + 4, 1, h - 8)
        _isi(k, aksen, x + w - 4, y + 4, 1, h - 8)
    if paku:
        for px, py in ((x + 3, y + 3), (x + w - 5, y + 3), (x + 3, y + h - 5), (x + w - 5, y + h - 5)):
            _isi(k, EMAS_G, px, py, 2, 2)
            _isi(k, EMAS_T, px, py, 1, 1)


def slot(k, kotak, aktif=False):
    """Kotak inventori yang tampak 'masuk' ke dalam panel."""
    x, y, w, h = kotak
    _isi(k, INK, x, y, w, h)
    _isi(k, BATU_G + (240,), x + 1, y + 1, w - 2, h - 2)
    _isi(k, INK, x + 1, y + 1, w - 2, 1)
    _isi(k, INK, x + 1, y + 1, 1, h - 2)
    _isi(k, BATU_1, x + 1, y + h - 2, w - 2, 1)
    _isi(k, BATU_1, x + w - 2, y + 1, 1, h - 2)
    if aktif:
        _isi(k, EMAS_G, x, y, w, 1)
        _isi(k, EMAS_G, x, y + h - 1, w, 1)
        _isi(k, EMAS_G, x, y, 1, h)
        _isi(k, EMAS_G, x + w - 1, y, 1, h)


def keycap(k, label, x, y):
    """Gambar tombol keyboard kecil. Mengembalikan lebarnya."""
    lw = lebar_teks(label)
    w = lw + 5
    _isi(k, INK, x, y, w, 11)
    _isi(k, BATU_2, x + 1, y + 1, w - 2, 8)
    _isi(k, BATU_1, x + 1, y + 9, w - 2, 1)
    _isi(k, (130, 122, 156), x + 1, y + 1, w - 2, 1)
    teks(k, label, x + 3, y + 2, TULANG, 1, bayangan=BATU_G)
    return w


def sprite(k, baris, pal, x, y):
    for cy, b in enumerate(baris):
        for cx, c in enumerate(b):
            if c != "." and c in pal:
                k.fill(pal[c], (x + cx, y + cy, 1, 1))


# ---------------- ikon ----------------
_POTION = [
    "...ccc...",
    "...oho...",
    "...ogo...",
    "..oggho..",
    ".oggggho.",
    ".ogggggo.",
    ".ogggggo.",
    ".oggggdo.",
    "..ooooo..",
]
_CRYSTAL = [
    "....o....",
    "...ohgo..",
    "..ohgggo.",
    ".ohggggdo",
    "ohgggggdo",
    ".ogggggdo",
    "..oggddo.",
    "...ogdo..",
    "....o....",
]
_KEY = [
    ".ooo.......",
    "ogggo......",
    "og.goooooo.",
    "ogggggggggo",
    ".ooo.ogogoo",
    ".....oo.oo.",
]


def _warna_ikon(dasar, aktif):
    if not aktif:
        return {"o": (40, 36, 56), "g": (70, 64, 90), "d": (56, 50, 74), "h": (90, 84, 112), "c": (60, 54, 70)}
    terang = tuple(min(255, c + 90) for c in dasar)
    gelap = tuple(int(c * 0.6) for c in dasar)
    return {"o": INK, "g": dasar, "d": gelap, "h": terang, "c": KAYU_T}


def ikon(k, jenis, cx, cy, dasar, aktif=True):
    pal = _warna_ikon(dasar, aktif)
    if jenis == "ramuan":
        sprite(k, _POTION, pal, cx - 4, cy - 4)
    elif jenis == "kristal":
        sprite(k, _CRYSTAL, pal, cx - 4, cy - 4)
    else:
        sprite(k, _KEY, pal, cx - 5, cy - 3)


def ikon_hati(k, x, y, warna=MERAH):
    gelap = tuple(int(c * 0.55) for c in warna)
    baris = [".oo.oo.", "ohggggo", "oggggdo", ".ogggo.", "..odo..", "...o..."]
    sprite(k, baris, {"o": INK, "g": warna, "d": gelap, "h": (255, 200, 190)}, x, y)


def ikon_pedang(k, x, y):
    for px, py, c in ((6, 0, TULANG), (5, 1, TULANG), (4, 2, TULANG), (3, 3, EMAS), (2, 2, EMAS),
                      (4, 4, EMAS), (2, 4, KAYU_T), (1, 5, KAYU_T), (0, 6, EMAS)):
        k.fill(c, (x + px, y + py, 1, 1))


_lapis = {}


def gelapkan(k, alpha=150):
    """Lapisi seluruh kanvas dengan hitam transparan."""
    kunci = (W, H, alpha)
    s = _lapis.get(kunci)
    if s is None:
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, alpha))
        _lapis[kunci] = s
    k.blit(s, (0, 0))


# ---------------- tombol menu ----------------
def tombol(k, x, y, w, h, isi, aktif, t=0.0, panah=True):
    """Tombol batu. Yang dipilih berwarna kayu emas dengan panah di kiri dan kanan."""
    if aktif:
        _isi(k, EMAS, x, y, w, h)
        _isi(k, (120, 80, 36), x + 1, y + 1, w - 2, h - 2)
        _isi(k, (172, 122, 52), x + 1, y + 1, w - 2, 1)
        _isi(k, (84, 52, 26), x + 1, y + h - 3, w - 2, 2)
        warna, bayang = EMAS_T, (50, 30, 16)
        if panah:
            g = 1 if (t * 5) % 2 < 1 else 0
            teks(k, ">", x - 9 + g, y + (h - 7) // 2, EMAS)
            teks(k, "<", x + w + 4 - g, y + (h - 7) // 2, EMAS)
    else:
        _isi(k, INK, x, y, w, h)
        _isi(k, (62, 56, 88), x + 1, y + 1, w - 2, h - 2)
        _isi(k, (100, 92, 128), x + 1, y + 1, w - 2, 1)
        _isi(k, (38, 34, 54), x + 1, y + h - 3, w - 2, 2)
        warna, bayang = TULANG, (24, 20, 36)
    teks(k, isi, x + w // 2, y + (h - 14) // 2, warna, 2, "tengah", bayang)


# ---------------- judul besar berwarna bertingkat ----------------
_cache_judul = {}


def _huruf_baris(ch, warna_baris, skala):
    kunci = (ch, tuple(warna_baris), skala)
    s = _cache_judul.get(kunci)
    if s is None:
        pola = _G.get(ch, _G["?"]).split("/")
        s = pygame.Surface((5 * skala, 7 * skala), pygame.SRCALPHA)
        for cy, baris in enumerate(pola):
            for cx, c in enumerate(baris):
                if c == "#":
                    s.fill(warna_baris[cy], (cx * skala, cy * skala, skala, skala))
        _cache_judul[kunci] = s
    return s


def judul(k, isi, cx, y, skala, jarak, warna_baris, bayang=(16, 13, 24)):
    """Teks besar: tiap baris piksel huruf punya warna sendiri (gradasi), plus bayangan."""
    isi = isi.upper()
    x = cx - lebar_teks(isi, skala, jarak) // 2
    off = max(1, skala // 3)
    for lewat in (0, 1):
        px = x
        for ch in isi:
            if ch == " ":
                px += _ADV_SPASI * skala + jarak
                continue
            if lewat == 0:
                k.blit(_huruf_baris(ch, (bayang,) * 7, skala), (px + off, y + off))
            else:
                k.blit(_huruf_baris(ch, warna_baris, skala), (px, y))
            px += 6 * skala + jarak