"""RF lima posisi; ablation HOG saja vs HOG+warna. Artefak inferensi joblib."""
from pathlib import Path
import time
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

from src.pembanding.run import fitur as semua_fitur
from src.protokol import sprint2 as p


def fitur(x, jenis="gabungan"):
    all_features = semua_fitur(x)
    return all_features[:, :-48] if jenis == "hog" else all_features


def main():
    from src.latih_sprint2 import argumen, simpan
    parser = argumen("baseline")
    parser.add_argument("--fitur", choices=("gabungan", "hog"), default="gabungan")
    parser.add_argument("--pohon", type=int, default=200)
    args = parser.parse_args()
    if args.final:
        parser.error("--final/G4 dilarang pada Sprint 2")
    start = time.perf_counter()
    xtr, ytr, xva, yva, idx = p.muat(args.protokol, args.fold)
    model = RandomForestClassifier(n_estimators=args.pohon, class_weight="balanced", random_state=args.seed, n_jobs=1)
    model.fit(fitur(xtr, args.fitur), ytr)
    pred = model.predict(fitur(xva, args.fitur))
    folder = simpan(args, "rf_hog_color" if args.fitur == "gabungan" else "rf_hog", pred, yva, idx, time.perf_counter() - start)
    joblib.dump({"model": model, "fitur": args.fitur, "kelas": list(p.KELAS), "jumlah": p.JUMLAH.tolist(),
                 "data_hash": p.hash_mode(args.protokol)}, folder / "model.joblib", compress=3)


if __name__ == "__main__":
    main()
