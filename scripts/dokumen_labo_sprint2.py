"""Perbarui bagian TL/B-min di README dan laporan dari artefak aktual."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    report = json.loads((ROOT / 'reports/sprint2/purwarupa.json').read_text('utf-8'))
    summary = json.loads((ROOT / 'results/123450037/ringkasan_tiga_seed.json').read_text('utf-8'))
    chosen = report['terpilih']
    metric = summary['metrik']
    rows = ['| Jalur | F1 tiga seed | KiB | Median CPU ms |', '|---|---:|---:|---:|']
    for item in report['kandidat']:
        if item.get('shortlist_bmin'):
            rows.append(f"| {item['jalur']} | {item['f1_mean']:.4f} ± {item['f1_std']:.4f} | {item['ukuran_KiB']:.2f} | {item['latensi_median_ms']:.3f} |")
    examples = ['| Bingkai validasi G1 | Label posisi | Prediksi | Label jumlah | Prediksi jumlah |', '|---|---|---|---:|---:|']
    for item in report['contoh_validasi']:
        examples.append(f"| {item['berkas']} | {item['label']} | {item['posisi']} | {item['label_jumlah']} | {item['jumlah_orang']} |")
    content = f"""Data Sprint 2 memakai arsip Sprint 1 asli, jendela [awal kondisi +10,5; +15,0) detik,
median selang kamera 4,9842 detik, dan lima posisi. Latih G2/G3=72 bingkai,
validasi G1=36; G4 tetap terkunci. Ini pembaruan TL/purwarupa; tabel komparasi
seluruh anggota akan diperbarui integrator setelah PR semua jalur digabung.

TL MobileNetV3-Small (backbone ImageNet beku), konfigurasi akhir G1 tanpa
augmentasi, seed 1/2/3: F1-makro {metric['val_macro_f1']['mean']:.4f} ± {metric['val_macro_f1']['std']:.4f},
akurasi {metric['val_acc']['mean']:.4f} ± {metric['val_acc']['std']:.4f},
MAE jumlah orang {metric['val_mae']['mean']:.4f} ± {metric['val_mae']['std']:.4f}.
Simpangan baku sampel ddof=1. Ablation G0/G1 dan augmentasi tersedia di
`models/123450037/catatan.md`; label jumlah dipetakan [0,1,1,2,3].

**B-min: {chosen['jalur']}**, artefak {chosen['format']} seed 1, ukuran
**{chosen['ukuran_KiB']:.2f} KiB**, median **{chosen['latensi_median_ms']:.3f} ms**, p95
{chosen['latensi_p95_ms']:.3f} ms di CPU laptop yang dicatat pada
`reports/sprint2/purwarupa.json`, tanggal {report['tanggal']}.

{chr(10).join(rows)}

Pemilihan mempertimbangkan F1 tiga seed, LOO pengembangan, latensi, dan ukuran:
{report['aturan']} RF lebih kecil, CNN lebih cepat, tetapi kualitas validasi
TL lebih tinggi pada data ini dan latensinya tetap beberapa milidetik.
Ini bukan uji signifikansi atau klaim pengukuran di komputer meja.
LOO hanya G1–G3, bersifat eksploratif. GRU/Transformer merupakan pembanding
tambahan jika checkpoint tersedia; tidak termasuk shortlist deploy RF/CNN/TL.

Latensi mencakup resize, pembuatan tensor/fitur dan prediksi satu RGB uint8;
model sudah dimuat, baca file dikecualikan. Sepuluh pemanasan dan
{chosen['ulangan']} pengukuran; RF satu thread, ONNX empat thread.
Prediksi artefak kandidat diperiksa terhadap seluruh 36 bingkai validasi.

Lima contoh berikut hanya validasi, tanpa menerbitkan foto/wajah:

{chr(10).join(examples)}

Inferensi CPU tanpa PyTorch:

```powershell
python -m pip install -r purwarupa/requirements-inferensi.txt
python inferensi.py --gambar "C:/data/bingkai.jpg"
```

Untuk mengulangi pelatihan TL dan pengukuran B-min dari main tahap ini,
siapkan Python 3.12, dependensi, serta dua arsip asli di C:/data/:

```powershell
python -m pip install -r requirements.txt
python -m src.protokol.mutu --arsip-sesi "C:/data/tim31_sesi-20261123-120519.tar.gz" --arsip-kamera "C:/data/tim31_web-20261123-120524-ed41.tar"
python -m pytest -q
python -m src.sprint2_runner --hanya 123450037 --seeds 1 2 3 --loo
python models/123450040/sprint2.py --seed 1 --out data/sprint2/checkpoint-cpu/123450040
python -m src.pembanding.sprint2 --seed 1 --out data/sprint2/checkpoint-cpu/baseline
python scripts/bangun_purwarupa.py --checkpoint-root data/sprint2/checkpoint-cpu
python scripts/periksa_labo_sprint2.py
python scripts/dokumen_labo_sprint2.py
```

Checkpoint CNN/RF di folder data hanya dibuat untuk ekspor/benchmark;
hasil Aprilia di results tetap menjadi acuan. Bobot ImageNet resmi
diunduh otomatis bila cache belum tersedia. Jangan memakai `--final`.
Data asli dan checkpoint tidak di-commit.

Hash aktual: `{summary['data_hash']}`, sama dengan MANIFEST aktif.
Acuan kartu data `29e0f18e89b65cbb209ee2dae782784d` belum cocok dan masih
memerlukan konfirmasi pembimbing. Jumlah data kecil; hasil validasi bukan
jaminan untuk ruangan/kamera lain. Bukti verifikasi: `reports/sprint2/verifikasi-labo.json`.
"""
    marker = '\n## Sprint 2 — TL dan purwarupa B-min\n'
    for name in ('README.md', 'reports/tim.md'):
        path = ROOT / name
        old = path.read_text('utf-8').split(marker)[0]
        path.write_text(old.rstrip() + '\n' + marker + '\n' + content.rstrip() + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
