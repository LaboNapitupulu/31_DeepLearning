"""Audit arsip sintetis lama dan data primer; tidak membuat simulasi/model baru."""

import argparse
from collections import Counter
import csv
import hashlib
from io import BytesIO, StringIO
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
from PIL import Image

AKAR = Path(__file__).resolve().parents[2]
FOLDER = Path(__file__).resolve().parent


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(data_dir, arsip):
    checks = []

    def check(nama, benar):
        checks.append({"butir": nama, "lulus": bool(benar)})
        if not benar:
            raise ValueError(f"Pemeriksaan gagal: {nama}")

    with zipfile.ZipFile(arsip) as z:
        check("Arsip tidak rusak", z.testzip() is None)
        check("Nama berkas arsip relatif dan aman", all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist()))
        conditions = list(csv.DictReader(StringIO(z.read("sesi_simulasi/label.csv").decode("utf-8-sig"))))
        frames = list(csv.DictReader(StringIO(z.read("sesi_simulasi/kamera_index.csv").decode("utf-8-sig"))))
        counts = Counter(row["kelompok"] for row in conditions)
        check("Sintetis: 160 kondisi dan 40 per kelompok", len(conditions) == 160 and counts == {g: 40 for g in ("G1", "G2", "G3", "G4")})
        check("Sintetis: nomor kondisi unik", len({row["no"] for row in conditions}) == 160)
        for g in counts:
            combos = Counter((r["orang"], r["lampu"]) for r in conditions if r["kelompok"] == g)
            check(f"Sintetis: {g} 10 kombinasi x 4 ulangan", len(combos) == 10 and set(combos.values()) == {4})
        check("Sintetis: 480 nama frame unik", len(frames) == 480 and len({r["berkas"] for r in frames}) == 480)
        for row in frames:
            with Image.open(BytesIO(z.read("sesi_simulasi/kamera/" + row["berkas"]))) as im:
                im.verify()
        check("Sintetis: seluruh JPEG dapat dibaca", True)
        kept = []
        for c in conditions:
            lo, hi = float(c["t_mulai_host"]) + 1, float(c["t_selesai_host"])
            selected = [r for r in frames if lo <= float(r["t_host"]) < hi]
            check(f"Sintetis: kondisi {c['no']} menyisakan 2 frame", len(selected) == 2)
            kept.extend(r["berkas"] for r in selected)
        check("Sintetis: pemotongan menyisakan 320 frame unik", len(kept) == len(set(kept)) == 320)

    annotations = csv_rows(data_dir / "anotasi_visual.csv")
    index = {r["berkas"]: float(r["t_host"]) for r in csv_rows(data_dir / "kamera_index.csv")}
    plan = {r["no"]: r for r in csv_rows(data_dir / "label.csv")}
    provenance_path = data_dir / "okupansi/provenance.json"
    provenance = json.loads(provenance_path.read_text("utf-8"))
    by_file = {r["berkas"]: r for r in provenance["citra"]}
    check("Primer: 160 JPEG, anotasi, indeks dan provenance berpasangan", len(annotations) == len(index) == len(by_file) == 160 and {r["berkas"] for r in annotations} == index.keys() == by_file.keys())
    rows = []
    for a in annotations:
        name = a["berkas"]
        p = by_file[name]
        check(f"Primer: SHA-256 {name}", sha(data_dir / "kamera" / name) == p["sha256"])
        check(f"Primer: timestamp dan label {name}", float(a["t_host"]) == index[name] == p["t_host"] and int(a["okupansi"]) == p["orang"] and a["kelompok_rancangan"] == p["kelompok"])
        with Image.open(data_dir / "kamera" / name) as im:
            im.verify()
        slot = plan[a["no_slot_rancangan"]]
        time = float(a["t_host"])
        actual = next((c for c in plan.values() if float(c["t_mulai_host"]) <= time < float(c["t_selesai_host"])), None)
        rows.append({"berkas": name, "kelompok_alokasi": a["kelompok_rancangan"], "kelompok_blok_sumber": a["kelompok_blok_sumber"], "label_anotasi": int(a["okupansi"]), "jumlah_rancangan": int(slot["orang"][0]), "jumlah_berbeda": int(a["okupansi"]) != int(slot["orang"][0]), "foto_luar_blok": not a["kelompok_blok_sumber"], "slot_rancangan": a["no_slot_rancangan"], "kondisi_pada_timestamp": actual["no"] if actual else "", "dalam_jendela_slot_setelah_1_detik": float(slot["t_mulai_host"]) + 1 <= time < float(slot["t_selesai_host"]), "gerak_dinilai_otomatis": False})
    source = provenance["sesi"][0]
    check("Primer: sidik CSV cocok provenance", sha(data_dir / "anotasi_visual.csv") == source["sha256_anotasi"] and sha(data_dir / "kamera_index.csv") == source["sha256_indeks"])
    primary_groups = Counter(r["kelompok_alokasi"] for r in rows)
    check("Primer: 40 citra per kelompok alokasi", primary_groups == {g: 40 for g in ("G1", "G2", "G3", "G4")})
    with np.load(data_dir / "okupansi/dataset.npz", allow_pickle=False) as npz:
        check("Primer: label NPZ sesuai urutan provenance", np.array_equal(npz["y"], [p["orang"] for p in provenance["citra"]]))
        parts = [npz[s] for s in ("train", "val", "test")]
        check("Primer: split 80/40/40 mencakup setiap indeks sekali", [len(p) for p in parts] == [80, 40, 40] and sorted(np.concatenate(parts).tolist()) == list(range(160)))
    groups = [set(provenance["kelompok_split"][s]) for s in ("train", "val", "test")]
    check("Primer: ID kelompok alokasi tidak melintasi split", all(not groups[i] & groups[j] for i in range(3) for j in range(i + 1, 3)))
    manifest = json.loads((data_dir / "MANIFEST.json").read_text("utf-8"))
    digest = hashlib.sha256()
    for name in sorted(manifest["berkas"]):
        check(f"MANIFEST: lokasi berada di data/: {name}", name.startswith("data/") and ".." not in Path(name).parts)
        digest.update(name.encode())
        digest.update((data_dir / Path(name).relative_to("data")).read_bytes())
    digest.update(b"split:2026")
    return {"tanggal": "2026-12-04", "jenis": "pemeriksaan_alternatif_retrospektif", "simulasi_dijalankan_ulang": False, "model_dilatih_atau_dievaluasi": False, "gladi_langsung_dilakukan": False, "simulasi_resmi_meja_dilakukan": False, "penyerahan_langsung_ke_ridwan_dikonfirmasi": False, "sintetis": {"sha256_zip": sha(arsip), "kondisi": len(conditions), "per_kelompok": dict(counts), "frame_sumber": len(frames), "frame_setelah_pemotongan": len(kept)}, "primer": {"data_hash": digest.hexdigest()[:32], "citra": len(rows), "per_kelompok": dict(primary_groups), "jumlah_berbeda_dari_slot_rancangan": sum(r["jumlah_berbeda"] for r in rows), "foto_luar_blok": sum(r["foto_luar_blok"] for r in rows), "foto_dalam_jendela_slot_setelah_1_detik": sum(r["dalam_jendela_slot_setelah_1_detik"] for r in rows)}, "semua_pemeriksaan_integritas_lulus": True, "jumlah_pemeriksaan_integritas": len(checks), "pemeriksaan_integritas": checks, "batasan": ["Ini pemeriksaan data yang sudah direkam, bukan gladi sebelum slot.", "Waktu perpindahan dan kesiapan bahan saat slot tidak dapat dibuktikan dari audit ini.", "Keberadaan paket di repo bersama tidak membuktikan Ridwan sudah mengunduh atau menerima.", "Label visual asli dipertahankan; sosok parsial di tepi memerlukan aturan area okupansi dan peninjauan tim.", "18 foto luar blok tidak membuktikan identitas partisipan terpisah."]}, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=AKAR / "data")
    parser.add_argument("--arsip", type=Path, default=FOLDER / "bukti/sesi-sintetis-tim31.zip")
    parser.add_argument("--out", type=Path, default=FOLDER / "bukti/hasil-audit.json")
    args = parser.parse_args()
    result, rows = audit(args.data_dir, args.arsip)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (args.out.parent / "temuan-per-citra.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({k: result[k] for k in ("sintetis", "primer", "jumlah_pemeriksaan_integritas", "semua_pemeriksaan_integritas_lulus")}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit(str(exc))
