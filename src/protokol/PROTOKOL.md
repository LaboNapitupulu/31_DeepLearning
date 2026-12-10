# Protokol evaluasi Tim 31

## Versi aktif Sprint 2 — 7 Desember 2026

Data sumber tetap rekaman Sprint 1, **tanpa perekaman ulang**:
`sesi-20261123-120519` dan `web-20261123-120524-ed41` dari halaman resmi
Meja 5 Volt. Kamera asli berisi 193 JPEG 640×480 dengan interval median
4,9842 detik. Paket kurasi 160 foto tidak digunakan untuk rekonstruksi ini.

| Butir | Ketentuan Sprint 2 |
|---|---|
| Target | Lima posisi: 0 orang, 1 duduk, 1 berdiri, 2 orang, 3 orang; ID 0–4 |
| MAE jumlah | ID posisi dipetakan ke jumlah `[0, 1, 1, 2, 3]`; selisih ID kelas bukan MAE jumlah |
| G0 sebelum koreksi | `[t_mulai_host+1, t_mulai_host+4)`; 96 bingkai, 24 per kelompok |
| G1 sesudah koreksi | `[t_mulai_host+10.5, t_mulai_host+15)`; 144 bingkai, 36 per kelompok |
| Batas waktu | Kiri inklusif dan kanan eksklusif; foto asli tidak boleh digandakan pada kondisi lain |
| Label | Kolom orang pada kondisi asal yang jendelanya digeser; tidak menyalin label dari nomor JPEG kurasi |
| Lampu | Nilai aktuator terakhir pada/sebelum timestamp foto; boolean 0/1 dinormalkan menjadi 0/255 |
| Keterangan lampu | Jangan menamai nilai sebagai nyala/mati tanpa kalibrasi fisik; tabel memakai PWM 0/255 |
| Praproses | Orientasi EXIF, RGB, bilinear 224×224 |
| Split utama | Latih G2/G3 (72), validasi G1 (36), G4 (36) terkunci |
| LOO tambahan | Tinggalkan satu dari G1/G2/G3 untuk validasi; G4 tidak masuk putaran mana pun |
| Normalisasi | Mean/std hanya dari latih pada setiap split/fold |
| Augmentasi | Hanya latih: cermin horizontal, translasi hingga 5%, kecerahan ±20% |
| Ablation | G0/G1 wajib; G1 tanpa augmentasi vs A1 dengan augmentasi pada seed 1 |
| Pemilihan akhir | Dari varian terkoreksi memakai F1-makro seed 1, lalu MAE dan kesederhanaan bila seri; selanjutnya seed 1/2/3 |
| Non-DL | Ablation HOG saja vs HOG+warna; RF berbobot kelas seimbang |
| Metrik | F1-makro selalu lima kelas (zero division=0), akurasi posisi, MAE jumlah, matriks kebingungan, per lampu |
| Agregasi | Rerata ± simpangan baku sampel (ddof=1), terpisah dari LOO kelompok |
| Larangan uji | `--final` ditolak pada semua entry point Sprint 2; loader umum tidak mengembalikan G4 |

`python -m src.protokol.mutu` membangun kedua versi, memeriksa sidik label
dan aktuator terhadap manifest arsip resmi, lalu mencatat kelengkapan,
selang kamera, dan koreksi lampu. Terdapat 63 foto terkoreksi yang keadaan
lampunya berbeda dari nilai rancangan kondisi asal. `python -m pytest -q`
menguji pemotong, pemisahan kelompok, pemetaan jumlah, dan model lima kelas.

**Hash acuan belum terkonfirmasi:** kartu mencantumkan
`29e0f18e89b65cbb209ee2dae782784d`. Implementasi ini menghasilkan hash aktual
`9c461b24b6bed7c90d7f8430f6fb20af`. Penyebab perbedaan belum dapat dipastikan
tanpa paket acuan; format, jalur, maupun konten dapat memengaruhi hash.
Jumlah 144 bingkai saja belum membuktikan implementasinya identik. Paket
implementasi acuan belum tersedia. Semua anggota harus memakai hash aktual yang sama,
tetapi kriteria kesamaan terhadap hash pembimbing **belum dinyatakan
terpenuhi**. Minta konfirmasi/paket acuan; jangan mengganti data_hash secara
manual. `python -m src.protokol.mutu --strict-hash` akan menolak mismatch.

G0/G1 juga berbeda jumlah dan identitas frame (96 vs 144). Perbandingannya
menunjukkan pengaruh perubahan protokol sebagai satu paket; bukan estimasi
kausal murni pengaruh geser. Label rancangan setelah koreksi belum menjadi
anotasi visual sempurna. Validasi kelompok kecil dan tiga seed bukan bukti
generalisasi ke ruangan, kamera, atau partisipan lain. Foto partisipan tidak
dipublikasikan; contoh inferensi berupa tabel tanpa foto.

