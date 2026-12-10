# Laporan Tim 31 — Sprint 2

## Ringkasan

Klasifikasi lima posisi dan penghitungan orang dari satu bingkai meja.
Rekaman Sprint 1 diolah ulang dengan jendela [awal+10,5, awal+15) detik.
MobileNetV3-Small dipilih sebagai B-min memakai F1, validasi silang, ukuran,
dan latensi yang diukur; bukan hanya metrik satu seed.

## Protokol dan data

Sumber resmi sesi-20261123-120519 dan web-20261123-120524-ed41. 193 foto
asli berinterval median 4,9842 detik menghasilkan 144 pasangan terkoreksi.
Lima label: 0, duduk, berdiri, 2, 3. Pemetaan ke jumlah: [0,1,1,2,3].
Latih G2/G3=72, validasi G1=36, G4=36 terkunci. Normalisasi dan augmentasi
hanya pada latih; lampu mengikuti aktuator terakhir sebelum timestamp foto.
[Protokol lengkap](../src/protokol/PROTOKOL.md).

## Hasil tiga seed

Data uji G4 tidak dievaluasi.

Rincian audit data tercatat di `reports/sprint2/mutu.json`.

| Jalur | F1-makro rerata ± sb | Akurasi rerata ± sb | MAE orang rerata ± sb |
|---|---:|---:|---:|
| TL MobileNetV3-Small | 0.5881 ± 0.0055 | 0.6389 ± 0.0000 | 0.4074 ± 0.0424 |
| CNN | 0.2257 ± 0.0985 | 0.2685 ± 0.0976 | 1.0741 ± 0.0321 |
| Transformer | 0.1960 ± 0.0242 | 0.2500 ± 0.0278 | 0.8241 ± 0.0893 |
| GRU | 0.2800 ± 0.0776 | 0.3333 ± 0.0556 | 0.8889 ± 0.1111 |
| RF HOG+warna | 0.4983 ± 0.0924 | 0.5000 ± 0.0833 | 0.7685 ± 0.0699 |
| Starter dosen | 0.0571 ± 0.0000 | 0.1667 ± 0.0000 | 1.4722 ± 0.0000 |

Simpangan baku sampel memakai ddof=1. Angka ini bukan hasil uji akhir dan tidak langsung sebanding dengan target empat kelas Sprint 1.

## Ablation

Semua jalur DL membandingkan G0/G1 dan tanpa/dengan augmentasi pada seed 1.
RF membandingkan HOG dengan HOG+warna. Konfigurasi akhir dipilih pada seed 1
sebelum seed 2/3 dijalankan. Tabel per jalur tersedia pada catatan tiap anggota.

## Purwarupa B-min

Purwarupa terpilih: **MobileNetV3-Small** (onnx, artefak seed 1).
Ukuran **3641.80 KiB**, median latensi **1.952 ms**, p95 **2.070 ms** pada CPU yang dicatat dalam laporan pengukuran.

Aturan pemilihan: Shortlist RF/CNN/TL dalam 0,03 F1 rerata tiga seed terbaik; bila LOO tersedia, dalam 0,03 LOO terbaik pada shortlist; pilih median latensi terkecil, lalu ukuran. Aturan praktis tim, bukan uji signifikansi.

| Jalur | Backend artefak | F1 tiga seed | LOO F1 | KiB | Median ms | p95 ms |
|---|---|---:|---:|---:|---:|---:|
| RF | joblib | 0.4983 ± 0.0924 | 0.6089 | 99.10 | 14.376 | 14.729 |
| CNN | onnx | 0.2257 ± 0.0985 | 0.4948 | 102.29 | 0.987 | 1.059 |
| MobileNetV3-Small | onnx | 0.5881 ± 0.0055 | 0.6459 | 3641.80 | 1.952 | 2.070 |
| GRU | pytorch | 0.2800 ± 0.0776 | 0.4008 | 146.09 | 1.844 | 2.186 |
| Transformer | pytorch | 0.1960 ± 0.0242 | 0.2660 | 1053.74 | 1.943 | 2.456 |

Satu RGB uint8: orientasi/resize, fitur atau tensor, dan prediksi; pemuatan model dan baca file dikecualikan.
10 pemanasan, 50 pengukuran satu bingkai, model sudah dimuat. Ini bukan pengukuran pada komputer meja.
RF memakai n_jobs=1; ONNX dan PyTorch memakai empat thread CPU. Konfigurasi ini bagian dari hasil pengukuran, bukan jaminan peringkat pada mesin lain.
Ukuran GRU/Transformer adalah checkpoint PyTorch; tidak disamakan dengan ukuran ONNX atau kandidat deploy. Starter dosen tidak menjadi kandidat purwarupa.

Lima contoh dari validasi G1, tanpa foto/wajah yang dipublikasikan:

