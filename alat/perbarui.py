#!/usr/bin/env python3
"""Memperbarui data/porto.json dengan harga penutupan terbaru.

Pakai:  pip install yfinance --break-system-packages
        python3 alat/perbarui.py          (ambil harga, tambah hari baru, tulis file)
        python3 alat/perbarui.py --cek    (cuma memeriksa isi file)

Kalau ada transaksi baru, ubah dulu posisi, kas, transaksi, dan lain di data/porto.json
sesuai catatan akun, lalu jalankan --cek. Kas harus cocok dengan riwayat (selisih <= Rp100).
Script juga mengisi tutup[<hari bursa terakhir minggu itu>] untuk hitungan mingguan.
Cerita mingguan ditulis tangan di minggu[] ({akhir, judul, isi}, terbaru di atas), dengan akhir
sama dengan tanggal di tutup. Minggu tanpa cerita tetap tampil dengan angkanya saja.
bonus[] = saham bonus yang masuk akun. piutang[] = dividen yang sudah jadi hak tetapi belum cair,
isi sejak ex date supaya nilai tidak terlihat turun. Halaman menghitung sisanya sendiri.
dasar dan harga_harian (rasio dan grafik tiap saham) diisi alat/rasio.py. Jalankan skrip itu
kalau ada saham baru atau laporan keuangan baru."""
import json, sys, math, pathlib, datetime as dt
F = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'porto.json'
D = json.loads(F.read_text(encoding='utf-8'))
fraksi = lambda p: 1 if p < 200 else 2 if p < 500 else 5 if p < 2000 else 10 if p < 5000 else 25

def lembar(p):
    return round(p['lot'] * 100)

def nilai(harga, tg):
    piutang = sum(x['nilai'] for x in D.get('piutang', []) if x['mulai'] <= tg < x['cair'])
    return round(sum(lembar(p) * harga[p['kode']] for p in D['posisi']) + D['kas'] + piutang)

minggu_iso = lambda t: dt.date.fromisoformat(t).isocalendar()[:2]

def nilai_riwayat(tg):
    """Nilai pada satu tanggal di tutup, dihitung ulang dari awal lewat semua transaksi."""
    lbr = {a['kode']: a['lot'] * 100 for a in D['awal']['saham']}
    kas = D['awal']['kas']
    for x in D['transaksi']:
        if x['tgl'] <= tg:
            s = 1 if x['sisi'] == 'Beli' else -1
            lbr[x['kode']] = lbr.get(x['kode'], 0) + s * x['lot'] * 100; kas -= s * x['bersih']
    for b in D.get('bonus', []):
        if b['tgl'] <= tg: lbr[b['kode']] = lbr.get(b['kode'], 0) + b['lembar']
    kas += sum(x['nilai'] for x in D['lain'] if x['tgl'] <= tg)
    kas += sum(x['nilai'] for x in D.get('piutang', []) if x['mulai'] <= tg < x['cair'])
    return kas + sum(n * D['tutup'][tg][k] for k, n in lbr.items() if n)

def cek():
    kas = D['awal']['kas'] + sum(x['bersih'] * (1 if x['sisi'] == 'Jual' else -1) for x in D['transaksi']) + sum(x['nilai'] for x in D['lain'])
    lot = {a['kode']: a['lot'] for a in D['awal']['saham']}
    for x in D['transaksi']:
        lot[x['kode']] = lot.get(x['kode'], 0) + (x['lot'] if x['sisi'] == 'Beli' else -x['lot'])
    salah = []
    if abs(kas - D['kas']) > 100: salah.append(f"kas {D['kas']} tidak cocok dengan riwayat {kas}")
    for p in D['posisi']:
        if p['kode'] != 'PPGL' and round(lot.get(p['kode'], 0), 2) != p['lot']: salah.append(f"lot {p['kode']} {p['lot']} beda dari riwayat {lot.get(p['kode'])}")
    n = nilai({p['kode']: p['harga'] for p in D['posisi']}, D['harian'][-1][0])
    if abs(n - D['harian'][-1][1]) > 100: salah.append(f"nilai posisi {n} beda dari nilai harian terakhir {D['harian'][-1][1]}")
    tg = [h[0] for h in D['harian']]
    if tg != sorted(set(tg)): salah.append('tanggal harian tidak urut atau dobel')
    har = {h[0]: h[1] for h in D['harian']}
    for t in D['tutup']:
        if t not in har: salah.append(f'tutup {t} tidak ada di harian')
        elif abs(nilai_riwayat(t) - har[t]) > 100: salah.append(f'nilai {t} {har[t]} beda dari hitungan {nilai_riwayat(t)}')
    for m in D['minggu']:
        if m['akhir'] not in D['tutup']: salah.append(f"cerita {m['akhir']} tidak punya harga penutupan")
    print('SALAH: ' + '; '.join(salah) if salah else f"OK. Kas cocok (selisih Rp{D['kas'] - kas}), nilai Rp{n:,}".replace(',', '.'))
    return not salah

if '--cek' in sys.argv: sys.exit(0 if cek() else 1)

import yfinance as yf
kode = [p['kode'] for p in D['posisi']]
akhir = D['harian'][-1][0]
mulai = (dt.date.fromisoformat(akhir) - dt.timedelta(days=5)).isoformat()
X = yf.download([k + '.JK' for k in kode] + ['^JKSE'], start=mulai, progress=False, auto_adjust=False)
C, L = X['Close'], X['Low']
baru = [t for t in C.index if t.date().isoformat() > akhir and C.loc[t, '^JKSE'] == C.loc[t, '^JKSE']]
if not baru: print('Tidak ada hari bursa baru setelah', akhir); sys.exit(0)
for t in baru:
    tg = t.date().isoformat()
    harga = {}
    for p in D['posisi']:
        h = C.loc[t, p['kode'] + '.JK']
        if h != h:
            if p['lot'] >= 1: sys.exit(f"BERHENTI: harga {p['kode']} tanggal {tg} kosong. File tidak diubah.")
            h = p['harga']
        if p['lot'] >= 1 and abs(h / p['harga'] - 1) > .26: sys.exit(f"BERHENTI: harga {p['kode']} berubah dari {p['harga']} ke {h}. Cek stock split. File tidak diubah.")
        harga[p['kode']] = float(h)
    for p in D['posisi']:
        if p.get('batas') and L.loc[t, p['kode'] + '.JK'] <= p['batas']:
            print(f"PERHATIAN {tg}: {p['kode']} menyentuh batas jual otomatis {p['batas']}. Baca akun sebelum menulis cerita.")
        p['harga'] = harga[p['kode']]
        if p.get('batas'):
            b = harga[p['kode']] * .825; f = fraksi(b); b = math.floor(b / f) * f
            if b > p['batas']: p['batas'] = b; p['batas_perkiraan'] = True
    D['harian'].append([tg, nilai(harga, tg), round(float(C.loc[t, '^JKSE']), 2)])
    for lama in [k for k in D['tutup'] if minggu_iso(k) == minggu_iso(tg)]:
        del D['tutup'][lama]
        for m in D['minggu']:
            if m['akhir'] == lama: m['akhir'] = tg
    D['tutup'][tg] = harga
    for p in D['posisi']:
        if p['lot'] >= 1: D.setdefault('harga_harian', {}).setdefault(p['kode'], []).append([tg, round(harga[p['kode']])])
    print(tg, D['harian'][-1])
if cek(): F.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf-8'); print('Tersimpan.')
else: sys.exit('File tidak diubah.')
