# Simulasi Interaktif Pergerakan Gelembung Udara 3D di Laut Terbuka

Proyek ini dibuat dengan Python dan OpenGL untuk menampilkan simulasi 3D gelembung udara yang naik dari dasar laut secara interaktif. Scene sekarang tidak lagi memakai wadah tertutup, melainkan lingkungan laut terbuka dengan seabed, vent gelembung, rumput laut sederhana, fog bawah air, dan pencahayaan dari permukaan.

## Fitur Utama

- Scene bawah laut terbuka dengan dasar laut lebar, batu vent, rumput laut, dan kolom cahaya.
- Bubble muncul dari beberapa titik ventilasi di dasar laut.
- Bubble bergerak naik ke atas, zig-zag ringan, membesar perlahan, lalu hilang mendekati permukaan.
- Tiap bubble memiliki variasi ukuran awal, kecepatan, arah drift, dan pola wobble.
- Kamera orbit interaktif untuk melihat area laut dari berbagai sudut.
- HUD parameter di layar untuk memantau dan mengubah nilai simulasi secara real-time.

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

Jika `python` belum dikenali, jalankan lewat interpreter Python yang tersedia di komputer Anda atau tambahkan Python ke PATH.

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
- vent asal di dasar laut

Parameter global yang bisa diubah dari HUD:

- jumlah bubble
- multiplier kecepatan naik
- multiplier gerak zig-zag
- multiplier pembesaran bubble

Alur hidup bubble:

1. Spawn dari salah satu vent di dasar laut.
2. Bergerak naik pada sumbu `Y`.
3. Bergerak sedikit menyamping dengan pola sinus agar terlihat natural.
4. Membesar perlahan saat mendekati permukaan.
5. Menghilang sebelum permukaan, lalu spawn ulang dari vent lain atau vent yang sama.

## Catatan Pengembangan

- Arsitektur simulasi dipisahkan antara `app`, `simulation`, `bubble`, dan `renderer` agar mudah dikembangkan lagi.
- Renderer saat ini masih memakai fixed-function OpenGL, jadi masih memungkinkan untuk dimigrasikan ke shader modern pada tahap berikutnya.

## Ide Pengembangan Lanjutan

- Tambahkan partikel plankton kecil yang bergerak pelan di seluruh scene.
- Tambahkan animasi gelombang halus pada permukaan laut.
- Tambahkan lebih banyak variasi karang, batu, atau biota laut.
- Migrasikan renderer ke pipeline shader `OpenGL 3.3+`.
