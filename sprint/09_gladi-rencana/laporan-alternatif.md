# Pelaksanaan pemeriksaan alternatif tugas #9

Labo Napitupulu (123450037), Tim 31 · 4 Desember 2026.

## Apa yang akhirnya dilakukan

Tidak ada gladi langsung sebelum slot dan tidak ada eksekusi program
resmi `meja.py`. Permintaan program/dependensi sudah disampaikan di kartu
#9 pada 26 November. Setelah pengambilan data, pemeriksaan alternatif
dilakukan terhadap arsip sintetis lama dan data primer yang sudah ada.
Ini audit retrospektif, bukan bukti bahwa gladi telah dilakukan pada waktu
yang semestinya. Permohonan penerimaan alternatif tetap memerlukan
penilaian pembimbing.

Langkah yang dikerjakan pada 4 Desember:

1. Mengambil main terbaru (`4da5fb57c1dd619605105531251fa6b496b1c28c`).
2. Mengarsipkan sesi sintetis lama dari kode tim commit `49125c5` ke
   [ZIP di repo](bukti/sesi-sintetis-tim31.zip), tanpa membuat simulasi baru.
3. Memeriksa struktur kondisi, frame, aturan buang detik pertama sintetis,
   dan keterbacaan JPEG; mengaudit hash/anotasi/indeks/split data primer.
4. Memeriksa ulang 12 sampel citra primer dari catatan mutu tim untuk
   melihat sosok di tepi bingkai dan indikasi perpindahan posisi.
5. Menyimpan [hasil audit](bukti/hasil-audit.json),
   [temuan per citra](bukti/temuan-per-citra.csv), dan
   [catatan sampel visual](bukti/pemeriksaan-visual.csv).

Tidak ada model yang dilatih atau dievaluasi dalam pekerjaan ini. Data
primer dan artefak model tidak diganti.

## Folder sesi yang tersedia bersama

Arsip berisi `sesi_simulasi/label.csv`, `kamera_index.csv`, dan `kamera/`
dengan 480 JPEG sintetis. Ada README paket dan metadata hasil lama.
Pembimbing dan Penjaga Data dapat mengunduhnya dari tautan repo yang sama.
Tidak ada pengiriman langsung kepada Ridwan; belum ada konfirmasi bahwa
Ridwan menerima atau mengunduh. Dengan demikian, kriteria penyerahan
personal belum dinyatakan terpenuhi.

SHA-256 ZIP:
`2732e4066059c45b1feb75f4ba6d8e220beb12d7afec51d37e8fdbeb347b3a73`.

| Pemeriksaan sintetis | Hasil |
|---|---|
| Kondisi | 160, masing-masing G1–G4 sebanyak 40 |
| Kombinasi tiap kelompok | 5 konfigurasi orang × 2 taraf lampu × 4 ulangan |
| Frame sumber | 480, nama unik dan semua JPEG dapat dibaca |
| Pemotongan `[awal+1, akhir)` | 320 frame, dua per kondisi; 160 frame awal dikeluarkan |
| Asal | Hasil lama pembangkit sintetis tim; bukan `meja.py` |

Batasan generator: seed 2026 berbeda dari seed rencana 1031, citra 112×112
berbeda dari rencana 1280×720, hanya tiga frame contoh per kondisi, dan
awal kondisi berjarak lima detik. Generator tidak membaca YAML. Paket
tidak menyertakan NPZ sintetis; hash data pada metadata lama bukan hash
ZIP dan tidak dihitung ulang untuk NPZ tersebut pada audit ini.

## Pemeriksaan alternatif kesiapan gerak dan perpindahan

Audit menggunakan data primer yang sudah direkam. Ini dapat menunjukkan
masalah pada hasil rekaman, tetapi tidak dapat memastikan kecepatan
keluar-masuk bingkai atau membuktikan kesiapan sebelum slot.

