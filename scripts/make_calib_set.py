"""Create a calibration dataset by augmenting a single sample image.

Usage:
  python scripts/make_calib_set.py --src examples/sample_scene.jpg --out .calib --n 50

This will write `n` images into the output directory.
"""
import argparse
from pathlib import Path
import random

from PIL import Image, ImageEnhance, ImageOps


def augment(im: Image.Image):
    # random flip
    if random.random() > 0.5:
        im = ImageOps.mirror(im)
    # random rotate
    angle = random.uniform(-10, 10)
    im = im.rotate(angle)
    # random color jitter
    enh = ImageEnhance.Color(im)
    im = enh.enhance(random.uniform(0.8, 1.2))
    # random brightness
    enh = ImageEnhance.Brightness(im)
    im = enh.enhance(random.uniform(0.85, 1.15))
    # random crop and resize back
    w, h = im.size
    crop = int(min(w, h) * random.uniform(0.7, 1.0))
    left = random.randint(0, max(0, w - crop))
    top = random.randint(0, max(0, h - crop))
    im = im.crop((left, top, left + crop, top + crop)).resize((w, h))
    return im


def main(src, out_dir, n):
    p = Path(src)
    if not p.exists():
        raise FileNotFoundError(src)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    im = Image.open(p).convert('RGB')
    for i in range(n):
        im2 = augment(im)
        name = out / f'calib_{i:03d}.jpg'
        im2.save(name, quality=90)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', default='.calib')
    ap.add_argument('--n', type=int, default=50)
    args = ap.parse_args()
    main(args.src, args.out, args.n)
