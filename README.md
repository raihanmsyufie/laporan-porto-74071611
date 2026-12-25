# Laporan portofolio saham

Laporan mingguan untuk pemilik dana, dibuka di https://raihanmsyufie.github.io/laporan-porto-74071611/

- `index.html` adalah halaman laporan. Semua angka dan cerita dibaca dari `data/porto.json`.
- `alat/perbarui.py` mengambil harga penutupan terbaru lalu menghitung ulang nilai portofolio. Dengan `--cek`, skrip ini hanya mencocokkan kas, jumlah saham, dan nilai tiap minggu dengan riwayat transaksi.
- `rinci.html` mengalihkan tautan lama ke halaman utama.

Situs hanya diperbarui kalau pemeriksaan `--cek` lolos.