| Pemeriksaan primer | Hasil |
|---|---|
| JPEG, anotasi, indeks, provenance | 160 entri berpasangan, SHA-256 JPEG dan CSV sesuai provenance |
| Kelompok alokasi | 40 foto per kelompok; split 80/40/40, ID kelompok tidak tumpang tindih |
| Label visual berbeda dari jumlah rancangan | 20 dari 160 foto |
| Foto di luar blok sumber | 18; identitas partisipan belum terkonfirmasi |
| Timestamp berada dalam jendela slot alokasinya setelah satu detik | 6 dari 160 foto |
| Data hash primer | `ae9811140ba30965a9d7c5e94fabd85d` |

Kolom slot pada data kurasi adalah **alokasi rancangan**, sedangkan JPEG
diseleksi dari rekaman yang waktunya dapat berbeda. Karena itu, 6/160
bukan ukuran akurasi model atau bukti bahwa 154 foto memperlihatkan
gerakan. Angka ini menunjukkan bahwa pemetaan foto kurasi ke slot alokasi
tidak dapat dipakai untuk mengklaim seluruh foto primer memenuhi jendela
waktu slot. Penyebab perpindahan dan durasinya tidak dapat ditentukan
dari pencocokan metadata saja. Selisih 20 label juga bukan otomatis bukti
keterlambatan partisipan; kurasi dan alokasi slot turut memengaruhinya.

Sampel visual memakai daftar dari `data/CATATAN-SESI.md`: tiga foto tiap
kelompok, pemilihan `random.Random(2026)` setelah nama diurutkan. Pada
pemeriksaan ulang tampak:

- G1: satu orang berdiri/duduk; pada `f000153.jpg` ada bagian sosok di tepi kanan.
- G2: meja kosong dan tiga orang; `f000047.jpg` menunjukkan posisi yang belum stabil.
- G3: bagian sosok di tepi pada `f000039.jpg` dan `f000040.jpg`; `f000036.jpg` memperlihatkan dua orang.
- G4: sosok di tepi dan indikasi perpindahan pada `f000107.jpg`/`f000117.jpg`; `f000116.jpg` memperlihatkan area meja kosong.

Label anotasi asli dipertahankan. Tidak semua label dinyatakan telah
tervalidasi hanya dari 12 sampel ini. Foto dengan sosok parsial memerlukan
aturan operasional tentang area meja, batas bingkai, serta kapan sosok
parsial ikut dihitung. Lihat CSV catatan visual untuk per foto. Audit tidak
menentukan identitas partisipan.

## Tindak lanjut berdasarkan temuan

Aturan batas area dan penghitungan sosok parsial perlu disepakati tim dan
pembimbing. Untuk pengambilan berikutnya, posisi tunggu harus berada di
luar bingkai; koordinator perlu memastikan posisi stabil sebelum rentang
frame dipakai. Usulan penambahan jeda menjadi tiga detik tetap usulan,
bukan perubahan yang sudah disetujui atau diuji. Pemeriksaan waktu
perpindahan secara langsung masih memerlukan rekaman kontinu atau
latihan yang ditandai waktunya.

## Status kriteria penerimaan

| Kriteria #9 | Bukti dan status |
|---|---|
| Simulasi resmi 160 kondisi | Belum dilakukan; hasil sintetis tim tersedia sebagai bukti pendukung alternatif |
| Folder sesi dibagikan ke Penjaga Data | Paket dapat diunduh melalui repo bersama; penerimaan Ridwan belum dikonfirmasi |
| Bahan slot siap dibawa | Dokumen rencana/peran tersedia; kesiapan fisik historis tidak dapat diverifikasi melalui audit ini |
| Latihan kering | Belum dilakukan; diajukan pemeriksaan retrospektif sebagai alternatif |

Pengajuan **Review** berarti meminta penilaian pembimbing terhadap
alternatif dan bukti tersebut. Dokumen ini tidak menyatakan kriteria yang
belum terbukti sebagai selesai atau menganggap tidak adanya balasan
sebagai persetujuan.
