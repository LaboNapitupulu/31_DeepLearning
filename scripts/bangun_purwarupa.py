"""Ukur kandidat inferensi CPU, pilih dengan F1+latensi+ukuran, tampilkan 5 contoh val."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import argparse
from datetime import datetime, timedelta, timezone
import json
import platform
import shutil
import time

import joblib
import numpy as np
import torch
from PIL import Image, ImageOps

from inferensi import Penghitung
from src.latih_sprint2 import muat_checkpoint
from src.protokol import sprint2 as p

KANDIDAT = {"baseline": "RF", "123450040": "CNN", "123450037": "MobileNetV3-Small"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ulangan", type=int, default=50)
    parser.add_argument("--checkpoint-root", type=Path,
                        help="Folder checkpoint CPU tambahan per NIM; metrik/prediksi acuan tetap dari results")
    args = parser.parse_args()
    if args.ulangan < 20:
        parser.error("Gunakan minimal 20 pengukuran")
    torch.set_num_threads(4)
    _, _, xva, yva, val_idx = p.muat()
    provenance = json.loads((p.FOLDER / "geser/provenance.json").read_text("utf-8"))
    bench = p.FOLDER / "benchmark"
    bench.mkdir(exist_ok=True)
    rows = []
    skipped = []

    def bobot(nim, filename):
        if args.checkpoint_root is not None:
            alternative = args.checkpoint_root / nim / filename
            if alternative.is_file():
                return alternative
        return p.AKAR / f"results/{nim}/sprint2/final/seed_1" / filename
    for nim, name in KANDIDAT.items():
        checkpoint = p.AKAR / f"results/{nim}/sprint2/final/seed_1"
        folder = bench / nim
        folder.mkdir(exist_ok=True)
        if nim == "baseline":
            filename, format_ = "model.joblib", "joblib"
            source = bobot(nim, filename)
            bundle = joblib.load(source)
            if bundle["data_hash"] != p.hash_mode():
                raise ValueError(f"Hash checkpoint {nim} berbeda dari data aktif")
            shutil.copyfile(source, folder / filename)
        else:
            filename, format_ = "model.onnx", "onnx"
            source = bobot(nim, "model.pt")
            model, saved = muat_checkpoint(nim, source)
            if saved["data_hash"] != p.hash_mode():
                raise ValueError(f"Hash checkpoint {nim} berbeda dari data aktif")
            with torch.no_grad():
                torch.onnx.export(model, torch.zeros(1, 3, 224, 224), str(folder / filename),
                                  input_names=["citra"], output_names=["logits"], opset_version=17, dynamo=False)
        meta = {"nim": nim, "jalur": name, "format": format_, "berkas": filename,
                "kelas": list(p.KELAS), "jumlah": p.JUMLAH.tolist(), "data_hash": p.hash_mode(), "seed_artefak": 1}
        p.tulis_json(folder / "metadata.json", meta)
        predictor = Penghitung(folder)
        actual = np.array([predictor.prediksi(x)["kelas"] for x in xva])
        reference = np.load(checkpoint / "pred_val.npy", allow_pickle=False)
        if not np.array_equal(actual, reference):
            raise RuntimeError(f"Prediksi artefak inferensi {nim} berbeda dari prediksi validasi tersimpan")
        for _ in range(10):
            predictor.prediksi(xva[0])
        samples = []
        for _ in range(args.ulangan):
            start = time.perf_counter_ns()
            predictor.prediksi(xva[0])
            samples.append((time.perf_counter_ns() - start) / 1e6)
        summary = json.loads((p.AKAR / f"results/{nim}/ringkasan_tiga_seed.json").read_text("utf-8"))
        loo_files = [p.AKAR / f"results/{nim}/sprint2/final/loo_{g}/seed_1/metrics.json" for g in ("G1", "G2", "G3")]
        loo = [json.loads(file.read_text("utf-8"))["metrik"]["val_macro_f1"] for file in loo_files if file.exists()]
        rows.append({**meta, "f1_mean": summary["metrik"]["val_macro_f1"]["mean"],
                     "f1_std": summary["metrik"]["val_macro_f1"]["std"],
                     "loo_f1_mean": float(np.mean(loo)) if len(loo) == 3 else None,
                     "ukuran_KiB": (folder / filename).stat().st_size / 1024,
                     "latensi_median_ms": float(np.median(samples)), "latensi_p95_ms": float(np.percentile(samples, 95)),
                     "ulangan": args.ulangan, "pemanasan": 10, "threads": 1 if nim == "baseline" else 4,
                     "prediksi_artefak_cocok": True, "shortlist_bmin": True})
    for nim, name in (("123450091", "GRU"), ("123450078", "Transformer")):
        checkpoint = p.AKAR / f"results/{nim}/sprint2/final/seed_1"
        source = bobot(nim, "model.pt")
        if not source.is_file() or not (p.AKAR / f"models/{nim}/sprint2.py").is_file():
            skipped.append({"nim": nim, "jalur": name, "alasan": "Checkpoint atau modul belum tersedia; bukan kandidat shortlist B-min."})
            continue
        model, saved = muat_checkpoint(nim, source)
        if saved["data_hash"] != p.hash_mode():
            raise ValueError(f"Hash checkpoint {nim} berbeda dari data aktif")

        def native(image):
            rgb = ImageOps.exif_transpose(Image.fromarray(image)).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
            tensor = torch.from_numpy(np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1)[None].copy()) / 255
            with torch.inference_mode():
                return int(model(tensor).argmax(1)[0])

        if not np.array_equal([native(x) for x in xva], np.load(checkpoint / "pred_val.npy", allow_pickle=False)):
            raise RuntimeError(f"Prediksi checkpoint {nim} tidak cocok")
        for _ in range(10):
            native(xva[0])
        samples = []
        for _ in range(args.ulangan):
            start = time.perf_counter_ns()
            native(xva[0])
            samples.append((time.perf_counter_ns() - start) / 1e6)
        summary = json.loads((p.AKAR / f"results/{nim}/ringkasan_tiga_seed.json").read_text("utf-8"))
        loo = [json.loads((p.AKAR / f"results/{nim}/sprint2/final/loo_{g}/seed_1/metrics.json").read_text("utf-8"))["metrik"]["val_macro_f1"]
               for g in ("G1", "G2", "G3") if (p.AKAR / f"results/{nim}/sprint2/final/loo_{g}/seed_1/metrics.json").exists()]
        rows.append({"nim": nim, "jalur": name, "format": "pytorch", "berkas": "model.pt",
                     "f1_mean": summary["metrik"]["val_macro_f1"]["mean"], "f1_std": summary["metrik"]["val_macro_f1"]["std"],
                     "loo_f1_mean": float(np.mean(loo)) if len(loo) == 3 else None,
                     "ukuran_KiB": source.stat().st_size / 1024,
                     "latensi_median_ms": float(np.median(samples)), "latensi_p95_ms": float(np.percentile(samples, 95)),
                     "ulangan": args.ulangan, "pemanasan": 10, "threads": 4, "prediksi_artefak_cocok": True, "shortlist_bmin": False})
    best = max(r["f1_mean"] for r in rows if r["shortlist_bmin"])
    # Aturan pemilihan eksplisit: selisih <=0,03 tidak otomatis menang.
    eligible = [r for r in rows if r["shortlist_bmin"] and best - r["f1_mean"] <= 0.03]
    if all(r["loo_f1_mean"] is not None for r in eligible):
        best_loo = max(r["loo_f1_mean"] for r in eligible)
        eligible = [r for r in eligible if best_loo - r["loo_f1_mean"] <= 0.03]
    winner = min(eligible, key=lambda r: (r["latensi_median_ms"], r["ukuran_KiB"]))
    out = p.AKAR / "purwarupa"
    out.mkdir(exist_ok=True)
    for name in (winner["berkas"], "metadata.json"):
        shutil.copyfile(bench / winner["nim"] / name, out / name)
    predictor = Penghitung(out)
    chosen = [int(np.flatnonzero(yva == c)[0]) for c in range(5) if (yva == c).any()]
    examples = []
    for i in chosen:
        rec = provenance["citra"][int(val_idx[i])]
        examples.append({"berkas": rec["berkas"], "kelompok": "G1", "label": p.KELAS[int(yva[i])],
                         "label_jumlah": int(p.JUMLAH[yva[i]]), **predictor.prediksi(xva[i])})
    report = {"tanggal": datetime.now(timezone(timedelta(hours=7))).date().isoformat(), "mesin": {"sistem": platform.platform(), "cpu": platform.processor(), "torch_threads": 4},
              "cakupan_latensi": "Satu RGB uint8: orientasi/resize, fitur atau tensor, dan prediksi; pemuatan model dan baca file dikecualikan.",
              "aturan": "Shortlist RF/CNN/TL dalam 0,03 F1 rerata tiga seed terbaik; bila LOO tersedia, dalam 0,03 LOO terbaik pada shortlist; pilih median latensi terkecil, lalu ukuran. Aturan praktis tim, bukan uji signifikansi.",
              "kandidat": rows, "pembanding_native_dilewati": skipped,
              "terpilih": winner, "contoh_validasi": examples, "n_test": 0,
              "catatan": ["Lima contoh berupa tabel tanpa foto; tidak ada wajah partisipan yang dipublikasikan.",
                          "GRU/Transformer diukur memakai checkpoint PyTorch sebagai pembanding; ukurannya bukan ONNX dan bukan artefak deploy B-min.",
                          "Ukuran artefak berbeda dari ukuran ZIP/checkpoint latih; KiB = bytes/1024.",
                          "Latensi berasal dari CPU laptop ini, bukan klaim pengukuran pada komputer meja.",
                          "Seed 1 dipakai untuk artefak, bukan memilih seed terbaik; kualitas dilaporkan dari ketiga seed."]}
    p.tulis_json(p.AKAR / "reports/sprint2/purwarupa.json", report)
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
