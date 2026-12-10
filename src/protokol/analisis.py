"""Agregasi hasil Sprint 2: hanya validasi, tiga seed, posisi dan lampu."""

import argparse
import json
from pathlib import Path
import numpy as np

from . import sprint2 as p

ANGGOTA = {"123450037": "TL MobileNetV3-Small", "123450040": "CNN", "123450078": "Transformer", "123450091": "GRU", "baseline": "RF HOG+warna", "baseline_starter": "Starter dosen"}


def baca(path):
    return json.loads(Path(path).read_text("utf-8"))


def kumpulkan(nim, varian="final"):
    return [baca(p.AKAR / f"results/{nim}/sprint2/{varian}/seed_{s}/metrics.json") for s in (1, 2, 3)]


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    lines = ["# Komparasi Sprint 2 — validasi lima posisi", "", "Data uji G4 tidak dievaluasi.", "",
             "Rincian audit data tercatat di `reports/sprint2/mutu.json`.", "",
             "| Jalur | F1-makro rerata ± sb | Akurasi rerata ± sb | MAE orang rerata ± sb |", "|---|---:|---:|---:|"]
    summaries = {}
    positions = ["# F1 per posisi — validasi G1", "", "Tiga seed, rerata ± simpangan baku sampel; G4 tidak dievaluasi.", "",
                 "| Jalur | Posisi | F1 rerata ± sb | n citra G1 |", "|---|---|---:|---:|"]
    matrices = ["# Matriks kebingungan validasi — seed 1", "", "Baris = label, kolom = prediksi. Seed lain tersedia pada detail.json masing-masing run."]
    per_lamp = ["# Validasi per keadaan lampu", "", "Lampu mengikuti aktuator terakhir sebelum foto (0/1 dinormalkan ke 0/255), bukan kondisi yang digeser.", "",
                "| Jalur | Seed | PWM | n | Akurasi | F1-makro 5 kelas | MAE orang |", "|---|---:|---:|---:|---:|---:|---:|"]
    for nim, name in ANGGOTA.items():
        try:
            results = kumpulkan(nim)
        except FileNotFoundError:
            continue
        if any(r["data_hash"] != p.hash_mode() or r["n_test"] != 0 for r in results):
            raise ValueError(f"Hash atau ukuran uji {nim} tidak sesuai")
        summary = {"seeds": [1, 2, 3], "data_hash": p.hash_mode(), "n_test": 0,
                   "metrik": {k: {"mean": float(np.mean([r["metrik"][k] for r in results])),
                                   "std": float(np.std([r["metrik"][k] for r in results], ddof=1))}
                              for k in ("val_macro_f1", "val_acc", "val_mae")}}
        summaries[nim] = summary
        p.tulis_json(p.AKAR / f"results/{nim}/ringkasan_tiga_seed.json", summary)
        numbers = [f"{summary['metrik'][k]['mean']:.4f} ± {summary['metrik'][k]['std']:.4f}" for k in ("val_macro_f1", "val_acc", "val_mae")]
        lines.append("| " + name + " | " + " | ".join(numbers) + " |")
        details = [baca(p.AKAR / f"results/{nim}/sprint2/final/seed_{s}/detail.json") for s in (1, 2, 3)]
        matrix = np.asarray(details[0]["confusion_matrix"])
        for c, label in enumerate(p.KELAS):
            values = [d["f1_per_posisi"][label] for d in details]
            positions.append(f"| {name} | {label} | {np.mean(values):.4f} ± {np.std(values, ddof=1):.4f} | {matrix[c].sum()} |")
        matrices += ["", "## " + name, "", "| Label / prediksi | " + " | ".join(p.KELAS) + " |", "|---|---:|---:|---:|---:|---:|"]
        for label, row in zip(p.KELAS, matrix):
            matrices.append("| " + label + " | " + " | ".join(map(str, row)) + " |")
        for s in (1, 2, 3):
            detail = baca(p.AKAR / f"results/{nim}/sprint2/final/seed_{s}/detail.json")
            for pwm, m in detail.get("per_lampu_pwm", {}).items():
                per_lamp.append(f"| {name} | {s} | {pwm} | {m['n']} | {m['val_acc']:.4f} | {m['val_macro_f1']:.4f} | {m['val_mae']:.4f} |")
    if not summaries:
        raise SystemExit("Belum ada hasil tiga seed Sprint 2")
    lines.extend(["", "Simpangan baku sampel memakai ddof=1. Angka ini bukan hasil uji akhir dan tidak langsung sebanding dengan target empat kelas Sprint 1."])
    (p.AKAR / "reports/hasil_komparasi.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (p.AKAR / "reports/sprint2/per-lampu.md").write_text("\n".join(per_lamp) + "\n", encoding="utf-8")
    (p.AKAR / "reports/sprint2/per-posisi.md").write_text("\n".join(positions) + "\n", encoding="utf-8")
    (p.AKAR / "reports/sprint2/matriks.md").write_text("\n".join(matrices) + "\n", encoding="utf-8")
    p.tulis_json(p.AKAR / "reports/sprint2/ringkasan.json", summaries)
    print("Agregasi tiga seed, matriks per run, dan analisis lampu tersedia.")


if __name__ == "__main__":
    main()
