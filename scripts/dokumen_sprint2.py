"""Buat tabel laporan dari artefak hasil; tidak membuat angka eksperimen baru."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import numpy as np

from src.protokol import sprint2 as p

ANGGOTA = {"123450037": ("Labo Napitupulu", "TL MobileNetV3-Small", "#20, #26"),
           "123450040": ("Aprilia Dewi Hutapea", "CNN dan pembanding RF", "#19, #23"),
           "123450078": ("Givaro Ananta", "Transformer dan integrasi", "#22, #25, #27, #28"),
           "123450091": ("Muhammad Ridwan", "GRU dan protokol", "#21, #24")}
MARKER = "\n## Sprint 2 — protokol Workbench 144 bingkai\n"
MARKER_LAMA = "\n## Sprint 2 — lima posisi, 7 Desember 2026\n"


def baca(path):
    return json.loads(Path(path).read_text("utf-8"))


def append_section(path, content):
    path = Path(path)
    old = path.read_text("utf-8") if path.exists() else ""
    old = old.split(MARKER)[0].split(MARKER_LAMA)[0]
    path.write_text(old.rstrip() + "\n" + MARKER + "\n" + content, encoding="utf-8")


def tabel_ablation(nim):
    rows = ["| Varian | Protokol | n validasi | Akurasi | F1-makro | MAE jumlah |", "|---|---|---:|---:|---:|---:|"]
    variants = ("G0", "G1", "HOG" if nim == "baseline" else "A1")
    results = {}
    for variant in variants:
        m = baca(p.AKAR / f"results/{nim}/sprint2/{variant}/seed_1/metrics.json")
        results[variant] = m["metrik"]
        rows.append(f"| {variant} | {m['protokol']} | {m['n_val']} | {m['metrik']['val_acc']:.4f} | {m['metrik']['val_macro_f1']:.4f} | {m['metrik']['val_mae']:.4f} |")
    choice = baca(p.AKAR / f"results/{nim}/sprint2/pemilihan.json")["dipilih"]
    rows += ["", f"Konfigurasi akhir: **{choice}**, dipilih memakai validasi seed 1 sebelum seed 2 dan 3.",
             f"Kesimpulan ablation geser: F1 berubah {results['G0']['val_macro_f1']:.4f} → {results['G1']['val_macro_f1']:.4f}; jumlah dan identitas frame juga berubah, sehingga ini perbandingan protokol keseluruhan."]
    third = variants[2]
    rows += [f"Kesimpulan ablation {'fitur' if nim == 'baseline' else 'augmentasi'}: F1 G1 {results['G1']['val_macro_f1']:.4f} vs {third} {results[third]['val_macro_f1']:.4f}; konfigurasi dengan nilai tertinggi dipilih, tanpa klaim bahwa semua augmentasi selalu buruk/baik."]
    summary = baca(p.AKAR / f"results/{nim}/ringkasan_tiga_seed.json")
    rows += ["", "| Metrik akhir | Rerata ± simpangan baku sampel |", "|---|---:|"]
    for name, m in summary["metrik"].items():
        rows.append(f"| {name} | {m['mean']:.4f} ± {m['std']:.4f} |")
    loo = []
    for g in ("G1", "G2", "G3"):
        file = p.AKAR / f"results/{nim}/sprint2/final/loo_{g}/seed_1/metrics.json"
        if file.exists():
            loo.append((g, baca(file)["metrik"]["val_macro_f1"]))
    if loo:
        rows += ["", "LOO pengembangan (seed 1; G4 tetap terkunci): " + ", ".join(f"{g}={f:.4f}" for g, f in loo) + f"; rerata {np.mean([f for _, f in loo]):.4f}."]
    return "\n".join(rows)


def main():
    for nim, (nama, jalur, kartu) in ANGGOTA.items():
        content = f"{nama} ({nim}) · {jalur} · kartu {kartu}.\n\n" + tabel_ablation(nim)
        append_section(p.AKAR / f"models/{nim}/catatan.md", content)
        append_section(p.AKAR / f"reports/individu/{nim}.md", content)
    (p.AKAR / "reports/sprint2/analisis-non-dl.md").write_text(
        "# Pembanding Random Forest — kartu T-23\n\n" + tabel_ablation("baseline"), encoding="utf-8"
    )
    comparison = "\n".join((p.AKAR / "reports/hasil_komparasi.md").read_text("utf-8").splitlines()[1:]).lstrip()
    prototype = baca(p.AKAR / "reports/sprint2/purwarupa.json")
    winner = prototype["terpilih"]
    proto = [f"Purwarupa terpilih: **{winner['jalur']}** ({winner['format']}, artefak seed 1).",
             f"Ukuran **{winner['ukuran_KiB']:.2f} KiB**, median latensi **{winner['latensi_median_ms']:.3f} ms**, p95 **{winner['latensi_p95_ms']:.3f} ms** pada CPU yang dicatat dalam laporan pengukuran.",
             "", "Aturan pemilihan: " + prototype["aturan"], "",
             "| Jalur | Backend artefak | F1 tiga seed | LOO F1 | KiB | Median ms | p95 ms |", "|---|---|---:|---:|---:|---:|---:|"]
    for r in prototype["kandidat"]:
        loo_text = f"{r['loo_f1_mean']:.4f}" if r["loo_f1_mean"] is not None else "belum dijalankan"
        proto.append(f"| {r['jalur']} | {r['format']} | {r['f1_mean']:.4f} ± {r['f1_std']:.4f} | {loo_text} | {r['ukuran_KiB']:.2f} | {r['latensi_median_ms']:.3f} | {r['latensi_p95_ms']:.3f} |")
    proto += ["", prototype["cakupan_latensi"], "10 pemanasan, 50 pengukuran satu bingkai, model sudah dimuat. Ini bukan pengukuran pada komputer meja.",
              "RF memakai n_jobs=1; ONNX dan PyTorch memakai empat thread CPU. Konfigurasi ini bagian dari hasil pengukuran, bukan jaminan peringkat pada mesin lain.",
              "Ukuran GRU/Transformer adalah checkpoint PyTorch; tidak disamakan dengan ukuran ONNX atau kandidat deploy. Starter dosen tidak menjadi kandidat purwarupa.",
              "", "Lima contoh dari validasi G1, tanpa foto/wajah yang dipublikasikan:", "",
              "| Berkas asli | Label posisi | Prediksi posisi | Label jumlah | Prediksi jumlah |", "|---|---|---|---:|---:|"]
    for r in prototype["contoh_validasi"]:
        proto.append(f"| {r['berkas']} | {r['label']} | {r['posisi']} | {r['label_jumlah']} | {r['jumlah_orang']} |")
    proto_text = "\n".join(proto)
    reproduction_path = p.AKAR / "reports/sprint2/reproduksi.json"
    staged_path = p.AKAR / "reports/sprint2/reproduksi-fedora-144.json"
    clean_text = "Bukti reproduksi tersedia setelah tahapan dijalankan."
    if reproduction_path.exists():
        clean = baca(reproduction_path)
        clean_text = (
            f"Reproduksi calon integrasi {clean['tanggal_wib'][:10]} pada {clean['mesin']} "
            f"selesai dalam {clean['durasi_detik']:.1f} detik. "
            "Bukti ada pada `reports/sprint2/reproduksi.json`."
        )
    elif staged_path.exists():
        clean = baca(staged_path)
        clean_text = (
            f"Pengujian pada salinan bersih calon integrasi menghasilkan {clean['run_artefak_diperiksa']} "
            f"run terverifikasi dan {clean['tes_lolos']} tes lolos. "
            "Tahapan aktual dicatat di `reports/sprint2/reproduksi-fedora-144.json`."
        )
    lighting = []
    for nim in (*ANGGOTA, "baseline"):
        values = {}
        for seed in (1, 2, 3):
            detail = baca(p.AKAR / f"results/{nim}/sprint2/final/seed_{seed}/detail.json")
            for pwm, result in detail["per_lampu_pwm"].items():
                values.setdefault(pwm, []).append(result["val_acc"])
        lighting.append(f"{nim}: " + "; ".join(f"PWM {k}, akurasi rerata {np.mean(v):.4f}" for k, v in sorted(values.items())))
    lighting_text = "\n".join("- " + line for line in lighting)
    members = "\n".join(f"| {name} | {nim} | {role} | {cards} |" for nim, (name, role, cards) in ANGGOTA.items())
    reproduction = """```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python scripts/reproduksi_sprint2.py --arsip-sesi data/arsip/tim31_sesi-20261123-120519.tar.gz --arsip-kamera data/arsip/tim31_web-20261123-120524-ed41.tar --loo
```

