from types import SimpleNamespace

import torch

from src.latih_sprint2 import modul_model


def test_backbone_dan_batchnorm_tetap_beku_saat_latih():
    model = modul_model("123450037").buat_model(
        torch.zeros(3), torch.ones(3), SimpleNamespace(dropout=0.2, tanpa_unduh=True))
    model.train()
    assert not model.model.fitur.training
    assert all(not parameter.requires_grad for parameter in model.model.fitur.parameters())
    assert all(layer.training is False for layer in model.model.fitur.modules()
               if isinstance(layer, torch.nn.BatchNorm2d))
    assert all(parameter.requires_grad for parameter in model.model.kelas.parameters())


def test_classifier_menghasilkan_lima_posisi():
    torch.set_num_threads(2)
    model = modul_model("123450037").buat_model(
        torch.zeros(3), torch.ones(3), SimpleNamespace(dropout=0.2, tanpa_unduh=True)).eval()
    with torch.inference_mode():
        assert model(torch.zeros(2, 3, 224, 224)).shape == (2, 5)
