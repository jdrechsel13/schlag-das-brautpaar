#!/usr/bin/env python3
"""Generate crisp 1920x1080 modernized broadcast sunburst backgrounds for PowerPoint."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "assets" / "images"
W, H = 1920, 1080


def _sunburst(
    c_dark: tuple[int, int, int],
    c_light: tuple[int, int, int],
    c_glow: tuple[int, int, int],
    glow_strength: float,
    vignette_strength: float,
    num_rays: int = 16,
    center_y_ratio: float = 0.48,
    accent_bar: bool = False,
) -> Image.Image:
    # 2x supersampling for silky anti-aliased ray edges
    sw, sh = W * 2, H * 2
    x = np.linspace(-1.0, 1.0, sw, dtype=np.float32) * (W / H)
    y = np.linspace(-center_y_ratio * 2, (1.0 - center_y_ratio) * 2, sh, dtype=np.float32)
    xx, yy = np.meshgrid(x, y)

    angle = np.arctan2(yy, xx)
    radius = np.sqrt(xx * xx + yy * yy)

    # Smooth anti-aliased alternating rays
    sector = (angle / (2.0 * np.pi) * num_rays) % 1.0
    # Smooth step at 0.0 and 0.5 transitions
    edge = np.clip(0.008 / np.maximum(radius, 0.08), 0.004, 0.06)
    ray_mask = (
        0.5
        + 0.5 * np.tanh((sector - 0.5) / edge)
        - 0.5 * np.tanh((sector - 1.0) / edge)
        + 0.5 * np.tanh((sector - 0.0) / edge)
        - 0.5
    )
    # Clean crisp wave for rays
    wave = np.sin(angle * num_rays)
    sharpness = np.clip(28.0 * np.maximum(radius, 0.12), 4.0, 45.0)
    ray = 0.5 + 0.5 * np.tanh(wave * sharpness)

    cd = np.array(c_dark, dtype=np.float32).reshape(1, 1, 3)
    cl = np.array(c_light, dtype=np.float32).reshape(1, 1, 3)
    cg = np.array(c_glow, dtype=np.float32).reshape(1, 1, 3)

    img = cd * (1.0 - ray[:, :, None]) + cl * ray[:, :, None]

    # Radial studio spotlight glow in center
    glow = np.exp(-((radius / 0.85) ** 2)) * glow_strength
    img = img * (1.0 - glow[:, :, None] * 0.45) + cg * glow[:, :, None]

    # Subtle studio vignette around outer corners
    vig = np.clip((radius - 0.55) / 1.55, 0.0, 1.0) ** 1.7 * vignette_strength
    img = img * (1.0 - vig[:, :, None])

    if accent_bar:
        # Subtle broadcast top golden hairline + bottom subtle dark bar
        bar_h = 10  # 5px at 1080p
        img[:bar_h, :, 0] = 255.0
        img[:bar_h, :, 1] = 196.0
        img[:bar_h, :, 2] = 0.0
        img[-bar_h:, :, 0] = 255.0
        img[-bar_h:, :, 1] = 196.0
        img[-bar_h:, :, 2] = 0.0

    arr = np.clip(img, 0, 255).astype(np.uint8)
    pil = Image.fromarray(arr, mode="RGB").resize((W, H), Image.Resampling.LANCZOS)
    return pil


def _sunburst_wheel(
    c_dark: tuple[int, int, int],
    c_light: tuple[int, int, int],
    c_glow: tuple[int, int, int],
    glow_strength: float,
    vignette_strength: float,
    num_rays: int = 16,
    size: int = 2160,
) -> Image.Image:
    """Generate a square, rotationally symmetric sunburst wheel for smooth PowerPoint spin.

    Because the center spotlight glow and outer vignette are radially symmetric,
    rotating this image inside PowerPoint keeps studio lighting physically natural
    while the 16 rays sweep smoothly behind the emblem!
    """
    ss = size * 2
    coords = np.linspace(-1.0, 1.0, ss, dtype=np.float32)
    xx, yy = np.meshgrid(coords, coords)
    angle = np.arctan2(yy, xx)
    radius = np.sqrt(xx * xx + yy * yy)

    wave = np.sin(angle * num_rays)
    sharpness = np.clip(32.0 * np.maximum(radius, 0.08), 4.0, 48.0)
    ray = 0.5 + 0.5 * np.tanh(wave * sharpness)

    cd = np.array(c_dark, dtype=np.float32).reshape(1, 1, 3)
    cl = np.array(c_light, dtype=np.float32).reshape(1, 1, 3)
    cg = np.array(c_glow, dtype=np.float32).reshape(1, 1, 3)

    img = cd * (1.0 - ray[:, :, None]) + cl * ray[:, :, None]

    # Radially symmetric center studio spotlight
    glow = np.exp(-((radius / 0.48) ** 2)) * glow_strength
    img = img * (1.0 - glow[:, :, None] * 0.42) + cg * glow[:, :, None]

    # Radially symmetric studio vignette toward edges (covers full 16:9 diagonal)
    vig = np.clip((radius - 0.34) / 0.72, 0.0, 1.0) ** 1.65 * vignette_strength
    img = img * (1.0 - vig[:, :, None])

    arr = np.clip(img, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB").resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Classic modernized grey studio sunburst (static layout backdrop, centered at 0.50)
    sunburst = _sunburst(
        c_dark=(56, 62, 74),
        c_light=(108, 116, 130),
        c_glow=(188, 196, 210),
        glow_strength=0.45,
        vignette_strength=0.62,
        num_rays=16,
        center_y_ratio=0.50,
        accent_bar=False,
    )
    sunburst.save(IMG_DIR / "bg-sunburst.png", optimize=True)
    print("Generated assets/images/bg-sunburst.png")

    # 2. High-contrast dark studio stage (Rules, Questions, Quiz Reveal, Photo Quiz — no top/bottom stripes)
    stage = _sunburst(
        c_dark=(22, 26, 35),
        c_light=(32, 38, 50),
        c_glow=(58, 68, 86),
        glow_strength=0.35,
        vignette_strength=0.50,
        num_rays=16,
        center_y_ratio=0.50,
        accent_bar=False,
    )
    stage.save(IMG_DIR / "bg-stage.png", optimize=True)
    print("Generated assets/images/bg-stage.png")

    # 3. Festive warm-gold studio sunburst (no top/bottom stripes)
    finale = _sunburst(
        c_dark=(48, 50, 60),
        c_light=(96, 98, 110),
        c_glow=(255, 206, 72),
        glow_strength=0.52,
        vignette_strength=0.65,
        num_rays=16,
        center_y_ratio=0.50,
        accent_bar=False,
    )
    finale.save(IMG_DIR / "bg-finale.png", optimize=True)
    print("Generated assets/images/bg-finale.png")

    # 4. Rotatable square sunburst wheels for smooth PowerPoint spin animations
    wheel = _sunburst_wheel(
        c_dark=(52, 58, 70),
        c_light=(112, 120, 136),
        c_glow=(198, 206, 220),
        glow_strength=0.48,
        vignette_strength=0.68,
        num_rays=16,
        size=1800,
    )
    wheel.save(IMG_DIR / "sunburst-wheel.png", optimize=True)
    print("Generated assets/images/sunburst-wheel.png")

    wheel_finale = _sunburst_wheel(
        c_dark=(46, 48, 58),
        c_light=(98, 100, 114),
        c_glow=(255, 206, 72),
        glow_strength=0.56,
        vignette_strength=0.68,
        num_rays=16,
        size=1800,
    )
    wheel_finale.save(IMG_DIR / "sunburst-wheel-finale.png", optimize=True)
    print("Generated assets/images/sunburst-wheel-finale.png")


if __name__ == "__main__":
    main()
