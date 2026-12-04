# Komparasi okupansi · data simulasi

Sidik data: `e54da1cb0a418554df8ea92bb019968a`.
Jumlah citra latih/validasi/uji: 160 / 80 / 80.

| Komponen | Jalur | Seed | Val akurasi (%) | Val macro-F1 | Val MAE | Test akurasi (%) | Test MAE | Detik |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Starter | baseline | 1 | 58.75 | 0.6189 | 0.4625 | — | — | 1.80 |
| Pembanding | rf_hog_color | 1 | 100.00 | 1.0000 | 0.0000 | — | — | 0.86 |
| 123450037 | tl | 1 | 40.00 | 0.1429 | 0.8000 | — | — | 8.89 |
| 123450040 | cnn | 1 | 50.00 | 0.3205 | 0.6000 | — | — | 2.35 |
| 123450078 | trf | 1 | 40.00 | 0.3562 | 0.7875 | — | — | 1.89 |
| 123450091 | rnn | 1 | 40.00 | 0.1429 | 0.8000 | — | — | 3.30 |

Hasil dari citra sintetis untuk memeriksa alur eksekusi.

Perintah reproduksi dari akar repo:

```bash
python run_all.py --simulasi --seeds 1
```

Uji dijalankan dua kali dengan data hash yang sama. Model jaringan dilatih satu
epoch. MobileNetV2 memakai bobot awal acak dalam uji alur ini.
