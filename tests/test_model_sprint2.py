from types import SimpleNamespace
import numpy as np
import pytest
import torch

from src.latih_sprint2 import DataLatih, modul_model
from src.protokol import sprint2 as p


@pytest.mark.parametrize("nim", ["123450037", "123450040", "123450078", "123450091"])
def test_semua_head_lima_posisi(nim):
    torch.set_num_threads(2)
    args = SimpleNamespace(dropout=0.2, tanpa_unduh=True)
    model = modul_model(nim).buat_model(torch.zeros(3), torch.ones(3), args).eval()
    with torch.inference_mode():
        result = model(torch.zeros(2, 3, 224, 224))
    assert result.shape == (2, 5)


def test_tl_backbone_beku_dan_batchnorm_tetap_eval():
    args = SimpleNamespace(dropout=0.2, tanpa_unduh=True)
    model = modul_model("123450037").buat_model(torch.zeros(3), torch.ones(3), args)
    model.train()
    assert not model.model.fitur.training
    assert all(not param.requires_grad for param in model.model.fitur.parameters())


def test_pemuat_fold_tidak_memakai_g4(tmp_path, monkeypatch):
    folder = tmp_path / "geser"
    folder.mkdir()
    groups = np.array(["G1", "G2", "G3", "G4"])
    np.savez(folder / "dataset.npz", X=np.arange(4)[:, None], y=np.arange(4), groups=groups,
             train=np.array([1, 2]), val=np.array([0]), test=np.array([3]))
    monkeypatch.setattr(p, "FOLDER", tmp_path)
    for fold in ("G1", "G2", "G3"):
        xtr, _, xva, _, _ = p.muat(fold=fold)
        assert 3 not in xtr and 3 not in xva


def test_validasi_tanpa_augmentasi_deterministik():
    x = np.full((1, 224, 224, 3), 100, dtype=np.uint8)
    data = DataLatih(x, np.array([1]), augmentasi=False)
    assert torch.equal(data[0][0], data[0][0])
