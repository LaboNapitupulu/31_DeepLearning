# Transfer learning MobileNetV2 · 123450037

Ekstraktor MobileNetV2 ImageNet dibekukan pada konfigurasi awal dan classifier
empat kelas dilatih dengan AdamW (LR 0,001), dropout 0,2, dan weight decay 0,01.
Dengan pembekuan, jumlah parameter yang diperbarui lebih kecil sehingga run awal
lebih ringan. Opsi `--fine-tune` membuka ekstraktor untuk percobaan berikutnya.
Rerata dan simpangan baku kanal dihitung dari citra latih sesuai protokol tim.

Untuk tugas #13, jalankan `python models/123450037/run.py --seed 1 --simulasi
--bobot data/mobilenet_v2-7ebf99e0.pth`. Helper menyalin kode ke direktori baru di
`results/simulasi/123450037/`, membangkitkan data sintetis tim, lalu melatih dan
menilai MobileNetV2 memakai pemuat dan evaluator yang sama. Statistik normalisasi
dihitung dari split latih simulasi. Data primer dan artefak hasil primer tidak
ditimpa; sidik berkasnya diperiksa sebelum dan sesudah eksekusi.

Bobot ImageNet digunakan pada uji lokal. `--bobot-acak-simulasi` hanya tersedia
untuk uji mekanisme tanpa pralatih dan tidak boleh dipakai pada data primer.
Simulasi tidak menerima `--final`. Bukti tugas #13, perintah reproduksi, dan
batas interpretasi hasil ada di `sprint/05_transfer-learning/README.md`.

Kandidat Sprint 2 adalah menguji pembekuan ekstraktor dan dropout. Run primer
seed 1 yang diterima dari tim mencatat akurasi 65,00% dan MAE 0,4250 orang di
validasi; uji simulasi lokal tidak mengganti hasil tersebut.

## Run primer lokal tugas #14

Pada 27 November 2026, seed 1 dilatih ulang dengan konfigurasi yang sama
pada data primer (80 latih G2/G3, 40 validasi G1). Prediksi validasi identik
dengan hasil tim: akurasi 65%, macro-F1 0,431818, MAE 0,425 orang. Durasi
tercatat di laptop Labo 11,758 detik. Data uji G4 tidak dievaluasi.

Pembanding Histogram RGB + HOG + Random Forest pada hash yang sama mencapai
60%, macro-F1 0,541259, MAE 0,600. TL unggul 5 poin persentase akurasi dan
MAE lebih rendah 0,175 orang, tetapi macro-F1 lebih rendah. Seluruh contoh
kelas 2 dan 3 pada validasi masih salah. Jangan memakai angka simulasi
97,5% untuk menyatakan kemampuan pada data primer.

Artefak primer utama sekarang berasal dari run lokal. Artefak awal tim
diarsipkan di `results/123450037/arsip_tim_seed_1/`. Log dan pemeriksaan
ulang metrics serta checkpoint ada di `sprint/05_transfer-learning/`.

## Sprint 2 — lima posisi, 7 Desember 2026

Labo Napitupulu (123450037) · TL MobileNetV3-Small · kartu #20, #26.

| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |
|---|---|---:|---:|---:|---:|
| G0 | k | 24 | 0.1667 | 0.1071 | 0.7917 |
| G1 | geser | 36 | 0.6389 | 0.5944 | 0.3611 |
| A1 | geser | 36 | 0.6111 | 0.5788 | 0.4167 |

Konfigurasi akhir: **G1**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.
Kesimpulan ablation geser: F1 berubah 0.1071 → 0.5944; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan.
Kesimpulan ablation augmentasi: F1 G1 0.5944 vs A1 0.5788; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik.

| Metrik akhir | Rerata ± simpangan baku sampel |
|---|---:|
| val_macro_f1 | 0.5881 ± 0.0055 |
| val_acc | 0.6389 ± 0.0000 |
| val_mae | 0.4074 ± 0.0424 |

LOO pengembangan (seed 1; G4 tetap terkunci): G1=0.5944, G2=0.6528, G3=0.6904; rerata 0.6459.

Hash aktual: `9c461b24b6bed7c90d7f8430f6fb20af`. Hash acuan pembimbing `29e0f18e89b65cbb209ee2dae782784d` belum sama; butuh konfirmasi/paket referensi.
Artefak tiga seed disimpan terpisah pada `results/<nim>/sprint2/final/seed_1..3/`; metrics utama mewakili seed 1, bukan rerata yang disamarkan sebagai satu seed.
Angka berasal dari artefak eksekusi CPU; perangkat dicatat pada metrics.json dan laporan reproduksi. Paket awal disiapkan terpusat pada laptop Labo. Anggota penerima paket wajib meninjau kode dan mencatat hasil pengulangan sendiri sebelum mengajukan PR. Data uji tidak dievaluasi.

### Verifikasi ulang 8 Desember 2026

Pelatihan ulang pada main setelah PR Ridwan dan Aprilia: 9 run TL (G0/G1/A1, final seed 1–3, LOO G1–G3) selesai. Sembilan tes protokol/TL lolos. Metrik dihitung ulang dari prediksi dan indeks; artefak ONNX cocok pada seluruh 36 validasi. Bukti dan SHA256 artefak: `reports/sprint2/verifikasi-labo.json`. G4 tidak dievaluasi.
