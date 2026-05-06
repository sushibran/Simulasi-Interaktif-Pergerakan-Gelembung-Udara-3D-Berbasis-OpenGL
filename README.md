<<<<<<< HEAD
# Simulasi Interaktif Pergerakan Gelembung Udara 3D Berbasis OpenGL

Proyek ini dibuat dengan Python dan OpenGL untuk menampilkan simulasi 3D sederhana tentang gelembung udara yang bergerak di dalam air secara interaktif.

## Fitur Utama

- Background biru bertema bawah air dengan fog ringan dan transparansi.
- Gelembung muncul dari bawah, naik ke atas, bergerak zig-zag, lalu hilang di permukaan.
- Ukuran gelembung sedikit membesar saat naik untuk memberi kesan tekanan air berkurang.
- Tiap gelembung memiliki kecepatan, ukuran, dan pola gerak yang berbeda.
- Kamera orbit interaktif untuk melihat simulasi dari berbagai sudut.
- HUD parameter di layar untuk memantau dan mengubah nilai simulasi secara real-time.
- Kontrol untuk pause, reset, mengubah jumlah bubble, dan toggle fog.

## Teknologi

- Python
- `pygame` untuk window, input, dan game loop
- `PyOpenGL` untuk rendering 3D

## Struktur Proyek

```text
.
|-- main.py
|-- requirements.txt
|-- README.md
`-- bubble_simulation
    |-- __init__.py
    |-- app.py
    |-- bubble.py
    |-- camera.py
    |-- config.py
    |-- overlay.py
    |-- renderer.py
    `-- simulation.py
```

## Cara Menjalankan

1. Pastikan Python 3.10 atau lebih baru sudah terpasang.
2. Instal dependensi:

```bash
pip install -r requirements.txt
```

3. Jalankan aplikasi:

```bash
python main.py
```

Jika `python` belum dikenali, aktifkan Python di PATH atau jalankan lewat interpreter Python yang terpasang di komputer Anda.

## Kontrol Interaktif

- `Mouse drag kiri`: putar kamera
- `Scroll mouse`: zoom in / zoom out
- `Q / E`: zoom kamera lewat keyboard
- `W A S D` atau `Arrow keys`: rotasi kamera
- `Space`: pause / lanjut simulasi
- `R`: reset semua bubble
- `F`: hidupkan / matikan fog
- `H`: sembunyikan / tampilkan panel HUD
- `Tab / Shift+Tab`: pindah parameter aktif pada HUD
- `1 - 4`: pilih parameter HUD secara cepat
- `Z / X`: kurangi / tambah nilai parameter aktif
- `[` atau `-`: kurangi jumlah bubble
- `]` atau `+`: tambah jumlah bubble
- `Esc`: keluar dari aplikasi

## Konsep Simulasi

Setiap bubble menyimpan beberapa properti utama:

- posisi `x, y, z`
- ukuran awal
- kecepatan naik
- amplitudo zig-zag
- faktor pembesaran

Parameter global yang kini bisa diubah dari HUD:

- jumlah bubble
- multiplier kecepatan naik
- multiplier gerak zig-zag
- multiplier pembesaran bubble

Alur hidup bubble:

1. Spawn dari bawah volume air.
2. Bergerak naik pada sumbu `Y`.
3. Bergerak sedikit menyamping dengan pola sinus agar terlihat natural.
4. Membesar perlahan saat mendekati permukaan.
5. Menghilang saat melewati permukaan, lalu spawn ulang dari bawah.

## Ide Pengembangan Lanjutan

- Tambahkan partikel kecil di sekitar bubble.
- Tambahkan pencahayaan caustic atau efek gelombang air.
- Buat menu UI sederhana untuk mengubah parameter simulasi.
- Tambahkan suara ambience bawah air.
=======
# Simulasi-Interaktif-Pergerakan-Gelembung-Udara-3D-Berbasis-OpenGL
Program ini dibuat untuk memenuhi tugas Grafika Komputer
>>>>>>> c18363d22e9faa44acbcdbdc55df6e0df0a726a6
