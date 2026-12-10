# Pembanding Random Forest — kartu T-23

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