Di Linux/macOS, aktivasi dengan `source .venv/bin/activate`. Python 3.12.
Bobot MobileNetV3-Small ImageNet diunduh otomatis dari torchvision bila cache
belum ada. Untuk memilih wheel CPU dengan uv gunakan `uv pip install
--torch-backend cpu -r requirements.txt` pada lingkungan aktif.
Snapshot lengkap lingkungan CPU ada di `requirements-lock-cpu.txt`;
gunakan `uv pip install --torch-backend cpu -r requirements-lock-cpu.txt`
untuk mengunci juga dependensi transitif.

Urutan yang dijalankan wrapper: mutu → pytest → run_all seed 1/2/3 → analisis
→ pemeriksaan artefak → ekspor/ukur purwarupa → laporan. Tanpa wrapper,
setelah data siap gunakan `python run_all.py --seeds 1 2 3 --loo`.
Jangan menjalankan `--final`.
"""
    limitations = """Jumlah data kecil. G0/G1 berbeda 96/144 bingkai; label berasal dari
rancangan setelah koreksi, bukan anotasi visual ulang penuh. Duduk/berdiri
dan 2/3 orang masih dapat tertukar. Analisis lampu berdasarkan aktuator,
bukan bukti sebab-akibat pengaruh cahaya. Tiga seed dan LOO G1-G3 bukan
evaluasi G4 atau jaminan generalisasi ke kamera/ruangan lain.
LOO dipakai sebagai pemeriksaan stabilitas eksploratif, bukan nested CV;
konfigurasi sebelumnya sudah dipilih memakai validasi G1.
"""
    report = f"""# Laporan Tim 31 — Sprint 2

