# Laporan portofolio saham

Laporan mingguan untuk pemilik dana, dibuka di https://raihanmsyufie.github.io/laporan-porto-74071611/

- `index.html` adalah laporan dengan lima bagian (Nilai, Mingguan, Saham, Cara, Hitungan). Tiap halaman punya alamat sendiri, misalnya `#saham-aadi` atau `#hitungan`. Semua angka dan cerita dibaca dari `data/porto.json`.
- `alat/perbarui.py` mengambil harga penutupan terbaru lalu menghitung ulang nilai portofolio. Dengan `--cek`, skrip ini hanya mencocokkan kas, jumlah saham, dan nilai tiap minggu dengan riwayat transaksi.
- `alat/rasio.py` mengisi `dasar` (bahan rasio keuangan) dan `harga_harian` (grafik harga tiap saham). Dijalankan kalau ada saham baru atau laporan keuangan baru.
- `rinci.html` mengalihkan tautan lama ke halaman utama.

Situs hanya diperbarui kalau pemeriksaan `--cek` lolos.
