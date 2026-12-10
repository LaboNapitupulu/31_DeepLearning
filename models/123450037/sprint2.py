"""TL lima posisi: MobileNetV3-Small ImageNet dengan backbone beku."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from torch import nn
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
from src.latih_sprint2 import Normalisasi, argumen, jalankan


class TL(nn.Module):
    def __init__(self, dropout, tanpa_unduh=False):
        super().__init__()
        base = mobilenet_v3_small(weights=None if tanpa_unduh else MobileNet_V3_Small_Weights.IMAGENET1K_V1)
        self.fitur = base.features
        self.fitur.requires_grad_(False)
        self.kelas = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(dropout), nn.Linear(576, 5))

    def train(self, mode=True):
        super().train(mode)
        self.fitur.eval()
        return self

    def forward(self, x):
        return self.kelas(self.fitur(x))


def buat_model(mean, std, args):
    return Normalisasi(mean, std, TL(args.dropout, getattr(args, "tanpa_unduh", False)))


if __name__ == "__main__":
    jalankan(argumen("123450037", epochs=15, lr=0.003).parse_args(), "tl", buat_model)
