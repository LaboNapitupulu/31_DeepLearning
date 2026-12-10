# Komparasi Sprint 2 — validasi lima posisi

Data uji G4 tidak dievaluasi.

Rincian audit data tercatat di `reports/sprint2/mutu.json`.

| Jalur | F1-makro rerata ± sb | Akurasi rerata ± sb | MAE orang rerata ± sb |
|---|---:|---:|---:|
| TL MobileNetV3-Small | 0.5881 ± 0.0055 | 0.6389 ± 0.0000 | 0.4074 ± 0.0424 |
| CNN | 0.2257 ± 0.0985 | 0.2685 ± 0.0976 | 1.0741 ± 0.0321 |
| Transformer | 0.1960 ± 0.0242 | 0.2500 ± 0.0278 | 0.8241 ± 0.0893 |
| GRU | 0.2800 ± 0.0776 | 0.3333 ± 0.0556 | 0.8889 ± 0.1111 |
| RF HOG+warna | 0.4983 ± 0.0924 | 0.5000 ± 0.0833 | 0.7685 ± 0.0699 |
| Starter dosen | 0.0571 ± 0.0000 | 0.1667 ± 0.0000 | 1.4722 ± 0.0000 |

Simpangan baku sampel memakai ddof=1. Angka ini bukan hasil uji akhir dan tidak langsung sebanding dengan target empat kelas Sprint 1.
