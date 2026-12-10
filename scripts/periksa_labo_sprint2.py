"""Verifikasi hasil TL, manifest aktif, dan artefak B-min tanpa evaluasi G4."""
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
from inferensi import Penghitung
from src.common import manifest
from src.protokol import sprint2 as p


def baca(path):
    return json.loads(path.read_text('utf-8'))


def main():
    current_hash = p.hash_mode()
    assert current_hash == manifest.data_hash(b'split:2026')
    base = ROOT / 'results/123450037'
    runs = []
    for path in sorted((base / 'sprint2').rglob('metrics.json')):
        result = baca(path)
        _, _, _, labels, indices = p.muat(result['protokol'], result['fold'])
        prediction = np.load(path.parent / 'pred_val.npy', allow_pickle=False)
        assert result['seed'] in (1,2,3) and result['n_val'] == len(labels) and result['n_test'] == 0
        assert result['data_hash'] == p.hash_mode(result['protokol'])
        assert np.array_equal(indices, np.load(path.parent / 'indeks_val.npy', allow_pickle=False))
        metrics, _ = p.metrik(labels, prediction)
        assert all(np.isclose(value, result['metrik'][key], rtol=0, atol=1e-12) for key, value in metrics.items())
        runs.append(path.relative_to(ROOT).as_posix())
    assert len(runs) == 9
    summary = baca(base / 'ringkasan_tiga_seed.json')
    assert summary['seeds'] == [1,2,3] and summary['data_hash'] == current_hash and summary['n_test'] == 0
    final = [baca(base / f'sprint2/final/seed_{seed}/metrics.json') for seed in (1,2,3)]
    for key, values in summary['metrik'].items():
        scores = [item['metrik'][key] for item in final]
        assert np.isclose(values['mean'], np.mean(scores), rtol=0, atol=1e-12)
        assert np.isclose(values['std'], np.std(scores, ddof=1), rtol=0, atol=1e-12)
    for seed in (1,2,3):
        for name in ('metrics.json','detail.json','pred_val.npy','indeks_val.npy'):
            assert (base / f'seed_{seed}' / name).read_bytes() == (base / f'sprint2/final/seed_{seed}' / name).read_bytes()
    for name in ('metrics.json','detail.json','pred_val.npy'):
        assert (base / name).read_bytes() == (base / 'seed_1' / name).read_bytes()

    report = baca(ROOT / 'reports/sprint2/purwarupa.json')
    meta = baca(ROOT / 'purwarupa/metadata.json')
    assert report['n_test'] == 0 and meta['data_hash'] == current_hash and meta['seed_artefak'] == 1
    assert meta['nim'] == report['terpilih']['nim']
    _, _, images, labels, indices = p.muat()
    predictor = Penghitung(ROOT / 'purwarupa')
    predictions = np.array([predictor.prediksi(image)['kelas'] for image in images])
    reference = np.load(ROOT / f"results/{meta['nim']}/sprint2/final/seed_1/pred_val.npy", allow_pickle=False)
    assert np.array_equal(predictions, reference)
    stats, _ = p.metrik(labels, predictions)
    assert all(np.isclose(value, baca(ROOT / f"results/{meta['nim']}/sprint2/final/seed_1/metrics.json")['metrik'][key], atol=1e-12, rtol=0)
               for key, value in stats.items())
    provenance = baca(p.FOLDER / 'geser/provenance.json')['citra']
    val = {provenance[int(i)]['berkas']: (int(y), int(pred)) for i,y,pred in zip(indices,labels,predictions)}
    assert len(report['contoh_validasi']) == 5
    for example in report['contoh_validasi']:
        y, pred = val[example['berkas']]
        assert example['kelompok'] == 'G1' and example['label'] == p.KELAS[y]
        assert example['kelas'] == pred and example['jumlah_orang'] == int(p.JUMLAH[pred])
    artifact = ROOT / 'purwarupa' / meta['berkas']
    assert np.isclose(report['terpilih']['ukuran_KiB'], artifact.stat().st_size / 1024)
    code = ['models/123450037/sprint2.py','src/protokol/sprint2.py','src/latih_sprint2.py','src/sprint2_runner.py',
            'inferensi.py','scripts/bangun_purwarupa.py']
    proof = {'tanggal': datetime.now(timezone(timedelta(hours=7))).date().isoformat(),
             'commit_base': subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
             'data_hash': current_hash, 'hash_acuan': p.HASH_ACUAN, 'hash_acuan_cocok': current_hash == p.HASH_ACUAN,
             'run_diperiksa': runs, 'n_run': len(runs), 'n_test': 0,
             'metrik_dan_ringkasan_valid': True, 'promosi_artefak_cocok': True,
             'onnx_cocok_36_validasi': True, 'contoh_validasi_sesuai': True,
             'artefak': {'berkas': artifact.relative_to(ROOT).as_posix(), 'bytes': artifact.stat().st_size,
                         'sha256': hashlib.sha256(artifact.read_bytes()).hexdigest()},
             'sha256_kode': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in code}}
    p.tulis_json(ROOT / 'reports/sprint2/verifikasi-labo.json', proof)
    print(json.dumps(proof, indent=2))


if __name__ == '__main__':
    main()
