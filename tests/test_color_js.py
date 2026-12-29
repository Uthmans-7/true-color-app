"""Check that the app's JavaScript gives the same colors as the Python code."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from skimage.color import deltaE_ciede2000

from truecolor.color import shades_of_gray
from truecolor.versions import classic_versions

COLOR_JS = Path(__file__).resolve().parents[1] / "app" / "color.js"

SCRIPT = """
const {TrueColor: T} = require(process.argv[1]);
const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const gains = T.lightGains(input.photo);
const versions = {};
for (const name of T.VERSIONS) {
  const data = Uint8ClampedArray.from(input.photo);
  T.makeVersion(name, gains)(data, 0, data.length);
  versions[name] = Array.from(data);
}
const deltaE = input.first.map((lab, i) => T.deltaE(lab, input.second[i]));
console.log(JSON.stringify({versions, deltaE}));
"""


@pytest.fixture(scope="module")
def colors() -> dict[str, np.ndarray]:
    """Return a random photo with a yellow tint, and pairs of Lab colors."""
    rng = np.random.default_rng(4)
    photo = rng.integers(1, 250, (40, 50, 3)) * np.array([0.5, 0.8, 1.0])
    first = rng.uniform([0, -80, -80], [100, 80, 80], (200, 3))
    return {
        "photo_bgr": photo.astype(np.uint8),
        "first": first,
        "second": first + rng.normal(0, 12, first.shape),
    }


@pytest.fixture(scope="module")
def from_js(colors: dict[str, np.ndarray]) -> dict:
    """Run the app's color code in Node on the same input."""
    rgb = colors["photo_bgr"][..., ::-1].reshape(-1, 3)
    rgba = np.column_stack([rgb, np.full(len(rgb), 255)])
    payload = {
        "photo": rgba.ravel().tolist(),
        "first": colors["first"].tolist(),
        "second": colors["second"].tolist(),
    }
    done = subprocess.run(
        ["node", "-e", SCRIPT, str(COLOR_JS)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(done.stdout)


@pytest.mark.parametrize(
    "name", ["original", "halfway", "classic", "bluer", "yellower", "pinker"]
)
def test_versions_match(
    name: str, colors: dict[str, np.ndarray], from_js: dict
) -> None:
    """Every version matches Python to within one 8-bit step."""
    photo = colors["photo_bgr"]
    python = classic_versions(photo[..., ::-1] / 255.0, shades_of_gray(photo))[name]
    app = np.array(from_js["versions"][name]).reshape(-1, 4)[:, :3]
    assert np.abs(app - np.clip(python, 0, 1).reshape(-1, 3) * 255).max() <= 1.0


def test_color_difference_matches(colors: dict[str, np.ndarray], from_js: dict) -> None:
    """The color difference formula matches scikit-image."""
    expected = deltaE_ciede2000(colors["first"], colors["second"])
    np.testing.assert_allclose(from_js["deltaE"], expected, atol=1e-6)
