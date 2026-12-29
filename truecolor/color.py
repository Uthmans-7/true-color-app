"""Basic color helpers.

Images are float RGB arrays in the range 0 to 1 unless a name says ``bgr``.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from skimage.color import deltaE_ciede2000, lab2rgb, rgb2lab

FloatImage = NDArray[np.floating]
ByteImage = NDArray[np.uint8]

CLIPPED_LEVEL = 250


def srgb_to_linear(image: FloatImage) -> FloatImage:
    """Convert sRGB values to linear light."""
    return np.where(image <= 0.04045, image / 12.92, ((image + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(image: FloatImage) -> FloatImage:
    """Convert linear light to sRGB values."""
    curve = 1.055 * np.clip(image, 1e-9, None) ** (1 / 2.4) - 0.055
    return np.where(image <= 0.0031308, 12.92 * image, curve)


def shades_of_gray(photo_bgr: ByteImage, power: float = 6.0) -> FloatImage:
    """Remove a color cast with the classic shades-of-gray method.

    Args:
        photo_bgr: 8-bit BGR photo, as loaded by OpenCV.
        power: Minkowski norm. 1 is gray world; higher favors bright areas.

    Returns:
        Corrected float RGB image.
    """
    linear = srgb_to_linear(photo_bgr[..., ::-1] / 255.0)
    usable = photo_bgr.max(axis=2) < CLIPPED_LEVEL
    if not usable.any():
        return photo_bgr[..., ::-1] / 255.0
    light = (linear[usable] ** power).mean(axis=0) ** (1 / power)
    if not (light > 0).all():
        return photo_bgr[..., ::-1] / 255.0
    gains = light.mean() / light
    return linear_to_srgb(np.clip(linear * gains, 0, 1))


def shift_lab(
    image: FloatImage, yellow_blue: float, green_pink: float = 0.0
) -> FloatImage:
    """Shift toward yellow or blue, and toward pink or green.

    Positive values mean yellow and pink. Negative values mean blue and green.
    """
    lab = rgb2lab(image)
    lab[..., 1] += green_pink
    lab[..., 2] += yellow_blue
    return np.clip(lab2rgb(lab), 0, 1)


def middle(image: FloatImage, low: float = 0.36, high: float = 0.64) -> FloatImage:
    """Return the middle of the image, where the item is expected."""
    height, width = image.shape[:2]
    return image[
        int(low * height) : int(high * height),
        int(low * width) : int(high * width),
    ]


def color_error(image: FloatImage, truth: FloatImage) -> float:
    """Return the mean Delta E 2000 in the middle of two images."""
    return float(
        deltaE_ciede2000(rgb2lab(middle(image)), rgb2lab(middle(truth))).mean()
    )