| Berkas asli | Label posisi | Prediksi posisi | Label jumlah | Prediksi jumlah |
|---|---|---|---:|---:|
| f000158.jpg | 0 orang | 0 orang | 0 | 0 |
| f000163.jpg | 1 orang duduk | 1 orang duduk | 1 | 1 |
| f000159.jpg | 1 orang berdiri | 1 orang duduk | 1 | 1 |
| f000160.jpg | 2 orang | 2 orang | 2 | 2 |
| f000164.jpg | 3 orang | 3 orang | 3 | 3 |

## Analisis dan batas berlaku

Fakta: lihat [mutu](sprint2/mutu.json), [analisis lampu](sprint2/per-lampu.md),
[F1 per posisi](sprint2/per-posisi.md), [matriks seed 1](sprint2/matriks.md),
matriks seed lain dalam `results/`, dan catatan ablation tiap jalur.
Ringkasan akurasi per keadaan aktuator pada validasi G1:

- 123450037: PWM 0, akurasi rerata 0.6833; PWM 255, akurasi rerata 0.5833
- 123450040: PWM 0, akurasi rerata 0.3667; PWM 255, akurasi rerata 0.1458
- 123450078: PWM 0, akurasi rerata 0.2500; PWM 255, akurasi rerata 0.2500
- 123450091: PWM 0, akurasi rerata 0.4000; PWM 255, akurasi rerata 0.2500
- baseline: PWM 0, akurasi rerata 0.6167; PWM 255, akurasi rerata 0.3542

Angka di atas adalah pengamatan pada subset kecil yang komposisi posisinya
dapat berbeda. Hipotesis bahwa HOG lebih tahan perubahan warna belum
dibuktikan sebagai hubungan sebab-akibat dengan pencahayaan; perbedaan
lampu tidak boleh dipisahkan dari perbedaan posisi dan kelompok begitu saja.
Interval kamera sekitar lima detik juga tidak mengukur lintasan perpindahan
secara kontinu; label geser tetap dapat keliru pada transisi.

Interpretasi: geser memperbaiki pencocokan posisi pada rekaman ini; kemampuan
generalisasi kelompok tetap terbatas. Perbedaan kecil antarjalur tidak
ditafsirkan sebagai keunggulan yang pasti.

Jumlah data kecil. G0/G1 berbeda 96/144 bingkai; label berasal dari
rancangan setelah koreksi, bukan anotasi visual ulang penuh. Duduk/berdiri
dan 2/3 orang masih dapat tertukar. Analisis lampu berdasarkan aktuator,
bukan bukti sebab-akibat pengaruh cahaya. Tiga seed dan LOO G1-G3 bukan
evaluasi G4 atau jaminan generalisasi ke kamera/ruangan lain.
LOO dipakai sebagai pemeriksaan stabilitas eksploratif, bukan nested CV;
konfigurasi sebelumnya sudah dipilih memakai validasi G1.


## Pembagian kerja

| Anggota | NIM | Jalur/peran | Kartu |
|---|---|---|---|
| Labo Napitupulu | 123450037 | TL MobileNetV3-Small | #20, #26 |
| Aprilia Dewi Hutapea | 123450040 | CNN dan pembanding RF | #19, #23 |
| Givaro Ananta | 123450078 | Transformer dan integrasi | #22, #25, #27, #28 |
| Muhammad Ridwan | 123450091 | GRU dan protokol | #21, #24 |

Hasil eksperimen tersedia pada salinan calon integrasi. Pengajuan PR, Log Sprint,
dan draf Portofolio mengikuti status masing-masing di GitHub dan Workbench.

## Cara menjalankan ulang

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/reproduksi_sprint2.py --arsip-sesi data/arsip/tim31_sesi-20261123-120519.tar.gz --arsip-kamera data/arsip/tim31_web-20261123-120524-ed41.tar --loo
```

Di Linux/macOS, aktivasi dengan `source .venv/bin/activate`. Python 3.12.
Bobot MobileNetV3-Small ImageNet diunduh otomatis dari torchvision bila cache
belum ada. Untuk memilih wheel CPU dengan uv gunakan `uv pip install
--torch-backend cpu -r requirements.txt` pada lingkungan aktif.
Snapshot lengkap lingkungan CPU ada di `requirements-lock-cpu.txt`;
gunakan `uv pip install --torch-backend cpu -r requirements-lock-cpu.txt`
untuk mengunci juga dependensi transitif.

Urutan yang dijalankan wrapper: mutu → pytest → run_all seed 1/2/3 → analisis
→ pemeriksaan artefak → ekspor/ukur purwarupa → laporan. Tanpa wrapper,
setelah data siap gunakan `python run_all.py --seeds 1 2 3 --loo`.
Jangan menjalankan `--final`.


Pengujian pada salinan bersih calon integrasi menghasilkan 48 run terverifikasi dan 16 tes lolos. Tahapan aktual dicatat di `reports/sprint2/reproduksi-fedora-144.json`.
