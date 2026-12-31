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
ITEM_DISTANCE = 10.0
MIN_REST = 0.08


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


def light_gains(photo: FloatImage) -> NDArray[np.floating]:
    """Return the red, green and blue correction that the app uses.

    The light is estimated with and without the item in the middle, and the smaller
    correction wins. Overexposed pixels count. ``shades_of_gray`` is the older method,
    kept so that Test 1 gives the same results.
    """
    lab = rgb2lab(photo)
    height, width = photo.shape[:2]
    item = np.sort(
        lab[
            int(np.ceil(0.36 * height)) : int(np.ceil(0.64 * height)),
            int(np.ceil(0.36 * width)) : int(np.ceil(0.64 * width)),
        ].reshape(-1, 3),
        axis=0,
    )
    item = item[len(item) // 2]
    difference = np.abs(lab - item)
    distance = np.hypot(difference[..., 1], difference[..., 2])
    rest = distance + 0.35 * difference[..., 0] > ITEM_DISTANCE
    if rest.mean() < MIN_REST:
        return np.ones(3)
    powers = srgb_to_linear(photo) ** 6
    options = []
    for pixels in (powers.reshape(-1, 3), powers[rest]):
        light = pixels.sum(axis=0) ** (1 / 6)
        options.append(light.mean() / light if (light > 0).all() else np.ones(3))
    return min(options, key=lambda gains: np.log(gains.max() / gains.min()))


def apply_gains(photo: FloatImage, gains: NDArray[np.floating]) -> FloatImage:
    """Multiply each channel in linear light."""
    return linear_to_srgb(np.clip(srgb_to_linear(photo) * gains, 0, 1))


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
