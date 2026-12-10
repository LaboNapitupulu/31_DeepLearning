# RNN atas baris citra · 123450091

Average pooling 4×4 menghasilkan citra 56×56. Setiap baris diproyeksikan ke vektor
berukuran 64 dan dibaca GRU sebagai satu langkah urutan spasial. Keadaan tersembunyi
terakhir diproyeksikan ke empat kelas. Konfigurasi awal memakai AdamW (LR 0,001),
dropout 0,2, dan weight decay 0,01 untuk mengendalikan pembelajaran pada data kecil.

Jalur diuji dengan `python run_all.py --simulasi --hanya 123450091 --tanpa-baseline`.
Kandidat Sprint 2 adalah mengubah ukuran pooling dan mengevaluasi dampak dropout.
Run primer seed 1 mencatat akurasi 57,50% dan MAE 0,6250 orang di validasi.

## Sprint 2 — protokol Workbench 144 bingkai

Muhammad Ridwan (123450091) · GRU dan protokol · kartu #21, #24.

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.1250 | 0.0545 | 0.6667 |
| G1 | geser | 36 | 0.3333 | 0.2763 | 0.8889 |
| A1 | geser | 36 | 0.3333 | 0.2652 | 1.0556 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.0545 → 0.2763; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation augmentasi: F1 G1 0.2763 vs A1 0.2652; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.2800 ± 0.0776 |
| val_acc | 0.3333 ± 0.0556 |
| val_mae | 0.8889 ± 0.1111 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.2763, G2=0.4347, G3=0.4912; rerata 0.4008.
