"""Pelatihan lima posisi Sprint 2 dengan augmentasi khusus latih dan G4 terkunci."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
import platform
from pathlib import Path
import random
import time

import numpy as np
from PIL import Image
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

from src.protokol import sprint2 as p
from src.latih_citra import statistik_latih


def argumen(nim, epochs=12, lr=0.001):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--epochs", type=int, default=epochs)
    parser.add_argument("--lr", type=float, default=lr)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--perangkat", default=f"{platform.system()} CPU {platform.processor()}")
    parser.add_argument("--dropout", type=float, default=0.2)
    parser.add_argument("--protokol", choices=("k", "geser"), default="geser")
    parser.add_argument("--augmentasi", action="store_true")
    parser.add_argument("--varian", default="final")
    parser.add_argument("--fold", choices=("G1", "G2", "G3"))
    parser.add_argument("--final", action="store_true", help="Dilarang pada Sprint 2")
    parser.add_argument("--out", type=Path)
    parser.set_defaults(nim=nim)
    return parser


class DataLatih(Dataset):
    def __init__(self, x, y, augmentasi=False):
        self.x, self.y = x, y
        steps = []
        if augmentasi:
            steps = [transforms.RandomHorizontalFlip(), transforms.RandomAffine(0, translate=(0.05, 0.05)),
                     transforms.ColorJitter(brightness=0.2)]
        self.transform = transforms.Compose([*steps, transforms.ToTensor()])

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        return self.transform(Image.fromarray(self.x[i])), int(self.y[i])


class Normalisasi(nn.Module):
    def __init__(self, mean, std, model):
        super().__init__()
        self.register_buffer("mean", mean.reshape(1, 3, 1, 1))
        self.register_buffer("std", std.reshape(1, 3, 1, 1))
        self.model = model

    def forward(self, x):
        return self.model((x - self.mean) / self.std)


def folder_hasil(args):
    if args.out:
        return args.out
    suffix = f"loo_{args.fold}/seed_{args.seed}" if args.fold else f"seed_{args.seed}"
    return p.AKAR / "results" / args.nim / "sprint2" / args.varian / suffix


def simpan(args, model_name, pred, y, val_idx, durasi, extra=None):
    folder = folder_hasil(args)
    folder.mkdir(parents=True, exist_ok=True)
    with np.load(p.FOLDER / args.protokol / "dataset.npz", allow_pickle=False) as z:
        lamps = z["pwm"][val_idx]
    metrics, detail = p.metrik(y, pred, lamps)
    data_hash = p.hash_mode(args.protokol)
    result = {"metrik": metrics, "seed": args.seed, "data_hash": data_hash, "model": model_name,
              "perangkat": getattr(args, "perangkat", f"{platform.system()} CPU {platform.processor()}"), "n_val": len(y), "n_test": 0,
              "durasi_detik": round(durasi, 6), "protokol": args.protokol, "kelas": list(p.KELAS),
              "fold": args.fold, "varian": args.varian}
    np.save(folder / "pred_val.npy", np.asarray(pred, dtype=np.int64))
    np.save(folder / "indeks_val.npy", val_idx)
    config = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
    p.tulis_json(folder / "metrics.json", result)
    p.tulis_json(folder / "detail.json", {"data_hash": data_hash, "seed": args.seed,
                  "konfigurasi": config, **detail, **(extra or {})})
    print(json.dumps({"folder": str(folder.relative_to(p.AKAR)) if folder.is_relative_to(p.AKAR) else str(folder), **metrics}), flush=True)
    return folder


@torch.inference_mode()
def prediksi(model, x, batch_size=16):
    model.eval()
    tensors = torch.from_numpy(np.ascontiguousarray(x.transpose(0, 3, 1, 2))).float() / 255
    return np.concatenate([model(batch).argmax(1).numpy() for batch in tensors.split(batch_size)])


def jalankan(args, model_name, builder):
    if args.final:
        raise SystemExit("--final/G4 dilarang pada Sprint 2")
    if min(args.epochs, args.batch_size, args.threads) < 1 or not 0 <= args.seed < 2**32:
        raise SystemExit("Seed, epoch, batch, atau thread tidak sah")
    os.environ.setdefault("TORCH_HOME", str(p.AKAR / ".venv/torch-cache"))
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.set_num_threads(args.threads)
    torch.use_deterministic_algorithms(True)
    start = time.perf_counter()
    xtr, ytr, xva, yva, idx = p.muat(args.protokol, args.fold)
    tx = torch.from_numpy(np.ascontiguousarray(xtr.transpose(0, 3, 1, 2)))
    mean, std = statistik_latih(tx, args.batch_size)
    model = builder(mean, std, args)
    optim = torch.optim.AdamW((v for v in model.parameters() if v.requires_grad), lr=args.lr, weight_decay=0.01)
    loader = DataLoader(DataLatih(xtr, ytr, args.augmentasi), batch_size=args.batch_size,
                        shuffle=True, generator=torch.Generator().manual_seed(args.seed), num_workers=0)
    losses = []
    for epoch in range(args.epochs):
        model.train()
        total = 0.0
        for x, y in loader:
            optim.zero_grad(set_to_none=True)
            loss = nn.functional.cross_entropy(model(x), y)
            loss.backward()
            optim.step()
            total += float(loss.detach()) * len(y)
        losses.append(total / len(ytr))
    pred = prediksi(model, xva, args.batch_size)
    folder = simpan(args, model_name, pred, yva, idx, time.perf_counter() - start,
                    {"loss_latih": losses, "normalisasi_mean": mean.tolist(), "normalisasi_std": std.tolist(),
                     "n_latih": len(ytr), "parameter": sum(v.numel() for v in model.parameters()),
                     "parameter_dilatih": sum(v.numel() for v in model.parameters() if v.requires_grad)})
    torch.save({"state_dict": model.state_dict(), "mean": mean, "std": std,
                "args": {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()},
                "data_hash": p.hash_mode(args.protokol)}, folder / "model.pt")


def modul_model(nim):
    path = p.AKAR / "models" / nim / "sprint2.py"
    spec = spec_from_file_location("model_" + nim, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def muat_checkpoint(nim, checkpoint):
    from types import SimpleNamespace
    saved = torch.load(checkpoint, map_location="cpu", weights_only=True)
    args = SimpleNamespace(**saved["args"])
    args.tanpa_unduh = True
    model = modul_model(nim).buat_model(saved["mean"], saved["std"], args)
    model.load_state_dict(saved["state_dict"])
    return model.eval(), saved
