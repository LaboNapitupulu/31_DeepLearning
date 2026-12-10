# CNN dari nol · 123450040

Tiga blok konvolusi mempelajari ciri lokal, mulai dari tepi hingga pola yang lebih
luas. Pooling spasial 2×2 sebelum classifier mempertahankan informasi kasar tentang
letak pola di dalam citra. Konfigurasi awal memakai AdamW (LR 0,001), weight decay
0,01, dan dropout 0,2. AdamW mengadaptasi langkah pembaruan per parameter dan memberi
kontrol weight decay yang terpisah.

Jalur diuji dengan `python run_all.py --simulasi --hanya 123450040 --tanpa-baseline`.
Untuk Sprint 2, kandidat variasi adalah penghilangan dropout dan pooling 1×1, dengan
split serta seed yang sama. Run primer seed 1 mencatat akurasi 47,50% dan MAE 0,7000 orang di validasi.

## Sprint 2 — protokol Workbench 144 bingkai

Aprilia Dewi Hutapea (123450040) · CNN dan pembanding RF · kartu #19, #23.

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.0833 | 0.0500 | 0.8333 |
| G1 | geser | 36 | 0.3611 | 0.3171 | 1.0556 |
| A1 | geser | 36 | 0.2778 | 0.2069 | 1.2500 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.0500 → 0.3171; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation augmentasi: F1 G1 0.3171 vs A1 0.2069; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.2257 ± 0.0985 |
| val_acc | 0.2685 ± 0.0976 |
| val_mae | 1.0741 ± 0.0321 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.3171, G2=0.6552, G3=0.5122; rerata 0.4948.
