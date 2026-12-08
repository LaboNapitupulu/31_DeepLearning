"""Kontrak Sprint 2: lima posisi, jendela waktu, dan G4 terkunci."""

from bisect import bisect_right
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

AKAR = Path(__file__).resolve().parents[2]
FOLDER = AKAR / "data/sprint2"
KELAS = ("0 orang", "1 orang duduk", "1 orang berdiri", "2 orang", "3 orang")
JUMLAH = np.array([0, 1, 1, 2, 3], dtype=np.int64)
KELOMPOK = {"train": ("G2", "G3"), "val": ("G1",), "test": ("G4",)}
JENDELA = {"k": (1.0, 4.0), "geser": (10.5, 15.0)}
HASH_ACUAN = "29e0f18e89b65cbb209ee2dae782784d"


def baca_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pasangan(kondisi, indeks, mode="geser"):
    """Batas kiri inklusif, kanan eksklusif, waktu relatif awal kondisi."""
    kiri, kanan = JENDELA[mode]
    hasil = []
    seen = set()
    for c in kondisi:
        awal = float(c["t_mulai_host"])
        for foto in indeks:
            if awal + kiri <= float(foto["t_host"]) < awal + kanan:
                if foto["berkas"] in seen:
                    raise ValueError("Satu frame dipasangkan dengan lebih dari satu kondisi")
                seen.add(foto["berkas"])
                hasil.append((c, foto))
    return hasil


def asof(rows, waktu, kolom="nilai"):
    if not rows:
        return None
    times = [float(r["t_host"]) for r in rows]
    i = bisect_right(times, waktu) - 1
    return float(rows[i][kolom]) if i >= 0 else None


def indeks_split(groups):
    groups = np.asarray(groups)
    if set(groups) - {"G1", "G2", "G3", "G4"}:
        raise ValueError("Kelompok tidak dikenal")
    return {nama: np.flatnonzero(np.isin(groups, daftar)) for nama, daftar in KELOMPOK.items()}


def hash_mode(mode="geser"):
    h = hashlib.sha256()
    for suffix in ("dataset.npz", "provenance.json"):
        nama = f"data/sprint2/{mode}/{suffix}"
        h.update(nama.encode())
        h.update((AKAR / nama).read_bytes())
    h.update(b"split:2026")
    return h.hexdigest()[:32]


def muat(mode="geser", fold=None):
    if fold is not None and fold not in ("G1", "G2", "G3"):
        raise ValueError("LOO hanya boleh G1-G3; G4 terkunci")
    path = FOLDER / mode / "dataset.npz"
    if not path.exists():
        raise FileNotFoundError("Jalankan python -m src.protokol.mutu dengan arsip Sprint 1 asli")
    with np.load(path, allow_pickle=False) as z:
        # Fold tambahan hanya memakai kelompok pengembangan G1-G3.
        if fold is None:
            tr, va = z["train"], z["val"]
        else:
            if fold not in ("G1", "G2", "G3"):
                raise ValueError("LOO hanya boleh G1-G3; G4 terkunci")
            va = np.flatnonzero(z["groups"] == fold)
            tr = np.flatnonzero(np.isin(z["groups"], [g for g in ("G1", "G2", "G3") if g != fold]))
        return z["X"][tr], z["y"][tr], z["X"][va], z["y"][va], va.copy()


def metrik(y, pred, lampu=None):
    from src.common.evaluate import akurasi
    y, pred = np.asarray(y, dtype=int), np.asarray(pred, dtype=int)
    if y.shape != pred.shape or not np.isin(y, range(5)).all() or not np.isin(pred, range(5)).all():
        raise ValueError("Label/prediksi wajib lima kelas dan ukuran sama")
    matrix = np.zeros((5, 5), dtype=int)
    np.add.at(matrix, (y, pred), 1)
    f1 = []
    for c in range(5):
        denom = matrix[c].sum() + matrix[:, c].sum()
        f1.append(2 * matrix[c, c] / denom if denom else 0.0)
    out = {"val_acc": akurasi(y, pred), "val_macro_f1": float(np.mean(f1)),
           "val_mae": float(np.abs(JUMLAH[y] - JUMLAH[pred]).mean())}
    detail = {"confusion_matrix": matrix.tolist(), "f1_per_posisi": dict(zip(KELAS, f1))}
    if lampu is not None:
        detail["per_lampu_pwm"] = {}
        for value in np.unique(lampu):
            mask = np.asarray(lampu) == value
            sub, _ = metrik(y[mask], pred[mask])
            detail["per_lampu_pwm"][str(int(value))] = {"n": int(mask.sum()), **sub}
    return out, detail


def tulis_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
