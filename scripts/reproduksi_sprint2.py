"""Satu perintah dari data arsip sampai hasil, pengujian, dan purwarupa Sprint 2."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import argparse
from datetime import datetime, timezone, timedelta
import os
import platform
import subprocess
import time

from src.protokol import sprint2 as p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arsip-sesi", type=Path)
    parser.add_argument("--arsip-kamera", type=Path)
    parser.add_argument("--loo", action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    steps = [["-m", "src.protokol.mutu"]]
    if args.arsip_sesi:
        steps[0] += ["--arsip-sesi", str(args.arsip_sesi.resolve())]
    if args.arsip_kamera:
        steps[0] += ["--arsip-kamera", str(args.arsip_kamera.resolve())]
    steps += [["-m", "pytest", "-q"], ["run_all.py", "--seeds", "1", "2", "3", *(["--loo"] if args.loo else [])],
              ["-m", "src.protokol.analisis"], ["scripts/periksa_hasil_sprint2.py"], ["scripts/bangun_purwarupa.py"]]
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "OMP_NUM_THREADS": "4", "OPENBLAS_NUM_THREADS": "2"}
    for step in steps:
        subprocess.run([sys.executable, "-B", *step], cwd=p.AKAR, env=env, check=True)
    report = {"tanggal_wib": datetime.now(timezone(timedelta(hours=7))).isoformat(),
              "durasi_detik": time.perf_counter() - start, "python": sys.version,
              "mesin": platform.platform(), "cpu": platform.processor(), "data_hash": p.hash_mode(),
              "hash_sesuai_acuan": p.hash_mode() == p.HASH_ACUAN,
              "langkah": steps, "semua_perintah_berhasil": True, "n_test": 0}
    p.tulis_json(p.AKAR / "reports/sprint2/reproduksi.json", report)
    subprocess.run([sys.executable, "-B", "scripts/dokumen_sprint2.py"], cwd=p.AKAR, env=env, check=True)


if __name__ == "__main__":
    main()
