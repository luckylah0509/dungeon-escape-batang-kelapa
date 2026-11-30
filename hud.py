
#  hud.py  --  TULISAN DI LAYAR
#  (info atas, bar HP, isi tas, petunjuk, pesan, bantuan, layar menang/kalah)
import pygame

LEBAR_LAYAR = 1280
TINGGI_LAYAR = 720
FONT = pygame.font.Font(None, 28)
FONT_BESAR = pygame.font.Font(None, 64)


def tulis(layar, teks, x, y, font=None, warna=(255, 255, 255)):
    if font is None:
        font = FONT
    layar.blit(font.render(teks, True, warna, (0, 0, 0)), (x, y))


def tulis_tengah(layar, teks, y, font, warna):
    t = font.render(teks, True, warna, (0, 0, 0))
    layar.blit(t, t.get_rect(center=(LEBAR_LAYAR // 2, y)))


def gambar_hud(layar, game):
    """Tulisan di layar: info, HP, tas, petunjuk, pesan, bantuan, layar menang/kalah."""
    p = game.pemain
    menit = int(game.sisa_waktu) // 60
    detik = int(game.sisa_waktu) % 60
    tulis(layar, "%s | Ruang %d | HP %d/%d | Damage %d | Waktu %d:%02d" % (
        game.peta.data["nama"], game.ruangan, p.hp, p.max_hp, p.damage + p.bonus_damage, menit, detik), 8, 8)

    pygame.draw.rect(layar, (60, 0, 0), (8, 40, 300, 14))
    pygame.draw.rect(layar, (60, 220, 90), (8, 40, int(300 * p.hp / p.max_hp), 14))
    pygame.draw.rect(layar, (255, 255, 255), (8, 40, 300, 14), 2)

    tulis(layar, game.tas.tulisan() + "   (1 Ramuan, 2 Kristal, E Kunci)", 8, 62)


    if game.teka_teki and not game.teka_teki.selesai and game.ruangan == game.teka_teki.ruangan:
        tulis(layar, game.teka_teki.petunjuk(), 8, 90, warna=(255, 230, 120))

    tulis(layar, "H = bantuan", 8, TINGGI_LAYAR - 30, warna=(200, 200, 200))

    if game.pesan and pygame.time.get_ticks() < game.waktu_pesan_habis:
        tulis_tengah(layar, game.pesan, 150, FONT_BESAR, (255, 230, 120))

    if game.lihat_bantuan:
        baris = ["BANTUAN",
                 "WASD / panah : jalan",
                 "SHIFT / SPASI : dash",
                 "J / klik kiri : serang ke arah mouse",
                 "1 : pakai Ramuan (HP +30)",
                 "2 : pakai Kristal (Damage +2)",
                 "E : pakai Kunci di dekat pintu terkunci",
                 "R : main dari awal    H : tutup bantuan",
                 "",
                 "Tujuan: bersihkan 3 ruangan, lawan bos di arena,",
                 "kalahkan 3 bos sebelum waktu habis."]
        kotak = pygame.Rect(0, 0, 620, 360)
        kotak.center = (LEBAR_LAYAR // 2, 355)
        pygame.draw.rect(layar, (0, 0, 0), kotak)
        pygame.draw.rect(layar, (255, 255, 255), kotak, 2)
        for i, teks in enumerate(baris):
            tulis_tengah(layar, teks, 205 + i * 30, FONT, (255, 255, 255))

    if game.state == "kalah":
        tulis_tengah(layar, game.alasan_kalah + " KAMU KALAH", TINGGI_LAYAR // 2 - 20, FONT_BESAR, (255, 80, 80))
        tulis_tengah(layar, "Tekan R untuk main lagi.", TINGGI_LAYAR // 2 + 30, FONT, (255, 255, 255))

    if game.state == "tamat":
        tulis_tengah(layar, "KAMU MENANG!", TINGGI_LAYAR // 2 - 20, FONT_BESAR, (255, 220, 80))
        tulis_tengah(layar, "Ketiga bos kalah dengan sisa waktu %d:%02d. Tekan R untuk main lagi." % (menit, detik),
                          TINGGI_LAYAR // 2 + 30, FONT, (255, 255, 255))
