"""Rehearse Test 2 on the computer before a person does it.

A simulated person holds the real item under a yellow bulb and picks the version
that looks closest on the screen. Two screens are compared:

* plain: the versions are shown as they are
* room matched: the versions are tinted like white paper under the same bulb

Usage, from the repo root:
    python -m experiments.test_2_real_light.rehearsal
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from skimage.color import deltaE_ciede2000, rgb2lab

from experiments.test_1_clothes.run import ITEMS, LIGHTS, PHOTOS, add_light, load_photo
from truecolor.color import (
    FloatImage,
    linear_to_srgb,
    middle,
    shades_of_gray,
    srgb_to_linear,
)
from truecolor.versions import classic_versions

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "results" / "test_2_rehearsal.csv"

# Linear sRGB of white paper under a 2800 K bulb, scaled so the maximum is 1.
BULB_ON_PAPER = np.array([1.0, 0.418, 0.112])

# Share of the bulb's color that the person's eyes cancel out.
# 0 is a pure side-by-side match, 1 is a person who sees through the light.
ADAPTATION_LEVELS = (0.0, 0.5, 0.8, 1.0)
PAPER_MATCH_ERROR = 0.10
PICK_NOISE = 2.0
REPEATS = 20


def item_color(image: FloatImage) -> FloatImage:
    """Return the average linear color in the middle of the image."""
    return srgb_to_linear(middle(image)).reshape(-1, 3).mean(axis=0)


def difference(first: FloatImage, second: FloatImage) -> float:
    """Return Delta E 2000 between two linear colors."""
    labs = [
        rgb2lab(linear_to_srgb(np.clip(color, 0, 1))[None, None, :])
        for color in (first, second)
    ]
    return float(deltaE_ciede2000(*labs)[0, 0])


def pick(
    seen_item: FloatImage, shown: list[FloatImage], rng: np.random.Generator
) -> int:
    """Return the index of the version that looks closest to the item."""
    errors = [difference(color, seen_item) for color in shown]
    return int(np.argmin(np.array(errors) + rng.normal(0, PICK_NOISE, len(errors))))


def run() -> pd.DataFrame:
    """Simulate both screens for every item, photo light and adaptation level."""
    rng = np.random.default_rng(2)
    items: dict[str, list[str]] = json.loads(ITEMS.read_text())
    rows: list[dict[str, str | float]] = []

    for color, paths in items.items():
        for path in paths:
            photo = load_photo(PHOTOS / path, close_up=False)
            truth = photo[..., ::-1] / 255.0
            true_color = item_color(truth)
            for light in ("yellow bulb, mild", "yellow bulb, strong"):
                bad = add_light(truth, *LIGHTS[light], rng)
                versions = classic_versions(bad[..., ::-1] / 255.0, shades_of_gray(bad))
                colors = [item_color(image) for image in versions.values()]
                errors = [difference(shown, true_color) for shown in colors]
                for adaptation in ADAPTATION_LEVELS:
                    # The eyes cancel part of the bulb's color, on the item only.
                    seen_bulb = BULB_ON_PAPER ** (1 - adaptation)
                    seen_item = true_color * seen_bulb
                    plain, matched = [], []
                    for _ in range(REPEATS):
                        plain.append(errors[pick(seen_item, colors, rng)])
                        slip = np.exp(rng.normal(0, PAPER_MATCH_ERROR, 3))
                        paper = seen_bulb * slip
                        paper = paper / paper.max()
                        tinted = [shown * paper for shown in colors]
                        matched.append(errors[pick(seen_item, tinted, rng)])
                    rows.append(
                        {
                            "color": color,
                            "item": path,
                            "light": light,
                            "adaptation": adaptation,
                            "photo": errors[0],
                            "auto_fix": errors[2],
                            "plain": float(np.mean(plain)),
                            "room_matched": float(np.mean(matched)),
                            "best_possible": min(errors),
                        }
                    )
    return pd.DataFrame(rows)


def main() -> None:
    """Run the rehearsal, save every row, and print the summary."""
    results = run()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    columns = ["photo", "auto_fix", "plain", "room_matched", "best_possible"]
    print(f"{results['item'].nunique()} items")
    print(results.groupby("adaptation")[columns].mean().round(1).to_string())
    print(results.groupby(["light", "adaptation"])[columns].mean().round(1).to_string())


if __name__ == "__main__":
    main()
