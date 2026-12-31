"""Test 3: does the app keep good colors, also on a white background?

Compares the first fix with the one in the app now, on photos that Test 1 did not use.

Usage, from the repo root:
    ./scripts/fetch_third_party.sh
    python -m experiments.test_3_white_background.run
"""

from __future__ import annotations

import json
import random
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from skimage.color import deltaE_ciede2000, rgb2lab

from experiments.test_1_clothes.run import (
    ITEMS,
    LIGHTS,
    NORMAL_LIGHT,
    PHOTOS,
    ROOT,
    add_light,
    load_photo,
)
from truecolor.color import (
    ByteImage,
    apply_gains,
    color_error,
    light_gains,
    shades_of_gray,
)

OUTPUT = ROOT / "results" / "test_3.csv"
PHOTO_COUNT = 300
MIN_FILE_BYTES = 5000
CLOSE_UP_SHARE = 0.3
DAMAGE = 5.0
SMALL = 48


def is_close_up(photo: ByteImage) -> bool:
    """Return whether the app would keep the original, as in backgroundShare."""
    small = cv2.resize(photo, (SMALL, SMALL), interpolation=cv2.INTER_AREA)
    lab = rgb2lab(small[..., ::-1] / 255.0)
    low, high, edge = int(np.ceil(SMALL * 0.36)), int(np.ceil(SMALL * 0.64)), SMALL // 8
    item = np.median(lab[low:high, low:high].reshape(-1, 3), axis=0)
    border = np.ones((SMALL, SMALL), dtype=bool)
    border[edge:-edge, edge:-edge] = False
    pixels = lab[border]
    far = deltaE_ciede2000(pixels, np.broadcast_to(item, pixels.shape)) > 12
    return bool(far.mean() < CLOSE_UP_SHARE)


def on_white(photo: ByteImage) -> ByteImage | None:
    """Replace the background with white, or return None if no item was found."""
    height, width = photo.shape[:2]
    mask = np.zeros((height, width), np.uint8)
    frame = (
        int(0.06 * width),
        int(0.06 * height),
        int(0.88 * width),
        int(0.88 * height),
    )
    models = np.zeros((1, 65)), np.zeros((1, 65))
    try:
        cv2.grabCut(photo, mask, frame, *models, 4, cv2.GC_INIT_WITH_RECT)
    except cv2.error:
        return None
    item = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.float32)
    if not 0.12 < item.mean() < 0.85:
        return None
    item = cv2.GaussianBlur(item, (5, 5), 0)[..., None]
    return (photo * item + 255 * (1 - item)).astype(np.uint8)


def check(path: str) -> list[dict[str, str | float]]:
    """Return one row per scene and light for one photo."""
    cv2.setNumThreads(1)
    rng = np.random.default_rng([3, sum(map(ord, path))])
    photo = load_photo(PHOTOS / path, close_up=False)
    scenes = {
        "own background": photo,
        "white background": on_white(photo),
        "close-up": load_photo(PHOTOS / path, close_up=True),
    }
    rows: list[dict[str, str | float]] = []
    for scene, image in scenes.items():
        if image is None:
            continue
        truth = image[..., ::-1] / 255.0
        for light, (strength, brightness) in LIGHTS.items():
            taken = add_light(truth, strength, brightness, rng)
            original = taken[..., ::-1] / 255.0
            before = after = original
            if not is_close_up(taken):
                before = shades_of_gray(taken)
                after = apply_gains(original, light_gains(original))
            rows.append(
                {
                    "scene": scene,
                    "light": "good" if light == NORMAL_LIGHT else "bad",
                    "item": path,
                    "photo": color_error(original, truth),
                    "before": color_error(before, truth),
                    "after": color_error(after, truth),
                }
            )
    return rows


def unused_photos() -> list[str]:
    """Return a fixed random choice of photos that Test 1 did not use."""
    used = {p for paths in json.loads(Path(ITEMS).read_text()).values() for p in paths}
    photos = sorted(
        str(p.relative_to(PHOTOS))
        for p in PHOTOS.rglob("*.jpg")
        if p.stat().st_size > MIN_FILE_BYTES
    )
    unused = [p for p in photos if p not in used]
    random.Random(7).shuffle(unused)
    return unused[:PHOTO_COUNT]


def main() -> None:
    """Run the test, save every result, and print the summary."""
    with Pool() as pool:
        rows = [row for part in pool.map(check, unused_photos()) for row in part]
    results = pd.DataFrame(rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    groups = [results["light"], results["scene"]]
    print(results.groupby(groups)[["photo", "before", "after"]].mean().round(1))
    damaged = pd.DataFrame(
        {
            name: (results[name] - results["photo"] > DAMAGE).groupby(groups).mean()
            for name in ("before", "after")
        }
    )
    print("Percent made clearly worse")
    print((100 * damaged).round(1))


if __name__ == "__main__":
    main()
