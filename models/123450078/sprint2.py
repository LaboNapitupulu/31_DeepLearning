"""Transformer kecil lima posisi: 49 patch, dua encoder."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import torch
from torch import nn
from src.latih_sprint2 import Normalisasi, argumen, jalankan


class Transformer(nn.Module):
    def __init__(self, dropout):
        super().__init__()
        self.patch = nn.Conv2d(3, 64, 32, stride=32)
        self.pos = nn.Parameter(torch.empty(1, 49, 64))
        nn.init.trunc_normal_(self.pos, std=0.02)
        self.layers = nn.ModuleList([nn.TransformerEncoderLayer(64, 4, 128, dropout, activation="gelu", batch_first=True, norm_first=True) for _ in range(2)])
        self.head = nn.Sequential(nn.LayerNorm(64), nn.Linear(64, 5))

    def forward(self, x):
        x = self.patch(x).flatten(2).transpose(1, 2) + self.pos
        for layer in self.layers:
            x = layer(x)
        return self.head(x.mean(1))


def buat_model(mean, std, args):
    return Normalisasi(mean, std, Transformer(args.dropout))


if __name__ == "__main__":
    jalankan(argumen("123450078").parse_args(), "trf", buat_model)
