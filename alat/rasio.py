#!/usr/bin/env python3
"""Mengisi dasar rasio dan riwayat harga tiap saham di data/porto.json dari Yahoo Finance.

Jalankan setelah ada saham baru atau laporan keuangan baru (biasanya akhir April, Juli, Oktober,
dan Maret):  python3 alat/rasio.py
dasar[kode] = laba per lembar (eps), modal per lembar (bv), ROE dalam persen, dividen 12 bulan
per lembar (dps), dan tanggal laporan keuangan. Halaman membaginya dengan harga terbaru sendiri.
harga_harian[kode] = [[tanggal, harga penutupan], ...] sejak titik awal; hari berikutnya
ditambahkan perbarui.py."""
import json, pathlib, datetime as dt
import yfinance as yf
F = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'porto.json'
D = json.loads(F.read_text(encoding='utf-8'))
akhir, awal = D['harian'][-1][0], D['awal']['tanggal']
hari = {h[0] for h in D['harian']}
kurs = None
dasar, harga = {}, {}
for p in D['posisi']:
    if p['lot'] < 1: continue
    k = p['kode']; t = yf.Ticker(k + '.JK'); i = t.info
    kali = 1
    if i.get('financialCurrency') == 'USD':
        kurs = kurs or float(yf.Ticker('IDR=X').history(period='5d')['Close'].iloc[-1]); kali = kurs
    bs = t.quarterly_balance_sheet.loc['Stockholders Equity'].dropna()
    h = t.history(start=awal, auto_adjust=False)['Close']
    h = {x.strftime('%Y-%m-%d'): round(float(v)) for x, v in h.items() if v == v}
    harga[k] = [[x, v] for x, v in sorted(h.items()) if x in hari]
    if h.get(akhir) != p['harga']: raise SystemExit(f"BERHENTI: harga {k} {h.get(akhir)} beda dari {p['harga']}. File tidak diubah.")
    dv = t.dividends; batas = (dt.date.fromisoformat(akhir) - dt.timedelta(days=365)).isoformat()
    dasar[k] = dict(eps=round(i['regularMarketPrice'] / i['trailingPE'], 2) if i.get('trailingPE') else None,
                    bv=round(float(bs.iloc[0]) * kali / i['sharesOutstanding'], 2),
                    roe=round(i['returnOnEquity'] * 100, 1),
                    dps=round(sum(float(v) for x, v in dv.items() if batas < x.strftime('%Y-%m-%d') <= akhir), 2),
                    laporan=str(bs.index[0].date()))
    print(k, dasar[k], 'PER', round(p['harga'] / dasar[k]['eps'], 1) if dasar[k]['eps'] else None, 'PBV', round(p['harga'] / dasar[k]['bv'], 2), [(x.strftime('%Y-%m-%d'), float(v)) for x, v in dv.items() if x.strftime('%Y-%m-%d') > batas])
D['dasar'], D['harga_harian'] = dasar, harga
F.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding='utf-8')
print('Tersimpan.')
