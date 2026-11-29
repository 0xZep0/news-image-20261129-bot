#!/usr/bin/env python3
"""Penyalin gambar entri ke folder keluaran make.fun.

Skrip ini hanya melakukan satu pekerjaan: memastikan berkas
``entry.png`` yang duduk di sebelah skrip ini adalah gambar PNG
asli berukuran 1024x1024, lalu menyalinnya apa adanya ke folder
keluaran yang diminta. Tidak ada pengolahan piksel di sini;
gambarnya sudah jadi, tugas skrip ini hanya mengantarnya.

Folder keluaran dibaca dari variabel lingkungan
``MAKEFUN_OUTPUT_DIR``; kalau variabel itu kosong, dipakai
``/output`` sebagai gantinya.
"""

import os
import struct
import sys
from pathlib import Path

# Delapan byte pembuka yang wajib dimiliki setiap berkas PNG.
TANDA_PNG = b"\x89PNG\r\n\x1a\n"

# Batas ukuran berkas yang diizinkan untuk gambar entri.
BATAS_BYTE = 1024 * 1024

# Lebar dan tinggi yang diharapkan dari gambar entri.
SISIPAN_PIKSEL = 1024

# Nama chunk pertama yang harus muncul setelah tanda PNG.
NAMA_CHUNK_PERTAMA = b"IHDR"


def kabarkan_kegagalan(pesan):
    """Tulis pesan ke stderr lalu keluar dengan kode gagal."""
    print("GALAT: " + pesan, file=sys.stderr)
    raise SystemExit(1)


def ambil_folder_tujuan():
    """Tentukan folder tujuan dari lingkungan, buat bila belum ada."""
    nama_folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    folder = Path(nama_folder)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as ralat:
        kabarkan_kegagalan(
            "tidak bisa membuat folder keluaran %r: %s" % (nama_folder, ralat)
        )
    return folder


def muat_gambar(jalur):
    """Baca seluruh isi berkas gambar ke memori."""
    try:
        return jalur.read_bytes()
    except OSError as ralat:
        kabarkan_kegagalan("tidak bisa membaca %s: %s" % (jalur, ralat))


def pastikan_ukuran_berkas(data, jalur):
    """Tolak berkas yang melebihi batas ukuran entri."""
    if len(data) > BATAS_BYTE:
        kabarkan_kegagalan(
            "%s berukuran %d byte, melebihi batas %d byte"
            % (jalur.name, len(data), BATAS_BYTE)
        )


def pastikan_tanda_png(data, jalur):
    """Tolak berkas yang delapan byte pertamanya bukan tanda PNG."""
    if data[: len(TANDA_PNG)] != TANDA_PNG:
        kabarkan_kegagalan(
            "%s bukan berkas PNG (delapan byte pertamanya tidak cocok)"
            % jalur.name
        )


def pastikan_chunk_ihdr(data, jalur):
    """Periksa chunk pertama dan ambil lebar-tinggi dari dalamnya.

    Susunan setelah tanda PNG: 4 byte panjang chunk, 4 byte nama
    chunk, lalu isi chunk. Chunk pertama harus bernama IHDR dan
    isinya 13 byte, dengan lebar dan tinggi masing-masing 4 byte
    big-endian di awal.
    """
    posisi = len(TANDA_PNG)
    if len(data) < posisi + 8 + 13:
        kabarkan_kegagalan("%s terlalu pendek untuk memuat chunk IHDR" % jalur.name)
    panjang_chunk = struct.unpack(">I", data[posisi : posisi + 4])[0]
    nama_chunk = data[posisi + 4 : posisi + 8]
    if nama_chunk != NAMA_CHUNK_PERTAMA:
        kabarkan_kegagalan(
            "chunk pertama %s adalah %r, seharusnya IHDR"
            % (jalur.name, nama_chunk.decode("latin-1", "replace"))
        )
    if panjang_chunk != 13:
        kabarkan_kegagalan(
            "chunk IHDR %s panjangnya %d byte, seharusnya 13" % (jalur.name, panjang_chunk)
        )
    awal_isi = posisi + 8
    lebar, tinggi = struct.unpack(">II", data[awal_isi : awal_isi + 8])
    return lebar, tinggi


def pastikan_dimensi(lebar, tinggi, jalur):
    """Tolak gambar yang ukurannya bukan 1024x1024 piksel."""
    if lebar != SISIPAN_PIKSEL or tinggi != SISIPAN_PIKSEL:
        kabarkan_kegagalan(
            "%s berdimensi %dx%d, seharusnya %dx%d"
            % (jalur.name, lebar, tinggi, SISIPAN_PIKSEL, SISIPAN_PIKSEL)
        )


def antar_gambar(data, folder_tujuan, nama_berkas):
    """Tulis salinan byte-demi-byte ke folder tujuan."""
    tujuan = folder_tujuan / nama_berkas
    try:
        tujuan.write_bytes(data)
    except OSError as ralat:
        kabarkan_kegagalan("tidak bisa menulis %s: %s" % (tujuan, ralat))
    return tujuan


def jalankan():
    folder_skrip = Path(__file__).resolve().parent
    jalur_gambar = folder_skrip / "entry.png"
    if not jalur_gambar.is_file():
        kabarkan_kegagalan("berkas entry.png tidak ditemukan di %s" % folder_skrip)

    isi = muat_gambar(jalur_gambar)
    pastikan_ukuran_berkas(isi, jalur_gambar)
    pastikan_tanda_png(isi, jalur_gambar)
    lebar, tinggi = pastikan_chunk_ihdr(isi, jalur_gambar)
    pastikan_dimensi(lebar, tinggi, jalur_gambar)

    folder_tujuan = ambil_folder_tujuan()
    hasil = antar_gambar(isi, folder_tujuan, "entry.png")
    print(
        "OK: entry.png (%dx%d, %d byte) disalin ke %s"
        % (lebar, tinggi, len(isi), hasil)
    )
    return 0


if __name__ == "__main__":
    sys.exit(jalankan())
