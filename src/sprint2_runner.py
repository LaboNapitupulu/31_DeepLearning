"""Orkestrasi ablation, pemilihan konfigurasi satu seed, dan tiga seed akhir."""

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace

import numpy as np

from src.protokol import sprint2 as p

JALUR = {"123450037": "tl", "123450040": "cnn", "123450078": "trf", "123450091": "rnn", "baseline": "rf"}


def run(args):
    env = {**os.environ, "TORCH_HOME": str(p.AKAR / ".venv/torch-cache"), "PYTHONIOENCODING": "utf-8", "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "2"}
    print("$ python " + " ".join(map(str, args)), flush=True)
    subprocess.run([sys.executable, "-B", *map(str, args)], cwd=p.AKAR, env=env, check=True)


def metric(nim, varian):
    return json.loads((p.AKAR / f"results/{nim}/sprint2/{varian}/seed_1/metrics.json").read_text("utf-8"))


def backup_sprint1(nim):
    source = p.AKAR / "results" / nim
    target = p.AKAR / "results/arsip_sprint1" / nim
    if target.exists() or not (source / "metrics.json").exists():
        return
    current = json.loads((source / "metrics.json").read_text("utf-8"))
    if current.get("protokol") == "geser":
        return
    target.mkdir(parents=True)
    for name in ("metrics.json", "detail.json", "pred_val.npy", "seed_1", "seed_2", "seed_3"):
        path = source / name
        if path.is_dir():
            shutil.copytree(path, target / name)
        elif path.exists():
            shutil.copyfile(path, target / name)


def promote(nim):
    backup_sprint1(nim)
    root = p.AKAR / "results" / nim
    for seed in (1, 2, 3):
        source = root / f"sprint2/final/seed_{seed}"
        target = root / f"seed_{seed}"
        target.mkdir(exist_ok=True)
        for name in ("metrics.json", "detail.json", "pred_val.npy", "indeks_val.npy"):
            shutil.copyfile(source / name, target / name)
    for name in ("metrics.json", "detail.json", "pred_val.npy"):
        shutil.copyfile(root / "seed_1" / name, root / name)


def starter(seeds):
    from src.common.baseline import _rata, _standar, logistik
    from src.latih_sprint2 import simpan
    for seed in seeds:
        start = time.perf_counter()
        xtr, ytr, xva, yva, idx = p.muat()
        tx, vx = _standar(_rata(xtr), _rata(xva))
        pred = logistik(tx, ytr, vx, seed)
        args = SimpleNamespace(nim="baseline_starter", seed=seed, protokol="geser", varian="final", fold=None, out=None)
        simpan(args, "baseline", pred, yva, idx, time.perf_counter() - start,
               {"catatan": "Starter dipakai tanpa perubahan; batch 128 lebih besar dari 72 latih sehingga tidak ada pembaruan bobot."})
    if list(seeds) == [1, 2, 3]:
        promote("baseline_starter")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", nargs="+", type=int, default=[1, 2, 3])
    parser.add_argument("--hanya", nargs="+", choices=list(JALUR))
    parser.add_argument("--loo", action="store_true", help="Tambahan validasi silang hanya G1-G3")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--lanjut", action="store_true", help="Pakai hasil yang hash dan konfigurasinya cocok")
    args = parser.parse_args()
    if args.final:
        parser.error("--final/G4 dilarang pada Sprint 2")
    if args.seeds != [1, 2, 3]:
        parser.error("Konfigurasi akhir wajib --seeds 1 2 3 berurutan")
    selected = args.hanya or list(JALUR)
    for nim in selected:
        command = ["-m", "src.pembanding.sprint2"] if nim == "baseline" else [f"models/{nim}/sprint2.py"]
        variants = [("G0", "k", []), ("G1", "geser", []),
                    ("HOG" if nim == "baseline" else "A1", "geser", ["--fitur", "hog"] if nim == "baseline" else ["--augmentasi"])]
        for variant, protocol, extra in variants:
            file = p.AKAR / f"results/{nim}/sprint2/{variant}/seed_1/metrics.json"
            cached = args.lanjut and file.exists() and json.loads(file.read_text("utf-8")).get("data_hash") == p.hash_mode(protocol)
            if not cached:
                run([*command, "--seed", "1", "--varian", variant, "--protokol", protocol, *extra])
        candidates = variants[1:]
        winner = max(candidates, key=lambda v: (metric(nim, v[0])["metrik"]["val_macro_f1"], -metric(nim, v[0])["metrik"]["val_mae"], v[0] == "G1"))
        p.tulis_json(p.AKAR / f"results/{nim}/sprint2/pemilihan.json", {"dipilih": winner[0], "dasar": "F1 validasi seed 1; seri memakai MAE lalu varian sederhana", "seleksi_sebelum_seed_2_3": True})
        for seed in args.seeds:
            run([*command, "--seed", str(seed), "--varian", "final", *winner[2]])
        promote(nim)
        if args.loo:
            for fold in ("G1", "G2", "G3"):
                run([*command, "--seed", "1", "--varian", "final", "--fold", fold, *winner[2]])
    if args.hanya is None:
        starter(args.seeds)
        run(["-m", "src.protokol.analisis"])


if __name__ == "__main__":
    main()
