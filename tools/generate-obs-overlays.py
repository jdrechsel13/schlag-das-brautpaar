#!/usr/bin/env python3
"""Generate tall, high-visibility bottom-corner broadcast HUD widgets for OBS Studio.

- Width: 280 px (2x retina PNG = 560 px)
- Upper Portrait Unit (in OBS 'Game Layout', y=500..770 -> 280x270 px, 560x540 @2x):
    - Gäste Icon.png           (Publikum silhouette + single crimson 'PUBLIKUM' bar)
    - BrautpaarRahmenEckig.png (Transparent portrait window + single blue 'BRAUTPAAR' bar)
- Lower Docked Score Unit (y=770..1056 -> 280x286 px, 560x572 @2x):
    - QuizTeamA.png / QuizTeamB.png         (Full-height dark score panel for huge 228px digits)
    - 4roundsTeamA.png / 4roundsTeamB.png   (Big 168px total score + 4 horizontal R1|R2|R3|R4 columns below!)
- Studio Header Pill (for 'Spielstand' scene, 560x88 px -> 1120x176 @2x):
    - SpielstandBanner.png     (Clean broadcast header pill behind editable 'SPIELSTAND' text)
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "assets" / "images"

CRIMSON = (220, 38, 38)
ROYAL_BLUE = (37, 99, 235)
GOLD = (255, 196, 0)
CARD_BG = (18, 22, 32, 240)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for cand in [
        Path(r"C:\Windows\Fonts") / name,
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
    ]:
        if cand.exists():
            return ImageFont.truetype(str(cand), size=size)
    return ImageFont.load_default()


def _make_guests_portrait() -> Image.Image:
    """Upper portrait block for Team Publikum (560x540 @2x -> 280x270 in OBS)."""
    w, h, ss = 560, 540, 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = 8 * ss
    rad = 28 * ss
    bar_h = 92 * ss
    border = 6 * ss
    col = (*CRIMSON, 255)

    d.rounded_rectangle((pad, pad, W - pad, H), radius=rad, fill=CARD_BG, outline=col, width=border)
    d.rectangle((pad, H - rad, W - pad, H), fill=CARD_BG)
    d.rectangle((pad, H - rad, pad + border, H), fill=col)
    d.rectangle((W - pad - border, H - rad, W - pad, H), fill=col)

    white = (248, 250, 252, 255)
    soft = (203, 213, 225, 235)
    bg_cut = (18, 22, 32, 255)

    # Crisp 3-person audience silhouette
    d.ellipse((104 * ss, 148 * ss, 196 * ss, 240 * ss), fill=soft)
    d.pieslice((56 * ss, 248 * ss, 244 * ss, 440 * ss), start=180, end=360, fill=soft)

    d.ellipse((364 * ss, 148 * ss, 456 * ss, 240 * ss), fill=soft)
    d.pieslice((316 * ss, 248 * ss, 504 * ss, 440 * ss), start=180, end=360, fill=soft)

    d.ellipse((208 * ss, 94 * ss, 352 * ss, 238 * ss), fill=bg_cut)
    d.pieslice((148 * ss, 240 * ss, 412 * ss, 496 * ss), start=180, end=360, fill=bg_cut)
    d.ellipse((220 * ss, 106 * ss, 340 * ss, 226 * ss), fill=white)
    d.pieslice((160 * ss, 252 * ss, 400 * ss, 484 * ss), start=180, end=360, fill=white)

    bar_y0 = H - bar_h
    d.rectangle((pad, bar_y0, W - pad, H), fill=col)
    f = _font("segoeuib.ttf", 48 * ss)
    txt = "PUBLIKUM"
    bbox = d.textbbox((0, 0), txt, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) // 2 - bbox[0], bar_y0 + (bar_h - th) // 2 - bbox[1]), txt, font=f, fill=(255, 255, 255, 255))

    return img.resize((w, h), Image.Resampling.LANCZOS)


def _make_brautpaar_frame() -> Image.Image:
    """Upper portrait frame for Team Brautpaar (560x540 @2x -> 280x270 in OBS, transparent window)."""
    w, h, ss = 560, 540, 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = 8 * ss
    rad = 28 * ss
    bar_h = 92 * ss
    border = 10 * ss
    col = (*ROYAL_BLUE, 255)

    d.rounded_rectangle((pad, pad, W - pad, H), radius=rad, fill=(0, 0, 0, 0), outline=col, width=border)
    d.rectangle((pad, H - rad, pad + border, H), fill=col)
    d.rectangle((W - pad - border, H - rad, W - pad, H), fill=col)

    bar_y0 = H - bar_h
    d.rectangle((pad, bar_y0, W - pad, H), fill=col)
    f = _font("segoeuib.ttf", 48 * ss)
    txt = "BRAUTPAAR"
    bbox = d.textbbox((0, 0), txt, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((W - tw) // 2 - bbox[0], bar_y0 + (bar_h - th) // 2 - bbox[1]), txt, font=f, fill=(255, 255, 255, 255))

    return img.resize((w, h), Image.Resampling.LANCZOS)


def _make_score_dock(accent_rgb: tuple[int, int, int], with_4rounds: bool = False) -> Image.Image:
    """Tall lower score dock (560x572 @2x -> 280x286 in OBS).

    - Standard Quiz/Spielstand dock: full height for huge 228px back-row-readable score.
    - 4-Runden dock: generous upper total score (y=0..372 @2x -> 186 px) + 4 side-by-side
      horizontal columns (R1 | R2 | R3 | R4) along the bottom (y=372..564 @2x -> 96 px)!
    """
    w, h, ss = 560, 572, 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = 8 * ss
    rad = 28 * ss
    border = 6 * ss
    col = (*accent_rgb, 255)

    d.rounded_rectangle((pad, -rad, W - pad, H - pad), radius=rad, fill=CARD_BG, outline=col, width=border)
    d.rectangle((pad, 0, W - pad, 4 * ss), fill=col)

    if with_4rounds:
        # Horizontal divider between big total score and 4-in-a-row round strip
        # At 2x: y=372 -> in OBS 1x: 770 + 186 = 956 (96 px tall bottom row!)
        y_strip = 372 * ss
        d.line((pad + 8 * ss, y_strip, W - pad - 8 * ss, y_strip), fill=(*accent_rgb, 220), width=3 * ss)

        # 4 equal horizontal columns across inner width (pad..W-pad)
        inner_x0 = pad + 4 * ss
        inner_w = (W - pad - 4 * ss) - inner_x0
        col_w = inner_w / 4.0

        # Subtle vertical dividers between columns 1|2|3|4
        for idx in range(1, 4):
            cx = int(round(inner_x0 + idx * col_w))
            d.line((cx, y_strip + 10 * ss, cx, H - pad - 12 * ss), fill=(255, 255, 255, 65), width=2 * ss)

        # Clean centered R1..R4 column labels at the top of each column
        f_tag = _font("segoeuib.ttf", 24 * ss)
        tag_col = (148, 163, 184, 225)
        for idx in range(4):
            lbl = f"R{idx + 1}"
            cx = inner_x0 + (idx + 0.5) * col_w
            bbox = d.textbbox((0, 0), lbl, font=f_tag)
            tw = bbox[2] - bbox[0]
            d.text((cx - tw / 2 - bbox[0], y_strip + 12 * ss - bbox[1]), lbl, font=f_tag, fill=tag_col)

    return img.resize((w, h), Image.Resampling.LANCZOS)


def _make_spielstand_banner() -> Image.Image:
    """Clean dark broadcast studio pill for 'SPIELSTAND' header (1120x176 @2x -> 560x88 in OBS)."""
    w, h, ss = 1120, 176, 2
    W, H = w * ss, h * ss
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = 12 * ss
    rad = (H - 2 * pad) // 2
    # Deep studio slate pill with clean gold border
    d.rounded_rectangle(
        (pad, pad, W - pad, H - pad),
        radius=rad,
        fill=(15, 20, 32, 236),
        outline=(*GOLD, 245),
        width=5 * ss,
    )
    # Subtle inner top glass highlight
    d.rounded_rectangle(
        (pad + 10 * ss, pad + 8 * ss, W - pad - 10 * ss, H // 2),
        radius=rad // 2,
        fill=(255, 255, 255, 16),
    )

    return img.resize((w, h), Image.Resampling.LANCZOS)


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    _make_guests_portrait().save(IMG_DIR / "Gäste Icon.png", optimize=True)
    _make_brautpaar_frame().save(IMG_DIR / "BrautpaarRahmenEckig.png", optimize=True)
    _make_score_dock(CRIMSON, with_4rounds=False).save(IMG_DIR / "QuizTeamA.png", optimize=True)
    _make_score_dock(ROYAL_BLUE, with_4rounds=False).save(IMG_DIR / "QuizTeamB.png", optimize=True)
    _make_score_dock(CRIMSON, with_4rounds=True).save(IMG_DIR / "4roundsTeamA.png", optimize=True)
    _make_score_dock(ROYAL_BLUE, with_4rounds=True).save(IMG_DIR / "4roundsTeamB.png", optimize=True)
    _make_spielstand_banner().save(IMG_DIR / "SpielstandBanner.png", optimize=True)
    print("Generated OBS HUD graphics (tall 280x556 widgets, 4-in-a-row R1|R2|R3|R4, SpielstandBanner)!")


if __name__ == "__main__":
    main()
