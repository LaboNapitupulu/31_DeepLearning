# Catatan mutu data Tim 31

## Penyesuaian dataset

Tim menyesuaikan dataset menjadi **tepat 160 citra JPEG**, dengan 40 citra
per kelompok dan pembagian 80 latih, 40 validasi, serta 40 uji.
Folder kerja kamera dan kedua indeks memuat 160 entri yang sama.
Nama JPEG mengikuti nomor slot pada log asli. Waktu pengambilan tetap berasal
dari rekaman kamera. Model memakai kolom `okupansi` pada `anotasi_visual.csv`.
Terdapat 20 foto dengan jumlah orang berbeda dari slot rancangan. Bila posisi
duduk atau berdiri dan status lampu ikut dihitung, terdapat 35 selisih.

| Kelompok | Kondisi log | Citra | 0 orang | 1 orang | 2 orang | 3 orang | Okupansi berbeda dari rancangan | Foto dari luar blok alokasi | Split |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| G1 | 40 | 40 | 10 | 16 | 9 | 5 | 3 | 4 | Validasi |
| G2 | 40 | 40 | 14 | 12 | 7 | 7 | 6 | 5 | Latih |
| G3 | 40 | 40 | 12 | 15 | 10 | 3 | 6 | 5 | Latih |
| G4 | 40 | 40 | 11 | 12 | 10 | 7 | 5 | 4 | Uji |

Seleksi meminimalkan jumlah kuadrat selisih dari target per kelas sambil
menjaga 40 foto di tiap kelompok. Toleransi ±10% membutuhkan 18–22 foto per
kelas latih dan 9–11 per kelas validasi serta uji. Untuk mencapai toleransi
dengan stok saat ini diperlukan minimal 8 foto tambahan kelas 3 dan 1 kelas
2 pada latih, 4 foto kelas 3 pada validasi, serta 2 foto kelas 3 pada uji.

Ada 18 foto pelengkap dari luar blok terdekat, dengan 5 untuk G2, 5 untuk
G3, 4 untuk G1, dan 4 untuk G4. Identitas partisipan pada foto pelengkap
belum dikonfirmasi dari lembar sesi. Indeks mentah dan JPEG asli tersedia
dalam TAR kamera.

## Pemeriksaan label dari citra acak

Sampel diambil dengan `random.Random(2026)`. Pada tiap kelompok G1 hingga G4,
nama JPEG diurutkan sebelum tiga citra dipilih tanpa pengembalian. Sosok di
tepi bingkai dan tanda perpindahan dicatat saat memeriksa okupansi area meja.

| Kelompok | Berkas dan label visual | Temuan |
|---|---|---|
| G1 | `f000128.jpg` = 1, `f000141.jpg` = 1, `f000153.jpg` = 1 | Dua citra yang pertama menunjukkan satu orang berdiri. Citra terakhir menunjukkan satu orang duduk dan bagian sosok di tepi kanan. |
| G2 | `f000073.jpg` = 0, `f000047.jpg` = 3, `f000055.jpg` = 3 | Satu citra menampilkan area meja kosong. Dua citra memperlihatkan tiga orang. Pada `f000047.jpg` terlihat perpindahan posisi. |
| G3 | `f000039.jpg` = 1, `f000040.jpg` = 0, `f000036.jpg` = 2 | Pada dua citra pertama terlihat bagian sosok di tepi. `f000036.jpg` memperlihatkan dua orang, sedangkan slot rancangan mencatat tiga. |
| G4 | `f000107.jpg` = 1, `f000117.jpg` = 1, `f000116.jpg` = 0 | Sosok di tepi tampak pada dua citra pertama dan perpindahan terlihat pada `f000117.jpg`. Citra terakhir memperlihatkan area meja kosong. |

## Berkas dataset Sprint 1

| Berkas | Isi | Jumlah |
|---|---|---:|
| `kamera/` | Foto JPEG yang digunakan pada Sprint 1 | 160 foto |
| `kamera_index.csv` | Nama JPEG dan waktu pengambilan | 160 entri |
| `anotasi_visual.csv` | Label okupansi berdasarkan isi foto | 160 entri |
| `label.csv` dari `tim31_sesi-20261123-120519.tar.gz` | Log kondisi rancangan dengan seed 1031 | 160 kondisi |

Nama JPEG dan timestamp pada indeks kamera sesuai dengan anotasi visual.
SHA-256 seluruh JPEG dan kedua CSV cocok dengan provenance. Sidik dataset
yang dihitung dari [manifest](MANIFEST.json) dan parameter `split:2026`
adalah `ae9811140ba30965a9d7c5e94fabd85d`. Nilai yang sama tercatat pada
artefak primer keempat anggota dan pembanding Random Forest.

## Arsip kamera mentah

`tim31_web-20261123-120524-ed41.tar` berisi 193 foto sebelum penyesuaian, dengan
interval pengambilan median 4,9842 detik. Kamera memotret pada interval tetap,
sehingga jumlah foto mentah berbeda dari jumlah kondisi log. Tim menyesuaikan
dataset Sprint 1 menjadi tepat 160 foto. Pemotongan jendela pada run awal
memakai 96 foto. Sebanyak 33 foto di luar set akhir tetap ada di arsip sumber.
Alasan pemilihan umum dijelaskan di atas. Alasan pengecualian per foto
untuk 33 foto tersebut belum dirinci.

## Arsip lain

Sesi `tim31_sesi-20261123-112233.tar.gz` adalah eksperimen Tim 31 yang terhenti
setelah 28 kondisi G3. Jendela kondisinya 11.22.57–11.25.03 WIB. Pasangan citra
yang dipakai Sprint 1 mulai 12.05.29 WIB. Rekaman 19 November di `data/kamera/`
adalah sesi terpisah.
