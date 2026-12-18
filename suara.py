"""
suara.py - suara untuk game Breakout.

Taruh file audio di folder  assets/audio/  dengan nama  menu.ogg, menu.mp3 atau menu.wav
(salah satu saja). Kalau filenya belum ada atau perangkat tidak punya audio, game tetap
jalan normal tanpa suara.
"""
import os
import sys
import pygame

FOLDER = os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), "assets", "audio")
NAMA_MENU = ("menu.ogg", "Dungeon Ambience 1 Minute Loop No Copyright.mp3", "menu.wav")
VOLUME_MENU = 0.6          # 0.0 sampai 1.0

_siap = None


def _mixer_siap():
    """Nyalakan mixer sekali. Hasilnya False jika perangkat tidak punya audio."""
    global _siap
    if _siap is None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            _siap = True
        except pygame.error as e:
            print("[suara] mixer tidak bisa dinyalakan:", e)
            _siap = False
    return _siap


def _cari(daftar_nama):
    for nama in daftar_nama:
        jalur = os.path.join(FOLDER, nama)
        if os.path.isfile(jalur):
            return jalur
    # cadangan: pakai file audio apa saja yang ada di folder (mp3/ogg/wav)
    if os.path.isdir(FOLDER):
        for nama in sorted(os.listdir(FOLDER)):
            if nama.lower().endswith((".mp3", ".ogg", ".wav")):
                return os.path.join(FOLDER, nama)
    return None


def mulai_musik_menu(fade_ms=800):
    """Putar suara menu berulang (loop) sampai dihentikan."""
    if not _mixer_siap():
        return
    jalur = _cari(NAMA_MENU)
    if jalur is None:
        print("[suara] file audio tidak ketemu. Cari di folder:", FOLDER)
        return
    try:
        pygame.mixer.music.load(jalur)
        pygame.mixer.music.set_volume(VOLUME_MENU)
        pygame.mixer.music.play(-1, fade_ms=fade_ms)
        print("[suara] memutar:", jalur)
    except pygame.error as e:
        print("[suara] gagal memutar", jalur, "->", e)


def henti_musik(fade_ms=500):
    """Kecilkan suara pelan pelan lalu berhenti."""
    if _siap:
        try:
            pygame.mixer.music.fadeout(fade_ms)
        except pygame.error:
            pass