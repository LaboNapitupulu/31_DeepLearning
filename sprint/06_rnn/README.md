# 06 · GRU atas baris citra

Kartu Workbench #17–#18 · Muhammad Ridwan (123450091).

[Model GRU](../../models/123450091/run.py) membaca baris citra hasil pooling sebagai urutan spasial dan menghasilkan empat logits. Pada 40 citra validasi G1 dengan seed 1, akurasi mencapai **57,50%**, macro-F1 **0,4157**, dan MAE **0,6250 orang**.

- [Catatan model](../../models/123450091/catatan.md) dan [laporan individu](../../reports/individu/123450091.md)
- [Metrik](../../results/123450091/metrics.json), [detail](../../results/123450091/detail.json), dan [prediksi](../../results/123450091/pred_val.npy)

## Uji simulasi #17

Uji inferensi dua citra memakai masukan RGB `(2, 3, 224, 224)`.
Pooling 4×4 membentuk 56 baris, dengan tensor urutan `(2, 56, 168)`
sebelum proyeksi menjadi `(2, 56, 64)`. GRU menghasilkan logit `(2, 4)`.
Jalankan dari akar repositori setelah dependensi terpasang.

```bash
python -u -B run_all.py --simulasi --seeds 1 --hanya 123450091 --tanpa-baseline
```

Berikut keluaran GRU dari [uji enam komponen](../08_integrasi/simulasi.md).

```text
rnn epoch 1/1: loss_latih=1.405232
{"val_acc": 0.4, "val_macro_f1": 0.142857} → results/123450091/seed_1/metrics.json
123450091, seed 1: MAE {'val_mae': 0.8}
```

Uji memakai 160 citra latih dan 80 citra validasi sintetis. Perintah khusus
GRU menyimpan hasil di `results/simulasi/uji-123450091/123450091/`.
