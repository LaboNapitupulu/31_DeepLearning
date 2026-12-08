"""CNN lima posisi, 3 blok konvolusi dari nol."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from torch import nn
from src.latih_sprint2 import Normalisasi, argumen, jalankan


def buat_model(mean, std, args):
    model = nn.Sequential(nn.Conv2d(3, 16, 5, stride=2, padding=2), nn.BatchNorm2d(16), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
        nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(),
        nn.AdaptiveAvgPool2d((2, 2)), nn.Flatten(), nn.Dropout(args.dropout), nn.Linear(256, 5))
    return Normalisasi(mean, std, model)


if __name__ == "__main__":
    jalankan(argumen("123450040").parse_args(), "cnn", buat_model)