## Arsip penjelasan Sprint 1 (bukan protokol aktif)

Protokol diajukan melalui [PR #9](https://github.com/LaboNapitupulu/31_DeepLearning/pull/9)
dan sudah masuk ke `main`. Dokumen masih berstatus draf. Verifikasi partisipan
pada foto pelengkap dan konfirmasi pembimbing diperlukan sebelum protokol dibekukan.

| Butir | Ketentuan |
|---|---|
| Sumber | Arsip eksperimen dan indeks kamera Tim 31 dari Meja 5 Volt Workbench. |
| Target | Dataset yang telah disesuaikan memakai kelas 0–3 dari kolom `okupansi` pada anotasi visual. Duduk dan berdiri untuk satu orang sama-sama kelas 1. |
| Pencocokan | Setiap JPEG memiliki satu anotasi. Waktu pengambilannya diperiksa terhadap indeks kamera. Pemrosesan rekaman mentah memakai jendela `t_mulai_host + 1 ≤ t_host < t_selesai_host` dan label rancangan. |
| Praproses | Koreksi orientasi EXIF, konversi RGB, ubah ukuran menjadi 224×224 dengan interpolasi bilinear. Pemuat mengembalikan array uint8 NHWC. |
| Unit pembagian | G1–G4. Peserta dalam satu kelompok harus unik antargrup. Semua citra suatu kelompok berada pada satu bagian. |
| Split yang dipakai | Gunakan `src.common.split.indeks` pada **daftar kelompok**, seed 2026. G2/G3 untuk latih, G1 untuk validasi, G4 untuk uji. |
| Normalisasi | Model jaringan menghitung rerata dan simpangan baku kanal dari data latih. |
| Metrik | Akurasi dan MAE dalam satuan orang. Macro-F1 dicatat oleh evaluator starter. |
| Sprint 1 | Validasi dengan seed 1 pada data primer untuk setiap jalur dan pembanding. |
| Sprint 2 | Tiga seed pada konfigurasi akhir. Catat tuning, minimal dua variasi, serta ukuran ONNX dan latensi laptop meja. |
| Data uji | Dievaluasi sekali pada sprint terakhir oleh Penjaga Data. |
| Anggaran | Maksimal 20 menit per pelatihan di CPU laptop, mengikuti arahan pembimbing. |
| Sidik data | SHA-256 starter mencakup NPZ dan provenance. NPZ menyimpan citra dan indeks split. Provenance mencatat identitas sesi dan SHA-256 sumber setiap citra, indeks dan label. |

Dataset disesuaikan menjadi 160 citra dengan pembagian 80 latih, 40 validasi,
dan 40 uji. Delapan belas foto
pelengkap di luar blok memakai kelompok alokasi; identitas partisipannya
belum dikonfirmasi dari lembar sesi. Hasil validasi menggunakan pembagian
kelompok tersebut. Distribusi kelas dan selisih dari target tercatat di
`data/CATATAN-SESI.md`. Run awal Sprint 1 memakai 96 citra dengan `data_hash`
`689ba8e82130836bd05fccc993943d06`. Sumber dan pemeriksaan mutu dicatat di
`data/CATATAN-SESI.md`. Pada jalur rekaman mentah, kondisi yang terganggu
dapat dikeluarkan lewat `--keluarkan` dengan nomor pasangan, nomor kondisi,
dan alasan.

## Hasil uji pemisahan kelompok

Simulasi sintetis tim mencatat 160 kondisi dengan 40 kondisi per kelompok.
Bingkai pada detik 0,5 dibuang. Dua bingkai pada detik 2 dan 2,5 dipakai dari
setiap kondisi. Hasil simulasi dapat diperiksa pada
[log runner simulasi](../../sprint/08_integrasi/simulasi.md).

| Bagian | ID kelompok | Citra sintetis | Citra primer |
|---|---|---:|---:|
| Latih | G2, G3 | 160 | 80 |
| Validasi | G1 | 80 | 40 |
| Uji | G4 | 80 | 40 |

Ketiga pasangan split memiliki irisan ID kelompok kosong. Pada dataset
primer, 160 indeks muncul tepat sekali dan label di NPZ sesuai dengan
provenance per citra. Jalankan `python -B sprint/10_rekaman-demo/periksa_data.py`
dari akar repo dengan paket primer untuk memeriksa bentuk data, ID kelompok,
dan hash. Uji ini memeriksa ID kelompok alokasi. Identitas partisipan pada
18 foto pelengkap belum terkonfirmasi terhadap lembar sesi.
