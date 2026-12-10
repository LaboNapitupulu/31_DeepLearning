# Penerapan paket Sprint 2 Tim 31

Paket disiapkan bersama di laptop Labo. Masing-masing anggota perlu membaca,
memeriksa, dan mengulangi bagian yang menjadi tanggung jawabnya sebelum
mengajukan PR. Jangan mengklaim hasil telah dijalankan sendiri bila hanya
menyalin artefak yang disediakan.

## Urutan yang menghindari konflik

1. Ridwan (#24/#21): protokol, kontrak lima kelas, helper bersama, pengujian,
   dependensi, dan GRU. Review dan merge paket ini lebih dahulu.
2. Aprilia (#19/#23): CNN dan pembanding RF; Labo (#20/#26): TL dan purwarupa.
   Keduanya dapat dikerjakan paralel setelah perubahan Ridwan masuk main.
3. Givaro (#22/#25/#27/#28): Transformer, integrasi runner, analisis, laporan
   dan README. Terapkan paket Givaro setelah PR Aprilia dan Labo masuk main,
   karena paket ini juga menguji seluruh model. Setelah digabung, ulangi reproduksi dari klon bersih,
   lalu impor Portofolio sebagai draf.

Untuk meninjau keseluruhan calon integrasi lebih awal, semua ZIP dapat
diterapkan berurutan pada salinan repo khusus pemeriksaan. Jangan push
seluruh paket anggota lain sebagai kontribusi individu tanpa koordinasi.

## Sebelum menerapkan paket

Pastikan branch sendiri bersih. Simpan perubahan yang masih dikerjakan
sebelum menarik main. Installer menolak berkas kode yang telah berubah
berbeda dari base; tidak menghapus berkas atau mengubah direktori `.git`.

```powershell
git switch <nim>/kerja
git fetch origin
git merge origin/main
python C:/lokasi/paket/terapkan.py --repo . --cek
python C:/lokasi/paket/terapkan.py --repo .
```

Jangan ekstrak ZIP langsung menimpa semua isi repo. Jalankan installer
untuk pemeriksaan hash dan daftar perubahan yang tepat. Jangan commit
arsip data privat, cache, lingkungan Python, atau checkpoint `.pt`.

## Data yang diperlukan

Unduh hanya dua arsip Sprint 1 dari halaman Meja 5 Volt, atau pakai paket
data privat yang menyertai pengiriman internal. Paket `DAATAA.zip` berisi
foto kurasi 160; itu tidak menggantikan kamera asli 193 foto untuk koreksi.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.protokol.mutu --arsip-sesi C:/data/tim31_sesi-20261123-120519.tar.gz --arsip-kamera C:/data/tim31_web-20261123-120524-ed41.tar
python -m pytest -q
```

Setelah data disiapkan, anggota menjalankan:

```powershell
python -m src.sprint2_runner --hanya <nim> --seeds 1 2 3 --loo
```

Aprilia menambahkan `baseline` ke `--hanya`. Pengukuran purwarupa Labo
memerlukan seluruh hasil integrasi dan checkpoint lokal dari reproduksi.

## Pengajuan PR dan bukti kartu

Periksa `git diff`, `git status`, hasil pengujian, catatan ablation dan
metrics. Gunakan daftar berkas paket saat `git add` agar tidak menyertakan
pekerjaan anggota lain atau data privat. Commit pada branch sendiri,
push, lalu buat PR ke main. Tinjauan rekan harus benar-benar dilakukan;
jangan mengisi bukti review yang belum terjadi.

Lampirkan tautan PR, catatan ablation, metrics tiga seed dan bukti uji.
Givaro masih perlu membuat draf Portofolio melalui akun tim dan mencatat
tautannya; paket ZIP tidak mengklaim tindakan eksternal itu sudah selesai.

## Hal yang harus dikonfirmasi

Hash aktual `9c461b24b6bed7c90d7f8430f6fb20af` belum sama dengan acuan kartu
`29e0f18e89b65cbb209ee2dae782784d`. Paket kode acuan belum dibagikan.
Temuan ini harus disampaikan kepada pembimbing sebelum menyatakan #24
sepenuhnya memenuhi DoD. Semua hasil tetap mencatat hash aktual.

Data uji G4 tidak dipakai. Sprint 2 tidak wajib video. Kelengkapan Log
Sprint dan berkas kontribusi mengikuti kartu #28; jangan menulis fakta
tentang pelaksanaan, penerimaan, atau review yang belum terjadi.
