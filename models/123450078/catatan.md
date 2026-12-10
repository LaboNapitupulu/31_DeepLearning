# Transformer · 123450078

Citra RGB 224×224 dibagi menjadi 49 patch 32×32. Patch diproyeksikan ke dimensi 64,
ditambah embedding posisi, dan diproses oleh dua Transformer encoder, masing-masing
dengan empat head. Mean pooling, LayerNorm, dan classifier menghasilkan empat logits.
Statistik kanal berasal dari split latih dan disimpan bersama checkpoint.

Konfigurasi awal memakai AdamW dengan LR 0,0003, dropout 0,1, weight decay 0,01,
batch 16, dan 10 epoch. AdamW mengadaptasi langkah pembaruan sambil memisahkan
penalti weight decay. Perbandingan LR 0,0001 dan 0,0003 serta dua ablation
tanpa dropout dan tanpa weight decay disiapkan untuk Sprint 2.

```bash
python run_all.py --simulasi --hanya 123450078 --tanpa-baseline
python models/123450078/run.py --seed 1
```

Validasi memakai evaluator starter. MAE disimpan bersama detail setiap run.
Artefak Fashion-MNIST lama direkam sebagai demo starter pada Sprint 0. Run primer
seed 1 mencatat akurasi 42,50% dan MAE 0,7250 orang di validasi. Ukuran ONNX
dan latensi laptop meja diukur pada Sprint 2.

## Sprint 2 — protokol Workbench 144 bingkai

Givaro Ananta (123450078) · Transformer dan integrasi · kartu #22, #25, #27, #28.

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.2500 | 0.1500 | 0.9167 |
| G1 | geser | 36 | 0.2778 | 0.2221 | 0.7222 |
| A1 | geser | 36 | 0.1944 | 0.1540 | 0.8889 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.1500 → 0.2221; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation augmentasi: F1 G1 0.2221 vs A1 0.1540; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.1960 ± 0.0242 |
| val_acc | 0.2500 ± 0.0278 |
| val_mae | 0.8241 ± 0.0893 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.2221, G2=0.2061, G3=0.3697; rerata 0.2660.
