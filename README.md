# Tim 31 · Estimasi okupansi area meja

Proyek ini mengestimasi jumlah orang di area meja dari citra RGB 224×224 piksel. Targetnya empat kelas, 0 hingga 3 orang. Posisi duduk dan berdiri dikelompokkan dalam kelas 1.

Data primer disesuaikan menjadi **160 citra**. Pemisahan berdasarkan kelompok menghasilkan 80 citra latih (G2 dan G3), 40 validasi (G1), dan 40 uji (G4). Hasil yang tercatat pada Sprint 1 berasal dari data validasi dengan seed 1.

## Hasil validasi

| Model | Akurasi | Macro-F1 | MAE (orang) |
|---|---:|---:|---:|
| Baseline starter | 25,00% | 0,1000 | 1,2250 |
| Random Forest + HOG + histogram warna | 60,00% | 0,5413 | 0,6000 |
| MobileNetV2 | 65,00% | 0,4318 | 0,4250 |
| CNN | 47,50% | 0,3796 | 0,7250 |
| Transformer | 42,50% | 0,3108 | 0,7250 |
| GRU | 57,50% | 0,4157 | 0,6250 |

Angka validasi mengikuti artefak primer terbaru di `results/` dan
[laporan komparasi](reports/hasil_komparasi.md). Run lokal CNN memiliki satu
prediksi berbeda dari artefak awal tim; perbedaan tersebut dicatat tanpa
mengubah hasil agar mengikuti laporan lama. Bukti uji integrasi awal tetap
tersedia di [tabel uji terpisah](sprint/10_rekaman-demo/hasil-komparasi-lokal.md).

## Demo Sprint 1

[Tonton video Demo Sprint 1 Tim 31 di Google Drive](https://drive.google.com/file/d/1SSENODW6TGfoZSxkIcr_du-m5E-u_YLp/view?usp=sharing).

Penanggung jawab rekaman: Labo Napitupulu (123450037).
[Dokumentasi tugas #10](sprint/10_rekaman-demo/README.md) memuat tautan video,
bukti uji runner, dan panduan reproduksi. Video di Drive menjadi rujukan
pengumpulan; file video tidak disalin ke Git.

## Menjalankan ulang di Windows

Jalankan PowerShell dari akar repositori. Lingkungan `.venv` di laptop Labo
sudah memuat dependensi proyek. Untuk lingkungan Python baru, buat `.venv`
dengan Python 3.12, pasang PyTorch/torchvision CPU, lalu dependensi lainnya:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Sebelum menjalankan model, pastikan tersedia:

- `data/okupansi/dataset.npz` dan `data/okupansi/provenance.json` dari paket data tim.
- `data/MANIFEST.json` dari repositori. Hash primer yang dipakai Sprint 1:
  `ae9811140ba30965a9d7c5e94fabd85d`.
- `data/mobilenet_v2-7ebf99e0.pth`, bobot ImageNet MobileNetV2.

Data dan bobot tidak disimpan di Git. Paket `DAATAA.zip` yang diterima tim
menyediakan dataset, citra sumber, anotasi visual, dan indeks kamera. Bobot
MobileNetV2 dapat diunduh dari sumber PyTorch:

```powershell
Invoke-WebRequest https://download.pytorch.org/models/mobilenet_v2-7ebf99e0.pth -OutFile data/mobilenet_v2-7ebf99e0.pth
```

Untuk demo Sprint 1, periksa data, lalu latih seluruh model dengan satu seed:

```powershell
.\.venv\Scripts\python.exe -B sprint/10_rekaman-demo/periksa_data.py
.\.venv\Scripts\python.exe -u -B run_all.py --seeds 1 --bobot-tl data/mobilenet_v2-7ebf99e0.pth
```

Runner menjalankan baseline starter, Histogram RGB + HOG + Random Forest,
MobileNetV2, CNN, Transformer, dan GRU. Hasil terbaru ditulis ke `results/`
dan tabel `reports/hasil_komparasi.md`, termasuk durasi run tersebut.
Tanpa `--final`, hanya prediksi validasi yang dinilai. Evaluasi uji G4
ditunda sampai sprint terakhir oleh Penjaga Data.

Untuk uji mekanisme dengan citra sintetis:

```powershell
.\.venv\Scripts\python.exe -u -B run_all.py --simulasi --seeds 1
```

Hasil sintetis disimpan terpisah di `results/simulasi/` dan tidak dipakai
sebagai angka komparasi data primer. [Panduan merekam demo #10](sprint/10_rekaman-demo/panduan-rekaman.md)
memuat susunan video dan naskah singkat. [Bukti uji integrasi lokal](sprint/10_rekaman-demo/hasil-integrasi-lokal.json)
memuat hasil verifikasi runner pada salinan kode dan data yang terpisah.

## Berkas proyek

| Berkas | Isi |
|---|---|
| [run_all.py](run_all.py) | Runner simulasi dan data primer |
| [Laporan komparasi](reports/hasil_komparasi.md) | Metrik validasi seed 1, durasi, dan data hash |
| [Indeks model](models/README.md) | Kode, metrik, dan prediksi per model |
| [Indeks sprint](sprint/README.md) | Berkas per kartu Workbench |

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
