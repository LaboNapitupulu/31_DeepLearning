import numpy as np
import pytest

from src.protokol.sprint2 import asof, indeks_split, metrik, muat, pasangan


def test_jendela_batas_dan_geser():
    kondisi = [{"t_mulai_host": "100", "no": "1"}]
    frames = [{"berkas": str(t), "t_host": str(t)} for t in (100.5, 101, 104, 110.49, 110.5, 114.99, 115)]
    assert [f["berkas"] for _, f in pasangan(kondisi, frames)] == ["110.5", "114.99"]
    assert [f["berkas"] for _, f in pasangan(kondisi, frames, "k")] == ["101"]


def test_frame_tidak_boleh_digandakan():
    with pytest.raises(ValueError):
        pasangan([{"t_mulai_host": "100"}] * 2, [{"berkas": "a", "t_host": "111"}])


def test_lampu_asof_tanpa_melihat_masa_depan():
    rows = [{"t_host": "1", "nilai": "0"}, {"t_host": "3", "nilai": "255"}]
    assert asof(rows, 0) is None
    assert asof(rows, 2.9) == 0
    assert asof(rows, 3) == 255


def test_kelompok_tidak_melintasi_split():
    groups = np.array(["G4", "G2", "G1", "G3", "G1"])
    splits = indeks_split(groups)
    assert set(groups[splits["train"]]) == {"G2", "G3"}
    assert set(groups[splits["val"]]) == {"G1"}
    assert set(groups[splits["test"]]) == {"G4"}
    assert sorted(np.concatenate(list(splits.values())).tolist()) == list(range(5))


def test_lima_posisi_mae_memakai_jumlah_bukan_id_kelas():
    m, _ = metrik([1, 3], [2, 4])
    assert m["val_mae"] == 0.5  # duduk -> berdiri: 0; dua -> tiga: 1
    assert m["val_acc"] == 0


def test_f1_makro_tetap_lima_kelas():
    m, d = metrik([0, 0], [0, 0], [0, 255])
    assert m["val_macro_f1"] == 0.2
    assert d["per_lampu_pwm"]["0"]["n"] == 1


def test_fold_uji_ditolak_sebelum_memuat_data():
    with pytest.raises(ValueError):
        muat(fold="G4")
