# Laporan Tim 31 · Sprint 1

## Ringkasan

Empat model klasifikasi okupansi dan pembanding Random Forest dengan HOG dan
histogram warna dilatih ulang pada 160 citra Meja 5 Volt yang telah dikurasi.
Pada 40 citra validasi, MobileNetV2 mendapat akurasi tertinggi sebesar 65,00%.
Random Forest mendapat macro-F1 tertinggi sebesar 0,5413.

## Protokol

Dataset 160 citra RGB 224×224 memakai label okupansi aktual dari
`anotasi_visual.csv`, dipasangkan melalui nama JPEG dan indeks kamera. G2 dan
G3 dipakai untuk latih (80), G1 untuk validasi (40), dan G4 disimpan untuk uji
(40). Seed pembagian kelompok 2026 dan seed pelatihan 1. Akurasi dan MAE
adalah metrik utama. Evaluator starter juga mencatat macro-F1.

## Hasil

| Model | Akurasi validasi | Macro-F1 | MAE (orang) | Prediksi benar |
|---|---:|---:|---:|---:|
| Random Forest + HOG + histogram | 60,00% | 0,5413 | 0,6000 | 24/40 |
| MobileNetV2 ImageNet | 65,00% | 0,4318 | 0,4250 | 26/40 |
| CNN dari nol | 47,50% | 0,3907 | 0,7000 | 19/40 |
| Transformer | 42,50% | 0,3108 | 0,7250 | 17/40 |
| GRU atas baris citra | 57,50% | 0,4157 | 0,6250 | 23/40 |

Prediksi tetap kelas mayoritas latih (kelas 1) menghasilkan akurasi 40,00%
dan MAE 0,7250 di validasi. Tabel eksekusi dan durasi tersedia di
`reports/hasil_komparasi.md`. Baseline starter memprediksi kelas 0 untuk
seluruh citra validasi dan menghasilkan akurasi 25,00%.

## Analisis

MobileNetV2 memprediksi benar semua citra kelas 0 dan 1. Random Forest
mencatat prediksi benar pada keempat kelas. Transformer mendapat 17 dari 40
prediksi benar dan melewatkan semua foto kelas 3. Dengan 40 citra validasi, satu
prediksi benar tambahan mengubah akurasi sebesar 2,5 poin persentase.

## Pembagian kerja

| Anggota | NIM | Jalur | Peran |
|---|---|---|---|
| Labo Napitupulu | 123450037 | MobileNetV2 | Reproduksi dan Demo |
| Aprilia Dewi Hutapea | 123450040 | CNN | Analisis dan pembanding |
| Givaro Ananta | 123450078 | Transformer | Integrasi |
| Muhammad Ridwan | 123450091 | GRU atas baris citra | Data dan Evaluasi |

## Sprint 2 — TL dan purwarupa B-min

Data Sprint 2 memakai arsip Sprint 1 asli, jendela [awal kondisi +10,5; +15,0) detik,
median selang kamera 4,9842 detik, dan lima posisi. Latih G2/G3=72 bingkai,
validasi G1=36; G4 tetap terkunci. Ini pembaruan TL/purwarupa; tabel komparasi
seluruh anggota akan diperbarui integrator setelah PR semua jalur digabung.

TL MobileNetV3-Small (backbone ImageNet beku), konfigurasi akhir G1 tanpa
augmentasi, seed 1/2/3: F1-makro 0.5881 ± 0.0055,
akurasi 0.6389 ± 0.0000,
MAE jumlah orang 0.4074 ± 0.0424.
Simpangan baku sampel ddof=1. Ablation G0/G1 dan augmentasi tersedia di
`models/123450037/catatan.md`; label jumlah dipetakan [0,1,1,2,3].

**B-min: MobileNetV3-Small**, artefak onnx seed 1, ukuran
**3641.80 KiB**, median **3.924 ms**, p95
4.479 ms di CPU laptop yang dicatat pada
`reports/sprint2/purwarupa.json`, tanggal 2026-12-08.

