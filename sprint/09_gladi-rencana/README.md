# Kartu #9 · Bukti pemeriksaan alternatif gladi rencana

Penanggung jawab Labo Napitupulu (123450037), Tim 31.
Pembaruan 4 Desember 2026, setelah sinkronisasi main `4da5fb5`.

Simulasi resmi `meja.py` dan latihan langsung belum dilakukan. Bukti di
folder ini diajukan untuk penilaian alternatif oleh pembimbing. Audit baru
menggunakan hasil sintetis lama dan rekaman primer yang tersedia, tanpa
simulasi ulang, pelatihan, atau evaluasi model pada data uji.

- [Laporan pelaksanaan dan keterbatasan](laporan-alternatif.md)
- [Unduh arsip sesi sintetis tim](bukti/sesi-sintetis-tim31.zip) (sekitar 1,6 MB)
- [Hasil audit otomatis](bukti/hasil-audit.json): 499 pemeriksaan integritas lulus
- [Temuan per citra primer](bukti/temuan-per-citra.csv)
- [Pemeriksaan visual 12 sampel](bukti/pemeriksaan-visual.csv)
- [Skrip audit yang dapat diulang](audit_kesiapan.py)
- [Rancangan dan lembar sesi](../01_rancangan/README.md)
- [Pembagian peran slot](../../docs/peran-slot-31-nov.md)

Arsip ZIP menyediakan folder `sesi_simulasi/` secara mandiri melalui repo
bersama. Tidak ada pengiriman langsung kepada Ridwan dan belum ada
konfirmasi penerimaan atau pengunduhannya. Ketersediaan di repo tidak
disamakan dengan serah terima yang telah dikonfirmasi.

## Mengulangi pemeriksaan

Gunakan Python dengan NumPy dan Pillow serta paket data primer tim yang
sama pada `data/`. Dari akar repo:

```powershell
python -B sprint/09_gladi-rencana/audit_kesiapan.py
```

Skrip membaca ZIP yang dilampirkan, JPEG primer, CSV, provenance, dan NPZ;
menulis hasil audit dan daftar temuan ke `bukti/`. Skrip tidak membangkitkan
simulasi baru atau mengganti dataset. Data hash primer yang diperiksa:
`ae9811140ba30965a9d7c5e94fabd85d`. Foto partisipan primer tidak diunggah
bersama bukti ini.

## Bukti simulasi lain

[Tabel simulasi integrasi lama](hasil-simulasi.md) memakai data hash
`e54da1cb0a418554df8ea92bb019968a`. Tabel tersebut berasal dari run integrasi
yang berbeda dari arsip sesi mentah yang dilampirkan sekarang. Angkanya
bukan hasil gladi gerak dan tidak dipakai untuk membuktikan kesiapan slot.
