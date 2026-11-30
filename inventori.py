
#  inventori.py  --  TAS PEMAIN
#  Barang yang bisa disimpan:
#     kunci   = membuka pintu terkunci (tombol E di dekat pintu)
#     ramuan  = memulihkan 30 HP       (tombol 1)
#     kristal = damage +2 selamanya    (tombol 2)


NAMA_BARANG = {'kunci': 'Kunci', 'ramuan': 'Ramuan', 'kristal': 'Kristal'}
PULIH_RAMUAN = 50
TAMBAH_KRISTAL = 2


class Inventori:
    def __init__(self):
        self.isi = {'kunci': 0, 'ramuan': 0, 'kristal': 0}

    def tambah(self, nama):
        """Masukkan 1 barang ke tas."""
        self.isi[nama] = self.isi[nama] + 1

    def punya(self, nama):
        return self.isi[nama] > 0

    def pakai_ramuan(self, pemain):
        """Kembalikan tulisan untuk layar."""
        if not self.punya('ramuan'):
            return "Kamu belum punya Ramuan."
        if pemain.hp >= pemain.max_hp:
            return "HP masih penuh, Ramuan disimpan dulu."
        self.isi['ramuan'] -= 1
        pemain.hp = min(pemain.max_hp, pemain.hp + PULIH_RAMUAN)
        return "Ramuan dipakai: HP +%d" % PULIH_RAMUAN

    def pakai_kristal(self, pemain):
        if not self.punya('kristal'):
            return "Kamu belum punya Kristal."
        self.isi['kristal'] -= 1
        pemain.tambah_buff(TAMBAH_KRISTAL)
        return "Kristal dipakai: Damage +%d" % TAMBAH_KRISTAL

    def tulisan(self):
        """Contoh hasil: 'Tas: Kunci 1 | Ramuan 2 | Kristal 0'"""
        bagian = []
        for nama, jumlah in self.isi.items():
            bagian.append("%s %d" % (NAMA_BARANG[nama], jumlah))
        return "Tas: " + " | ".join(bagian)
