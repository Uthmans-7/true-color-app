"""Test 1: compare color fixes on clothes photos under simulated bad light.

Usage, from the repo root:
    ./scripts/fetch_third_party.sh
    python -m experiments.test_1_clothes.run
"""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from truecolor.color import (
    ByteImage,
    FloatImage,
    color_error,
    linear_to_srgb,
    shades_of_gray,
    srgb_to_linear,
)
from truecolor.research_models import CameraErrorMaker, DeepWb, WbSrgb
from truecolor.versions import mixed_versions

ROOT = Path(__file__).resolve().parents[2]
PHOTOS = ROOT / "data" / "clothes"
ITEMS = Path(__file__).with_name("items.json")
OUTPUT = ROOT / "results" / "test_1.csv"

PHOTO_SIZE = (352, 432)
NORMAL_LIGHT = "normal light"
LUMINANCE = np.array([0.2126, 0.7152, 0.0722])

# Red, green and blue strength of each light, then overall brightness.
LIGHTS: dict[str, tuple[tuple[float, float, float], float]] = {
    "yellow bulb, strong": ((1.55, 1.0, 0.42), 0.85),
    "yellow bulb, mild": ((1.25, 1.0, 0.68), 0.95),
    "greenish tube light": ((0.92, 1.12, 0.80), 0.95),
    "cool white LED": ((0.85, 1.0, 1.28), 1.0),
    NORMAL_LIGHT: ((1.0, 1.0, 1.0), 1.0),
}
CAMERA_STYLES = {"_T_CS", "_F_CS", "_S_CS"}

SENSOR_NOISE = 0.008
JPEG_QUALITY = 88
PICK_NOISE = 3.0
PICK_REPEATS = 50


def add_light(
    photo: FloatImage,
    strength: tuple[float, float, float],
    brightness: float,
    rng: np.random.Generator,
) -> ByteImage:
    """Return the photo as if taken under the given light, as 8-bit BGR."""
    gains = np.array(strength)
    gains = gains / (gains @ LUMINANCE)
    lit = linear_to_srgb(np.clip(srgb_to_linear(photo) * gains * brightness, 0, 1))
    lit = np.clip(lit + rng.normal(0, SENSOR_NOISE, lit.shape), 0, 1)
    encoded_ok, encoded = cv2.imencode(
        ".jpg",
        (lit[..., ::-1] * 255).astype(np.uint8),
        [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY],
    )
    if not encoded_ok:
        raise RuntimeError("Could not encode the test photo as JPEG")
    return cv2.imdecode(encoded, cv2.IMREAD_COLOR)


def load_photo(path: Path, close_up: bool) -> ByteImage:
    """Load a photo, crop it for close-ups, and resize it."""
    photo = cv2.imread(str(path))
    if photo is None:
        raise FileNotFoundError(
            f"Cannot read {path}. Run scripts/fetch_third_party.sh first."
        )
    if close_up:
        height, width = photo.shape[:2]
        photo = photo[
            int(0.3 * height) : int(0.7 * height),
            int(0.3 * width) : int(0.7 * width),
        ]
    return cv2.resize(photo, PHOTO_SIZE, interpolation=cv2.INTER_AREA)


def simulated_pick(errors: np.ndarray, rng: np.random.Generator) -> float:
    """Return the average error for a user who sometimes picks wrong."""
    picks = [
        errors[np.argmin(errors + rng.normal(0, PICK_NOISE, errors.size))]
        for _ in range(PICK_REPEATS)
    ]
    return float(np.mean(picks))


def run() -> pd.DataFrame:
    """Run every item, framing and light, and return one row per test."""
    light_rng = np.random.default_rng(1)
    pick_rng = np.random.default_rng(5)
    wb_srgb, deep_wb, camera = WbSrgb(), DeepWb(), CameraErrorMaker()
    items: dict[str, list[str]] = json.loads(ITEMS.read_text())
    rows: list[dict[str, str | float]] = []

    for framing in ("whole item", "close-up"):
        for color, paths in items.items():
            for path in paths:
                photo = load_photo(PHOTOS / path, close_up=framing == "close-up")
                truth = photo[..., ::-1] / 255.0
                cases = {
                    name: add_light(truth, strength, brightness, light_rng)
                    for name, (strength, brightness) in LIGHTS.items()
                }
                cases |= camera.make(photo, CAMERA_STYLES)

                for light, bad in cases.items():
                    original = bad[..., ::-1] / 255.0
                    classic = shades_of_gray(bad)
                    deep = deep_wb.correct(bad)
                    versions = mixed_versions(original, classic, deep)
                    errors = np.array(
                        [color_error(image, truth) for image in versions.values()]
                    )
                    rows.append(
                        {
                            "framing": framing,
                            "color": color,
                            "item": path,
                            "light": light,
                            "photo": color_error(original, truth),
                            "wb_srgb": color_error(wb_srgb.correct(bad), truth),
                            "deep_wb": color_error(deep, truth),
                            "classic": color_error(classic, truth),
                            "six_best": float(errors.min()),
                            "six_user": simulated_pick(errors, pick_rng),
                        }
                    )
    return pd.DataFrame(rows)


def main() -> None:
    """Run the test, save every result, and print the summary."""
    results = run()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(OUTPUT, index=False)
    methods = ["photo", "wb_srgb", "deep_wb", "classic", "six_user", "six_best"]
    bad = results[results["light"] != NORMAL_LIGHT]
    print(f"{len(bad)} bad-light tests, {len(results) - len(bad)} in normal light")
    print(bad.groupby("framing")[methods].mean().round(1).to_string())


if __name__ == "__main__":
    main()
