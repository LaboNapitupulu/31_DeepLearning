"""Periksa hash, prediksi, metrik, dan manifest artefak akhir tanpa evaluasi G4."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import hashlib
from datetime import datetime, timedelta, timezone
import numpy as np

from src.common import manifest
from src.protokol import sprint2 as p


def main():
    if manifest.data_hash(b"split:2026") != p.hash_mode():
        raise SystemExit("MANIFEST aktif berbeda dari dataset geser")
    checks = []
    nims = ("123450037", "123450040", "123450078", "123450091", "baseline", "baseline_starter")
    artifacts = {}
    for nim in nims:
        base = p.AKAR / "results" / nim
        files = sorted((base / "sprint2").rglob("metrics.json"))
        if len(files) < 3:
            raise ValueError(f"Hasil belum lengkap: {nim}")
        for file in files:
            result = json.loads(file.read_text("utf-8"))
            folder = file.parent
            if result["n_test"] != 0 or result["data_hash"] != p.hash_mode(result["protokol"]):
                raise ValueError(f"Hash atau n_test salah: {file}")
            _, _, _, y, idx = p.muat(result["protokol"], result["fold"])
            pred = np.load(folder / "pred_val.npy", allow_pickle=False)
            if not np.array_equal(idx, np.load(folder / "indeks_val.npy", allow_pickle=False)):
                raise ValueError(f"Indeks validasi tidak cocok: {file}")
            metric, _ = p.metrik(y, pred)
            for key, value in metric.items():
                if not np.isclose(result["metrik"][key], value, atol=1e-12, rtol=0):
                    raise ValueError(f"Metrik {key} salah: {file}")
            if any(folder.glob("*test*.npy")):
                raise ValueError(f"Prediksi uji tidak boleh ada: {folder}")
            checks.append(file.relative_to(p.AKAR).as_posix())
        canonical = json.loads((base / "metrics.json").read_text("utf-8"))
        if canonical["seed"] != 1 or canonical["data_hash"] != p.hash_mode():
            raise ValueError(f"Artefak utama {nim} bukan hasil seed 1 protokol geser")
        artifacts[nim] = {}
        for seed in (1, 2, 3):
            folder = base / f"sprint2/final/seed_{seed}"
            artifacts[nim][str(seed)] = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                                        for f in sorted(folder.iterdir()) if f.name in {"metrics.json", "detail.json", "pred_val.npy", "indeks_val.npy"}}
    report = {"tanggal": datetime.now(timezone(timedelta(hours=7))).date().isoformat(), "data_hash": p.hash_mode(), "hash_acuan": p.HASH_ACUAN,
              "hash_acuan_cocok": p.hash_mode() == p.HASH_ACUAN, "n_run_diperiksa": len(checks),
              "semua_metrik_cocok_prediksi": True, "n_test": 0, "run": checks, "sha256_artefak": artifacts}
    p.tulis_json(p.AKAR / "reports/sprint2/verifikasi-artefak.json", report)
    print(json.dumps({k: v for k, v in report.items() if k not in ("run", "sha256_artefak")}, indent=2))


if __name__ == "__main__":
    main()
