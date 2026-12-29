"""Wrappers around the research code in ``third_party``.

Run ``scripts/fetch_third_party.sh`` first. WB_sRGB and DeepWB are licensed
for non-commercial use only.
"""

from __future__ import annotations

import os
import pickle
import sys
import types
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import torch
from PIL import Image

from truecolor.color import ByteImage, FloatImage

ROOT = Path(__file__).resolve().parents[1]
THIRD_PARTY = ROOT / "third_party"

ALLOWED_GLOBALS = {
    ("collections", "OrderedDict"),
    ("torch._utils", "_rebuild_tensor_v2"),
    ("torch", "FloatStorage"),
}


class WeightsOnlyUnpickler(pickle.Unpickler):
    """Unpickler that allows plain model weights and nothing else."""

    def find_class(self, module: str, name: str) -> Any:
        """Return an allowed class, or refuse to load the file."""
        if (module, name) not in ALLOWED_GLOBALS:
            raise pickle.UnpicklingError(f"Blocked {module}.{name}")
        return super().find_class(module, name)


def _weights_only_pickle() -> types.ModuleType:
    """Build the pickle module that ``torch.load`` expects."""
    module = types.ModuleType("weights_only_pickle")
    module.Unpickler = WeightsOnlyUnpickler
    module.UnpicklingError = pickle.UnpicklingError
    module.load = lambda file, **kwargs: WeightsOnlyUnpickler(file, **kwargs).load()
    return module


@contextmanager
def _inside(folder: Path) -> Iterator[None]:
    """Work inside a folder, since the research code uses relative paths."""
    if not folder.is_dir():
        raise FileNotFoundError(
            f"{folder} is missing. Run scripts/fetch_third_party.sh first."
        )
    previous = Path.cwd()
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(previous)


class WbSrgb:
    """WB_sRGB (CVPR 2019)."""

    def __init__(self) -> None:
        """Load the model files."""
        with _inside(THIRD_PARTY / "WB_sRGB" / "WB_sRGB_Python"):
            from classes.WBsRGB import WBsRGB

            self._model = WBsRGB(gamut_mapping=2, upgraded=0)

    def correct(self, photo_bgr: ByteImage) -> FloatImage:
        """Return the corrected float RGB image."""
        corrected = self._model.correctImage(photo_bgr)[..., ::-1]
        return np.clip(corrected, 0, 1).astype(float)


class DeepWb:
    """Deep White-Balance Editing, auto white balance only (CVPR 2020)."""

    def __init__(self, max_size: int = 440) -> None:
        """Load the network. Photos are shrunk to ``max_size`` for it."""
        self._max_size = max_size
        with _inside(THIRD_PARTY / "Deep_White_Balance" / "PyTorch"):
            from arch.deep_wb_single_task import deepWBnet
            from utilities.deepWB import deep_wb

            self._run = deep_wb
            self._net = deepWBnet()
            # The file is in an old format that torch's own safe mode cannot
            # read, so a strict unpickler is used instead.
            weights = torch.load(
                "models/net_awb.pth",
                map_location="cpu",
                weights_only=False,
                pickle_module=_weights_only_pickle(),
            )
        self._net.load_state_dict(weights)
        self._net.eval()

    def correct(self, photo_bgr: ByteImage) -> FloatImage:
        """Return the corrected float RGB image."""
        photo = Image.fromarray(photo_bgr[..., ::-1].copy())
        corrected = self._run(
            photo, task="awb", net_awb=self._net, device="cpu", s=self._max_size
        )
        return np.clip(corrected, 0, 1).astype(float)


class CameraErrorMaker:
    """Copies how cameras get white balance wrong (MIT licensed)."""

    def __init__(self) -> None:
        """Load the color mapping data."""
        folder = THIRD_PARTY / "WB_color_augmenter" / "WBAugmenter_Python"
        with _inside(folder):
            from WBAugmenter.WBEmulator import WBEmulator

            self._emulator = WBEmulator()

    def make(self, photo_bgr: ByteImage, styles: set[str]) -> dict[str, ByteImage]:
        """Return wrongly balanced BGR photos for the requested styles."""
        photo = Image.fromarray(photo_bgr[..., ::-1].copy())
        images, names = self._emulator.generateWbsRGB(photo, 10)
        return {
            name: np.array(image)[..., ::-1].copy()
            for image, name in zip(images, names, strict=True)
            if name in styles
        }
