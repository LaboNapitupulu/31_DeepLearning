# 04 · CNN dari nol

Kartu Workbench #11–#12 · Aprilia Dewi Hutapea (123450040).

[CNN](../../models/123450040/run.py) memiliki tiga blok konvolusi. Pooling spasial diikuti classifier dengan empat keluaran untuk kelas 0–3 orang. Run integrasi primer seed 1 pada 40 citra validasi G1 menghasilkan akurasi **47,50%**, macro-F1 **0,379570**, dan MAE **0,725 orang**. Run awal PR #16 menghasilkan akurasi 47,50%, macro-F1 0,390681, dan MAE 0,700 orang.

- [Catatan model](../../models/123450040/catatan.md) dan [laporan individu](../../reports/individu/123450040.md)
- [Metrik validasi](../../results/123450040/metrics.json), [detail](../../results/123450040/detail.json), dan [prediksi](../../results/123450040/pred_val.npy)
- [Daftar berkas](berkas.txt)

## Uji simulasi #11

Uji inferensi dua citra memakai tensor RGB `(2, 3, 224, 224)` dan menghasilkan
logit `(2, 4)` untuk empat kelas. Jalankan dari akar repositori setelah
dependensi terpasang.

```bash
python -u -B run_all.py --simulasi --seeds 1 --hanya 123450040 --tanpa-baseline
```

Berikut keluaran CNN dari [uji enam komponen](../08_integrasi/simulasi.md).

```text
cnn epoch 1/1: loss_latih=1.235030
{"val_acc": 0.5, "val_macro_f1": 0.320513} → results/123450040/seed_1/metrics.json
123450040, seed 1: MAE {'val_mae': 0.6}
```

Uji memakai 160 citra latih dan 80 citra validasi sintetis. Perintah khusus
CNN menyimpan hasil di `results/simulasi/uji-123450040/123450040/`.
