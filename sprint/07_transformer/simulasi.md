# Kartu #15 · Transformer pada data simulasi

Givaro Ananta (123450078). [Kode model](../../models/123450078/run.py).

Hasil dari uji alur seed 1 pada citra sintetis. Split latih, validasi, dan uji berisi 160, 80, dan 80 citra. Hash data pada run tercatat adalah **e54da1cb0a418554df8ea92bb019968a**.

| Komponen | Jalur | Seed | Val akurasi (%) | Val macro-F1 | Val MAE | Test akurasi (%) | Test MAE | Detik |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 123450078 | trf | 1 | 40.00 | 0.3562 | 0.7875 | — | — | 1.89 |

## Uji ulang kerangka

Uji inferensi dengan dua citra menghasilkan masukan RGB `(2, 3, 224, 224)`.
Transformer memakai 49 patch 32×32 dengan embedding `(2, 49, 64)`.
Keluaran `(2, 4)` berisi logit untuk kelas okupansi 0–3.

```bash
python -u -B run_all.py --simulasi --seeds 1 --hanya 123450078 --tanpa-baseline
```

Cuplikan dari [run ulang enam komponen](../08_integrasi/simulasi.md) dengan
seed 1 dan satu epoch:

```text
trf epoch 1/1: loss_latih=1.537216
{"val_acc": 0.4, "val_macro_f1": 0.356217} → results/123450078/seed_1/metrics.json
123450078, seed 1: MAE {'val_mae': 0.7875}
```

Hash simulasi run ulang adalah `d712ff7f29dd0162d931ca766cc09fbf`. Perintah
khusus Transformer menyimpan hasil di `results/simulasi/uji-123450078/123450078/`.
