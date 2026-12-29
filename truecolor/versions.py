"""Build the six versions the user picks from."""

from __future__ import annotations

from truecolor.color import FloatImage, shift_lab

BLUER_SHIFT = -7.0


def mixed_versions(
    original: FloatImage, classic: FloatImage, deep: FloatImage
) -> dict[str, FloatImage]:
    """Return six versions made in different ways.

    The original is always included, because an automatic fix can damage a
    photo that was already fine.
    """
    return {
        "original": original,
        "classic": classic,
        "deep": deep,
        "original_classic": 0.5 * original + 0.5 * classic,
        "classic_deep": 0.5 * classic + 0.5 * deep,
        "classic_bluer": shift_lab(classic, BLUER_SHIFT),
    }