| Jalur | F1 tiga seed | KiB | Median CPU ms |
|---|---:|---:|---:|
| RF | 0.4983 ± 0.0924 | 100.52 | 34.591 |
| CNN | 0.2375 ± 0.1083 | 102.29 | 2.051 |
| MobileNetV3-Small | 0.5881 ± 0.0055 | 3641.80 | 3.924 |

Pemilihan mempertimbangkan F1 tiga seed, LOO pengembangan, latensi, dan ukuran:
Shortlist RF/CNN/TL dalam 0,03 F1 rerata tiga seed terbaik; bila LOO tersedia, dalam 0,03 LOO terbaik pada shortlist; pilih median latensi terkecil, lalu ukuran. Aturan praktis tim, bukan uji signifikansi. RF lebih kecil, CNN lebih cepat, tetapi kualitas validasi
TL lebih tinggi pada data ini dan latensinya tetap beberapa milidetik.
Ini bukan uji signifikansi atau klaim pengukuran di komputer meja.
LOO hanya G1–G3, bersifat eksploratif. GRU/Transformer merupakan pembanding
tambahan jika checkpoint tersedia; tidak termasuk shortlist deploy RF/CNN/TL.

Latensi mencakup resize, pembuatan tensor/fitur dan prediksi satu RGB uint8;
model sudah dimuat, baca file dikecualikan. Sepuluh pemanasan dan
50 pengukuran; RF satu thread, ONNX empat thread.
Prediksi artefak kandidat diperiksa terhadap seluruh 36 bingkai validasi.

Lima contoh berikut hanya validasi, tanpa menerbitkan foto/wajah:

| Bingkai validasi G1 | Label posisi | Prediksi | Label jumlah | Prediksi jumlah |
|---|---|---|---:|---:|
| f000158.jpg | 0 orang | 0 orang | 0 | 0 |
| f000163.jpg | 1 orang duduk | 1 orang duduk | 1 | 1 |
| f000159.jpg | 1 orang berdiri | 1 orang duduk | 1 | 1 |
| f000160.jpg | 2 orang | 2 orang | 2 | 2 |
| f000164.jpg | 3 orang | 3 orang | 3 | 3 |

Inferensi CPU tanpa PyTorch:

```powershell
python -m pip install -r purwarupa/requirements-inferensi.txt
python inferensi.py --gambar "C:/data/bingkai.jpg"
```

Untuk mengulangi pelatihan TL dan pengukuran B-min dari main tahap ini,
siapkan Python 3.12, dependensi, serta dua arsip asli di C:/data/:

```powershell
python -m pip install -r requirements.txt
python -m src.protokol.mutu --arsip-sesi "C:/data/tim31_sesi-20261123-120519.tar.gz" --arsip-kamera "C:/data/tim31_web-20261123-120524-ed41.tar"
python -m pytest -q
python -m src.sprint2_runner --hanya 123450037 --seeds 1 2 3 --loo
python models/123450040/sprint2.py --seed 1 --out data/sprint2/checkpoint-cpu/123450040
python -m src.pembanding.sprint2 --seed 1 --out data/sprint2/checkpoint-cpu/baseline
python scripts/bangun_purwarupa.py --checkpoint-root data/sprint2/checkpoint-cpu
python scripts/periksa_labo_sprint2.py
python scripts/dokumen_labo_sprint2.py
```

Checkpoint CNN/RF di folder data hanya dibuat untuk ekspor/benchmark;
hasil Aprilia di results tetap menjadi acuan. Bobot ImageNet resmi
diunduh otomatis bila cache belum tersedia. Jangan memakai `--final`.
Data asli dan checkpoint tidak di-commit.

Hash aktual: `9c461b24b6bed7c90d7f8430f6fb20af`, sama dengan MANIFEST aktif.
Acuan kartu data `29e0f18e89b65cbb209ee2dae782784d` belum cocok dan masih
memerlukan konfirmasi pembimbing. Jumlah data kecil; hasil validasi bukan
jaminan untuk ruangan/kamera lain. Bukti verifikasi: `reports/sprint2/verifikasi-labo.json`.