## Ringkasan

Klasifikasi lima posisi dan penghitungan orang dari satu bingkai meja.
Rekaman Sprint 1 diolah ulang dengan jendela [awal+10,5, awal+15) detik.
{winner['jalur']} dipilih sebagai B-min memakai F1, validasi silang, ukuran,
dan latensi yang diukur; bukan hanya metrik satu seed.

## Protokol dan data

Sumber resmi sesi-20261123-120519 dan web-20261123-120524-ed41. 193 foto
asli berinterval median 4,9842 detik menghasilkan 144 pasangan terkoreksi.
Lima label: 0, duduk, berdiri, 2, 3. Pemetaan ke jumlah: [0,1,1,2,3].
Latih G2/G3=72, validasi G1=36, G4=36 terkunci. Normalisasi dan augmentasi
hanya pada latih; lampu mengikuti aktuator terakhir sebelum timestamp foto.
[Protokol lengkap](../src/protokol/PROTOKOL.md).

## Hasil tiga seed

{comparison}

## Ablation

Semua jalur DL membandingkan G0/G1 dan tanpa/dengan augmentasi pada seed 1.
RF membandingkan HOG dengan HOG+warna. Konfigurasi akhir dipilih pada seed 1
sebelum seed 2/3 dijalankan. Tabel per jalur tersedia pada catatan tiap anggota.

## Purwarupa B-min

{proto_text}

## Analisis dan batas berlaku

Fakta: lihat [mutu](sprint2/mutu.json), [analisis lampu](sprint2/per-lampu.md),
[F1 per posisi](sprint2/per-posisi.md), [matriks seed 1](sprint2/matriks.md),
matriks seed lain dalam `results/`, dan catatan ablation tiap jalur.
Ringkasan akurasi per keadaan aktuator pada validasi G1:

{lighting_text}

