"""Inferensi satu bingkai CPU memakai artefak B-min yang dipilih dari validasi."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


class Penghitung:
    def __init__(self, folder="purwarupa"):
        folder = Path(folder)
        self.meta = json.loads((folder / "metadata.json").read_text("utf-8"))
        if self.meta["format"] == "joblib":
            import joblib
            self.bundle = joblib.load(folder / self.meta["berkas"])
        else:
            import onnxruntime as ort
            options = ort.SessionOptions()
            options.intra_op_num_threads = 4
            options.inter_op_num_threads = 1
            self.session = ort.InferenceSession(str(folder / self.meta["berkas"]), sess_options=options,
                                                providers=["CPUExecutionProvider"])

    def prediksi(self, citra):
        image = Image.fromarray(citra) if isinstance(citra, np.ndarray) else citra
        rgb = ImageOps.exif_transpose(image).convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
        if self.meta["format"] == "joblib":
            from src.pembanding.sprint2 import fitur
            cls = int(self.bundle["model"].predict(fitur(np.asarray(rgb)[None], self.bundle["fitur"]))[0])
        else:
            x = np.asarray(rgb, dtype=np.float32).transpose(2, 0, 1)[None] / 255
            logits = self.session.run(None, {self.session.get_inputs()[0].name: x})[0]
            cls = int(logits.argmax(1)[0])
        return {"kelas": cls, "posisi": self.meta["kelas"][cls], "jumlah_orang": self.meta["jumlah"][cls]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gambar", type=Path, required=True)
    parser.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent / "purwarupa")
    args = parser.parse_args()
    with Image.open(args.gambar) as image:
        print(json.dumps(Penghitung(args.folder).prediksi(image), ensure_ascii=False))


if __name__ == "__main__":
    main()
