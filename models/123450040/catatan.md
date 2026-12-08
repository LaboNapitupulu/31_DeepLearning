# CNN dari nol · 123450040

Tiga blok konvolusi mempelajari ciri lokal, mulai dari tepi hingga pola yang lebih
luas. Pooling spasial 2×2 sebelum classifier mempertahankan informasi kasar tentang
letak pola di dalam citra. Konfigurasi awal memakai AdamW (LR 0,001), weight decay
0,01, dan dropout 0,2. AdamW mengadaptasi langkah pembaruan per parameter dan memberi
kontrol weight decay yang terpisah.

Jalur diuji dengan `python run_all.py --simulasi --hanya 123450040 --tanpa-baseline`.
Untuk Sprint 2, kandidat variasi adalah penghilangan dropout dan pooling 1×1, dengan
split serta seed yang sama. Run primer seed 1 mencatat akurasi 47,50% dan MAE 0,7000 orang di validasi.

## Sprint 2 — lima posisi, 7 Desember 2026

Aprilia Dewi Hutapea (123450040) · CNN dan pembanding RF · kartu #19, #23.

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.0833 | 0.0500 | 0.7917 |
| G1 | geser | 36 | 0.3889 | 0.3356 | 0.9722 |
| A1 | geser | 36 | 0.2778 | 0.2057 | 1.2222 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.0500 → 0.3356; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation augmentasi: F1 G1 0.3356 vs A1 0.2057; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.2375 ± 0.1083 |
| val_acc | 0.2870 ± 0.1123 |
| val_mae | 1.0185 ± 0.0424 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.3356, G2=0.6552, G3=0.5122; rerata 0.5010.

Hash aktual: `9c461b24b6bed7c90d7f8430f6fb20af`. Hash acuan pembimbing `29e0f18e89b65cbb209ee2dae782784d` belum sama; butuh konfirmasi/paket referensi.
Artefak tiga seed disimpan terpisah pada `results/<nim>/sprint2/final/seed_1..3/`; metrics utama mewakili seed 1, bukan rerata yang disamarkan sebagai satu seed.
Angka berasal dari artefak eksekusi CPU; perangkat dicatat pada metrics.json dan laporan reproduksi. Paket awal disiapkan terpusat pada laptop Labo. Anggota penerima paket wajib meninjau kode dan mencatat hasil pengulangan sendiri sebelum mengajukan PR. Data uji tidak dievaluasi.

### Pembanding non-DL (#23)

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.1667 | 0.1070 | 0.9167 |
| G1 | geser | 36 | 0.5833 | 0.5936 | 0.6944 |
| HOG | geser | 36 | 0.5000 | 0.4894 | 0.7778 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.1070 → 0.5936; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation fitur: F1 G1 0.5936 vs HOG 0.4894; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.4983 ± 0.0924 |
| val_acc | 0.5000 ± 0.0833 |
| val_mae | 0.7685 ± 0.0699 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.5936, G2=0.6886, G3=0.5444; rerata 0.6089.

Hash aktual: `9c461b24b6bed7c90d7f8430f6fb20af`. Hash acuan pembimbing `29e0f18e89b65cbb209ee2dae782784d` belum sama; butuh konfirmasi/paket referensi.
Artefak tiga seed disimpan terpisah pada `results/<nim>/sprint2/final/seed_1..3/`; metrics utama mewakili seed 1, bukan rerata yang disamarkan sebagai satu seed.
Angka berasal dari artefak eksekusi CPU; perangkat dicatat pada metrics.json dan laporan reproduksi. Paket awal disiapkan terpusat pada laptop Labo. Anggota penerima paket wajib meninjau kode dan mencatat hasil pengulangan sendiri sebelum mengajukan PR. Data uji tidak dievaluasi.
