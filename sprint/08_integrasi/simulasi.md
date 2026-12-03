# Kartu #6 · Runner tim pada data simulasi

Givaro Ananta (123450078). [Runner tim](../../run_all.py) menjalankan empat model, Random Forest, dan baseline starter. Run simulasi seed 1 memakai 160 citra latih, 80 validasi, dan 80 uji dengan hash **e54da1cb0a418554df8ea92bb019968a**.

| Komponen | Jalur | Seed | Val akurasi (%) | Val macro-F1 | Val MAE | Test akurasi (%) | Test MAE | Detik |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Starter | baseline | 1 | 58.75 | 0.6189 | 0.4625 | — | — | 1.80 |
| Pembanding | rf_hog_color | 1 | 100.00 | 1.0000 | 0.0000 | — | — | 0.86 |
| 123450037 | tl | 1 | 40.00 | 0.1429 | 0.8000 | — | — | 8.89 |
| 123450040 | cnn | 1 | 50.00 | 0.3205 | 0.6000 | — | — | 2.35 |
| 123450078 | trf | 1 | 40.00 | 0.3562 | 0.7875 | — | — | 1.89 |
| 123450091 | rnn | 1 | 40.00 | 0.1429 | 0.8000 | — | — | 3.30 |

## Uji ulang runner

```bash
python -u -B run_all.py --simulasi --seeds 1
```

Keenam komponen selesai dengan kode keluar 0. Split simulasi tetap
160 citra latih, 80 validasi, dan 80 uji. Hash run ulang adalah
`d712ff7f29dd0162d931ca766cc09fbf`, dengan metrik validasi yang sama dengan
tabel run awal. Keluaran sintetis disimpan di `results/simulasi/`.
Artefak primer memakai hash `ae9811140ba30965a9d7c5e94fabd85d`.

Runner simulasi masuk ke `main` melalui [PR #22](https://github.com/LaboNapitupulu/31_DeepLearning/pull/22).

| Anggota | Folder | Bukti kontribusi awal |
|---|---|---|
| Labo Napitupulu | `models/123450037/` | [a330831](https://github.com/LaboNapitupulu/31_DeepLearning/commit/a330831) menginisialisasi jalur transfer learning. |
| Aprilia Dewi Hutapea | `models/123450040/` | [14a961d](https://github.com/LaboNapitupulu/31_DeepLearning/commit/14a961d) menambahkan CNN dan laporan. |
| Givaro Ananta | `models/123450078/` | [0f9658a](https://github.com/LaboNapitupulu/31_DeepLearning/commit/0f9658a) menambahkan kerangka awal. |
| Muhammad Ridwan | `models/123450091/` | [dc43285](https://github.com/LaboNapitupulu/31_DeepLearning/commit/dc43285) menyiapkan laporan dan [4f3bfa9](https://github.com/LaboNapitupulu/31_DeepLearning/commit/4f3bfa9) mengintegrasikan GRU. |

## Log eksekusi

Lokasi Python dan nama direktori sementara diringkas. Run memakai PyTorch
2.14.0+cpu, NumPy 2.5.3, Pillow 12.3.0, dan scikit-learn 1.9.1.

```text
$ python -m src.protokol.simulasi
Pasangan 1: 320 citra, kondisi terpakai per kelompok {'G1': 40, 'G2': 40, 'G3': 40, 'G4': 40}.
simulasi: {'train': 160, 'val': 80, 'test': 80} | kelompok {'train': ['G2', 'G3'], 'val': ['G1'], 'test': ['G4']}
data_hash: d712ff7f29dd0162d931ca766cc09fbf
$ python run_all.py --_simulasi-terisolasi --seeds 1
$ python -m src.common.baseline --seed 1
{"val_acc": 0.5875, "val_macro_f1": 0.618855} → results/baseline/metrics.json
$ python -m src.pembanding.run --seed 1
{"val_acc": 1.0, "val_macro_f1": 1.0} → results/baseline/seed_1/metrics.json
baseline, seed 1: MAE {'val_mae': 0.0}
$ python models/123450037/run.py --seed 1 --epochs 1 --bobot-acak-simulasi
tl epoch 1/1: loss_latih=1.383552
{"val_acc": 0.4, "val_macro_f1": 0.142857} → results/123450037/seed_1/metrics.json
123450037, seed 1: MAE {'val_mae': 0.8}
$ python models/123450040/run.py --seed 1 --epochs 1
cnn epoch 1/1: loss_latih=1.235030
{"val_acc": 0.5, "val_macro_f1": 0.320513} → results/123450040/seed_1/metrics.json
123450040, seed 1: MAE {'val_mae': 0.6}
$ python models/123450078/run.py --seed 1 --epochs 1
trf epoch 1/1: loss_latih=1.537216
{"val_acc": 0.4, "val_macro_f1": 0.356217} → results/123450078/seed_1/metrics.json
123450078, seed 1: MAE {'val_mae': 0.7875}
$ python models/123450091/run.py --seed 1 --epochs 1
rnn epoch 1/1: loss_latih=1.405232
{"val_acc": 0.4, "val_macro_f1": 0.142857} → results/123450091/seed_1/metrics.json
123450091, seed 1: MAE {'val_mae': 0.8}
Tabel komparasi: <direktori-simulasi-sementara>/reports/hasil_komparasi.md
Artefak simulasi: results/simulasi
```
