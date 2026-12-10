"""Siapkan kedua protokol dari arsip asli; audit waktu/lampu, tanpa model atau uji G4."""

import argparse
from collections import Counter
import json
from pathlib import Path
import statistics
import tarfile

import numpy as np
from PIL import Image, ImageOps

from . import sprint2 as p


def ekstrak(archive, target):
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as tar:
        tar.extractall(target, filter="data")


def bangun(session, camera, mode):
    kondisi = p.baca_csv(session / "label.csv")
    indeks = p.baca_csv(camera / "kamera_index.csv")
    if len(kondisi) != 160 or len(indeks) != 193:
        raise ValueError("Butuh log 160 kondisi dan indeks 193 foto ASLI; bukan paket kurasi 160 foto")
    if len({r["berkas"] for r in indeks}) != 193 or np.any(np.diff([float(r["t_host"]) for r in indeks]) <= 0):
        raise ValueError("Indeks kamera harus unik dan terurut waktu")
    lampu = [r for r in p.baca_csv(session / "aktuator.csv") if r["nama"] == "lampu"]
    lampu.sort(key=lambda r: float(r["t_host"]))
    pasangan = p.pasangan(kondisi, indeks, mode)
    x, y, pwm, groups, records = [], [], [], [], []
    for c, frame in pasangan:
        file = camera / "kamera" / frame["berkas"]
        with Image.open(file) as img:
            rgb = ImageOps.exif_transpose(img).convert("RGB")
            x.append(np.asarray(rgb.resize((224, 224), Image.Resampling.BILINEAR)))
        timestamp = float(frame["t_host"])
        actual = p.asof(lampu, timestamp)
        # Rekaman aktuator resmi menyimpan boolean 0/1, rencana memakai 0/255.
        if actual in (0, 1):
            actual *= 255
        if actual not in (0, 255):
            raise ValueError("Tidak ada keadaan lampu biner sebelum frame")
        y.append(p.KELAS.index(c["orang"]))
        pwm.append(int(actual))
        groups.append(c["kelompok"])
        records.append({"berkas": frame["berkas"], "sha256": p.sha(file), "kondisi": int(c["no"]),
                        "t_host": timestamp, "offset_detik": round(timestamp - float(c["t_mulai_host"]), 6),
                        "kelompok": c["kelompok"], "posisi": c["orang"], "kelas": y[-1],
                        "lampu_rancangan_kondisi": int(c["lampu"]), "lampu_pwm_saat_frame": int(actual)})
    folder = p.FOLDER / mode
    folder.mkdir(parents=True, exist_ok=True)
    splits = p.indeks_split(groups)
    np.savez_compressed(folder / "dataset.npz", X=np.stack(x), y=np.array(y, dtype=np.int64),
                        pwm=np.array(pwm, dtype=np.int64), groups=np.array(groups), **splits)
    provenance = {"jenis": "primer", "sprint": 2, "protokol": mode, "jendela_relatif_awal_detik": list(p.JENDELA[mode]),
                  "kelas": list(p.KELAS), "jumlah_per_kelas": p.JUMLAH.tolist(), "seed_split": 2026,
                  "kelompok_split": {k: list(v) for k, v in p.KELOMPOK.items()},
                  "ukuran_split": {k: len(v) for k, v in splits.items()},
                  "sumber": {"sesi": "sesi-20261123-120519", "kamera": "web-20261123-120524-ed41",
                             "sha256_label": p.sha(session / "label.csv"), "sha256_indeks": p.sha(camera / "kamera_index.csv"),
                             "sha256_aktuator": p.sha(session / "aktuator.csv")}, "citra": records}
    p.tulis_json(folder / "provenance.json", provenance)
    return {"protokol": mode, "jumlah_citra": len(y), "per_kelompok": dict(Counter(groups)),
            "ukuran_split": provenance["ukuran_split"], "data_hash": p.hash_mode(mode),
            "lampu_beda_dari_kondisi": sum(r["lampu_rancangan_kondisi"] != r["lampu_pwm_saat_frame"] for r in records)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arsip-sesi", type=Path)
    parser.add_argument("--arsip-kamera", type=Path)
    parser.add_argument("--strict-hash", action="store_true", help="Gagal bila hash belum sama dengan acuan pembimbing")
    args = parser.parse_args()
    session = p.FOLDER / "raw/sesi-asli/sesi-20261123-120519"
    camera = p.FOLDER / "raw/kamera-asli"
    if args.arsip_sesi:
        ekstrak(args.arsip_sesi, session.parent)
    if args.arsip_kamera:
        ekstrak(args.arsip_kamera, camera)
    if not (session / "label.csv").exists() or not (camera / "kamera_index.csv").exists():
        parser.error("Sediakan arsip sesi dan kamera asli melalui --arsip-sesi dan --arsip-kamera")
    source_manifest = json.loads((session / "manifest.json").read_text("utf-8"))
    for name in ("label.csv", "aktuator.csv"):
        if p.sha(session / name) != source_manifest["berkas"][name]["sha256"]:
            raise ValueError(f"SHA-256 sumber {name} tidak cocok manifest resmi")
    results = [bangun(session, camera, mode) for mode in p.JENDELA]
    active = {"sumber": "https://sd.itera.ac.id/workbench/meja-5volt#data-meja",
              "berkas": ["data/sprint2/geser/dataset.npz", "data/sprint2/geser/provenance.json"],
              "catatan": "Sprint 2: 144 bingkai asli, lima posisi, jendela [awal+10.5, awal+15), lampu as-of frame, G4 terkunci."}
    # Manifest Sprint 1 tetap dapat ditelusuri pada git; NPZ/provenance lamanya tidak diubah.
    p.tulis_json(p.AKAR / "data/MANIFEST.json", active)
    times = [float(r["t_host"]) for r in p.baca_csv(camera / "kamera_index.csv")]
    report = {"sumber": "arsip_resmi_sprint1", "kondisi": 160, "frame_asli": len(times),
              "median_interval_kamera_detik": statistics.median(np.diff(times)), "protokol": results,
              "hash_acuan_kartu": p.HASH_ACUAN, "hash_aktual": results[1]["data_hash"],
              "hash_sesuai_acuan": results[1]["data_hash"] == p.HASH_ACUAN,
              "data_uji_dievaluasi": False,
              "catatan": ["Hash aktual tidak diganti dengan hash acuan. Paket implementasi acuan belum dibagikan.",
                          "Koreksi lampu menggunakan nilai aktuator terakhir sebelum frame, bukan lampu kondisi yang digeser.",
                          "PWM 0/255 tidak otomatis dinamai mati/nyala tanpa kalibrasi fisik.",
                          "Ablation k vs geser juga mengubah jumlah/frame; kesimpulan harus menyebut keterbatasan ini."]}
    p.tulis_json(p.AKAR / "reports/sprint2/mutu.json", report)
    print(json.dumps(report, indent=2))
    if args.strict_hash and not report["hash_sesuai_acuan"]:
        raise SystemExit("Hash belum sama dengan acuan; minta paket/konfirmasi protokol kepada pembimbing")


if __name__ == "__main__":
    main()
