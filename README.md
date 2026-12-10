# Tim 31 — Estimasi okupansi area meja dari citra

**MobileNetV3-Small** terpilih sebagai purwarupa dengan F1-makro **0,5881 ± 0,0055** dan median latensi **1,952 ms** pada CPU.

Pertanyaan: dapatkah satu bingkai kamera membedakan 0 orang, satu orang
duduk/berdiri, dua, dan tiga orang di depan meja? Hasil posisi juga dipetakan
ke jumlah untuk penghitungan okupansi. Sprint 2 memakai rekaman Sprint 1;
tidak ada pengambilan data baru dan tidak ada evaluasi data uji G4.

## Data dan protokol

Sesi `sesi-20261123-120519` + kamera `web-20261123-120524-ed41` dari
[Meja 5 Volt](https://sd.itera.ac.id/workbench/meja-5volt#data-meja).
Arsip tersebut berisi 193 foto mentah dengan median interval kamera 4,9842 detik.
Jendela terkoreksi [awal kondisi+10,5, awal+15,0) s menghasilkan 144 bingkai;
latih G2/G3=72, validasi G1=36, G4=36 terkunci.

Label lima posisi; MAE memakai jumlah [0,1,1,2,3]. Normalisasi hanya latih;
augmentasi cermin/geser/kecerahan hanya latih. Lampu dipasangkan pada waktu
foto dari aktuator. [PROTOKOL](src/protokol/PROTOKOL.md).

## Komparasi tiga seed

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

## Purwarupa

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

Artefak dan metadata tersedia pada `purwarupa/`. Input RGB, ukuran diproses
224×224; keluaran posisi dan jumlah orang. Contoh di atas hanya validasi G1.

## Bukti reproduksi

Pengujian pada salinan bersih calon integrasi menghasilkan 48 run terverifikasi dan 16 tes lolos. Tahapan aktual dicatat di `reports/sprint2/reproduksi-fedora-144.json`.

## Batas berlaku

Jumlah data kecil. G0/G1 berbeda 96/144 bingkai; label berasal dari
rancangan setelah koreksi, bukan anotasi visual ulang penuh. Duduk/berdiri
dan 2/3 orang masih dapat tertukar. Analisis lampu berdasarkan aktuator,
bukan bukti sebab-akibat pengaruh cahaya. Tiga seed dan LOO G1-G3 bukan
evaluasi G4 atau jaminan generalisasi ke kamera/ruangan lain.
LOO dipakai sebagai pemeriksaan stabilitas eksploratif, bukan nested CV;
konfigurasi sebelumnya sudah dipilih memakai validasi G1.


## Anggota dan dokumen

| Anggota | NIM | Jalur/peran | Kartu |
|---|---|---|---|
| Labo Napitupulu | 123450037 | TL MobileNetV3-Small | #20, #26 |
| Aprilia Dewi Hutapea | 123450040 | CNN dan pembanding RF | #19, #23 |
| Givaro Ananta | 123450078 | Transformer dan integrasi | #22, #25, #27, #28 |
| Muhammad Ridwan | 123450091 | GRU dan protokol | #21, #24 |

- [Laporan tim](reports/tim.md), [hasil komparasi](reports/hasil_komparasi.md)
- [Analisis lampu](reports/sprint2/per-lampu.md), [verifikasi artefak](reports/sprint2/verifikasi-artefak.json)
- [F1 per posisi](reports/sprint2/per-posisi.md), [matriks kebingungan](reports/sprint2/matriks.md)
- [Urutan penerapan paket dan PR](docs/SPRINT2-URUTAN-PR.md)
- [Catatan penggunaan alat bantu](AI_LOG.md)

## Arsip Sprint 1

[Video demo](https://drive.google.com/file/d/1SSENODW6TGfoZSxkIcr_du-m5E-u_YLp/view?usp=sharing)
dan [dokumen demo](sprint/10_rekaman-demo/README.md). Angka empat kelas
Sprint 1 tidak langsung dibandingkan dengan lima posisi pada Sprint 2.