Angka di atas adalah pengamatan pada subset kecil yang komposisi posisinya
dapat berbeda. Hipotesis bahwa HOG lebih tahan perubahan warna belum
dibuktikan sebagai hubungan sebab-akibat dengan pencahayaan; perbedaan
lampu tidak boleh dipisahkan dari perbedaan posisi dan kelompok begitu saja.
Interval kamera sekitar lima detik juga tidak mengukur lintasan perpindahan
secara kontinu; label geser tetap dapat keliru pada transisi.

Interpretasi: geser memperbaiki pencocokan posisi pada rekaman ini; kemampuan
generalisasi kelompok tetap terbatas. Perbedaan kecil antarjalur tidak
ditafsirkan sebagai keunggulan yang pasti.

{limitations}

## Pembagian kerja

| Anggota | NIM | Jalur/peran | Kartu |
|---|---|---|---|
{members}

Hasil eksperimen tersedia pada salinan calon integrasi. Pengajuan PR, Log Sprint,
dan draf Portofolio mengikuti status masing-masing di GitHub dan Workbench.

## Cara menjalankan ulang

{reproduction}

{clean_text}
"""
    (p.AKAR / "reports/tim.md").write_text(report.rstrip() + "\n", encoding="utf-8")
    readme = f"""# Tim 31 — Estimasi okupansi area meja dari citra

**{winner['jalur']}** terpilih sebagai purwarupa dengan F1-makro **{winner['f1_mean']:.4f} ± {winner['f1_std']:.4f}** dan median latensi **{winner['latensi_median_ms']:.3f} ms** pada CPU.

Pertanyaan: dapatkah satu bingkai kamera membedakan 0 orang, satu orang
duduk/berdiri, dua, dan tiga orang di depan meja? Hasil posisi juga dipetakan
ke jumlah untuk penghitungan okupansi. Sprint 2 memakai rekaman Sprint 1;
tidak ada pengambilan data baru dan tidak ada evaluasi data uji G4.

## Data dan protokol

Sesi `sesi-20261123-120519` + kamera `web-20261123-120524-ed41` dari
[Meja 5 Volt](https://sd.itera.ac.id/workbench/meja-5volt#data-meja).
Arsip tersebut berisi 193 foto mentah dengan median interval kamera 4,9842 detik.
Jendela terkoreksi [awal kondisi+10,5, awal+15,0) s menghasilkan 144 bingkai;
latih G2/G3=72, validasi G1=36, G4=36 terkunci.

Label lima posisi; MAE memakai jumlah [0,1,1,2,3]. Normalisasi hanya latih;
augmentasi cermin/geser/kecerahan hanya latih. Lampu dipasangkan pada waktu
foto dari aktuator. [PROTOKOL](src/protokol/PROTOKOL.md).

## Komparasi tiga seed

{comparison}

## Purwarupa

{proto_text}

Artefak dan metadata tersedia pada `purwarupa/`. Input RGB, ukuran diproses
224×224; keluaran posisi dan jumlah orang. Contoh di atas hanya validasi G1.

## Bukti reproduksi

{clean_text}

## Batas berlaku

{limitations}

## Anggota dan dokumen

| Anggota | NIM | Jalur/peran | Kartu |
|---|---|---|---|
{members}

- [Laporan tim](reports/tim.md), [hasil komparasi](reports/hasil_komparasi.md)
- [Analisis lampu](reports/sprint2/per-lampu.md), [verifikasi artefak](reports/sprint2/verifikasi-artefak.json)
- [F1 per posisi](reports/sprint2/per-posisi.md), [matriks kebingungan](reports/sprint2/matriks.md)
- [Urutan penerapan paket dan PR](docs/SPRINT2-URUTAN-PR.md)
- [Catatan penggunaan alat bantu](AI_LOG.md)

## Arsip Sprint 1

[Video demo](https://drive.google.com/file/d/1SSENODW6TGfoZSxkIcr_du-m5E-u_YLp/view?usp=sharing)
dan [dokumen demo](sprint/10_rekaman-demo/README.md). Angka empat kelas
Sprint 1 tidak langsung dibandingkan dengan lima posisi pada Sprint 2.
"""
    (p.AKAR / "README.md").write_text(readme.rstrip() + "\n", encoding="utf-8")
    print("Catatan anggota, laporan tim, dan README diperbarui dari berkas hasil.")


if __name__ == "__main__":
    main()
