"""GRU lima posisi atas urutan baris citra."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from torch import nn
from src.latih_sprint2 import Normalisasi, argumen, jalankan


class GRU(nn.Module):
    def __init__(self, dropout):
        super().__init__()
        self.pool = nn.AvgPool2d(4)
        self.proyeksi = nn.Sequential(nn.Linear(168, 64), nn.LayerNorm(64), nn.GELU())
        self.gru = nn.GRU(64, 64, batch_first=True)
        self.head = nn.Sequential(nn.Dropout(dropout), nn.Linear(64, 5))

    def forward(self, x):
        seq = self.pool(x).permute(0, 2, 1, 3).flatten(2)
        _, state = self.gru(self.proyeksi(seq))
        return self.head(state[-1])


def buat_model(mean, std, args):
    return Normalisasi(mean, std, GRU(args.dropout))


if __name__ == "__main__":
    jalankan(argumen("123450091").parse_args(), "rnn", buat_model)
