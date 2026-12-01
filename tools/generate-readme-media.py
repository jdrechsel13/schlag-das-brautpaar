#!/usr/bin/env python3
"""Generate crisp README preview GIFs and OBS-composite screenshots.

Creates:
- docs/media/preview-pptx.gif      (Pure PowerPoint view with spinning sunburst & turning logo)
- docs/media/preview-obs-live.gif  (PowerPoint + live OBS Studio HUD & scoreboard)
- docs/media/obs-safezone-overview.png (1280x720 high-res OBS + PowerPoint safe-zone proof)
"""

from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "assets" / "images"
MEDIA_OUT = ROOT / "docs" / "media"
SLIDES_DIR = ROOT / "local-exports" / "slides"

W, H = 640, 360  # Crisp 16:9 GIF resolution (fast loading on GitHub README, < 5 MB)
FPS = 12


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts") / name,
        Path(r"C:\Windows\Fonts\impact.ttf"),
        Path(r"C:\Windows\Fonts\segoeuib.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def _load_slide(num: int) -> Image.Image:
    p = SLIDES_DIR / f"slide_{num:02d}.png"
    return Image.open(p).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)


def _extract_logo_badge(slide_rgba: Image.Image) -> Image.Image:
    """Create a clean RGBA emblem+text cutout centered on the slide by overlaying emblem mask."""
    emblem = Image.open(IMG_DIR / "emblem.png").convert("RGBA")
    # Match exact PPTX emblem dimensions scaled to W x H (10000000/12192000 x 6250000/6858000)
    ew = int(round(W * (10000000 / 12192000)))
    eh = int(round(H * (6250000 / 6858000)))
    emblem_r = emblem.resize((ew, eh), Image.Resampling.LANCZOS)
    ex = (W - ew) // 2
    ey = (H - eh) // 2

    # Crop slide region and apply emblem alpha mask so text + emblem swivel together cleanly!
    region = slide_rgba.crop((ex, ey, ex + ew, ey + eh)).copy()
    region.putalpha(emblem_r.getchannel("A"))
    return region


def _render_spin_swivel_frames(
    wheel: Image.Image,
    badge: Image.Image,
    num_frames: int,
    spin_deg: float = 220.0,
    swivel_frac: float = 0.72,
) -> list[Image.Image]:
    frames: list[Image.Image] = []
    ew, eh = badge.size
    for i in range(num_frames):
        t = i / max(1, num_frames - 1)
        # Smooth ease-out sunburst rotation
        ease_rot = 1.0 - (1.0 - t) ** 2.1
        angle = -spin_deg * ease_rot
        rot = wheel.rotate(angle, resample=Image.Resampling.BILINEAR)
        cx, cy = rot.size[0] // 2, rot.size[1] // 2
        frame = rot.crop((cx - W // 2, cy - H // 2, cx + W // 2, cy + H // 2)).convert("RGBA")

        # Horizontal Swivel turn: width = |sin(2.5*pi*u)|, landing cleanly at 1.0
        u = min(1.0, t / swivel_frac)
        scale_x = abs(math.sin(2.5 * math.pi * u)) if u < 1.0 else 1.0
        alpha_mul = min(1.0, u / 0.25)
        cur_w = max(4, int(round(ew * scale_x)))
        sw = badge.resize((cur_w, eh), Image.Resampling.BILINEAR)
        if alpha_mul < 0.99:
            a = sw.getchannel("A").point(lambda v: int(v * alpha_mul))
            sw.putalpha(a)
        px = (W - cur_w) // 2
        py = (H - eh) // 2
        frame.alpha_composite(sw, (px, py))
        frames.append(frame.convert("RGB"))
    return frames


def _crossfade(a: Image.Image, b: Image.Image, steps: int = 6) -> list[Image.Image]:
    a_rgb, b_rgb = a.convert("RGB"), b.convert("RGB")
    return [Image.blend(a_rgb, b_rgb, (i + 1) / (steps + 1)) for i in range(steps)]


def _obs_overlay_layer(score_left: int, score_right: int, canvas_w: int, canvas_h: int) -> Image.Image:
    """Compose the exact unified bottom-corner OBS 'Quiz' HUD from obs/Schlag-das.json."""
    sx = canvas_w / 1920.0
    sy = canvas_h / 1080.0
    layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

    def place(fname: str, x1080: float, y1080: float, scale_x: float, scale_y: float) -> None:
        im = Image.open(IMG_DIR / fname).convert("RGBA")
        nw = max(1, int(round(im.width * scale_x * sx)))
        nh = max(1, int(round(im.height * scale_y * sy)))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        layer.alpha_composite(im, (int(round(x1080 * sx)), int(round(y1080 * sy))))

    # Bottom-Left unified Team Publikum unit (x=28..288, y=668..1052)
    place("Gäste Icon.png", 28, 668, 0.50, 0.50)
    place("QuizTeamA.png", 28, 914, 0.50, 0.50)

    # Bottom-Right unified Team Brautpaar unit (x=1632..1892, y=668..1052)
    portrait = Image.open(IMG_DIR / "portrait-placeholder.png").convert("RGBA")
    pw, ph = int(round(244 * sx)), int(round(196 * sy))
    target_ratio = pw / max(1, ph)
    src_ratio = portrait.width / max(1, portrait.height)
    if src_ratio > target_ratio:
        new_w = int(portrait.height * target_ratio)
        left = (portrait.width - new_w) // 2
        portrait = portrait.crop((left, 0, left + new_w, portrait.height))
    else:
        new_h = int(portrait.width / target_ratio)
        top = (portrait.height - new_h) // 2
        portrait = portrait.crop((0, top, portrait.width, top + new_h))
    portrait = portrait.resize((pw, ph), Image.Resampling.LANCZOS)
    layer.alpha_composite(portrait, (int(round(1640 * sx)), int(round(676 * sy))))
    place("BrautpaarRahmenEckig.png", 1632, 668, 0.50, 0.50)
    place("QuizTeamB.png", 1632, 914, 0.50, 0.50)

    # Crisp 82px white bold scores centered dead-on inside the docked score panels (y=914..1052 -> center 980)
    draw = ImageDraw.Draw(layer)
    f_score = _font("segoeuib.ttf", int(round(82 * sy)))
    for val, cx_1080, cy_1080 in [(score_left, 158, 980), (score_right, 1762, 980)]:
        txt = str(val)
        bbox = draw.textbbox((0, 0), txt, font=f_score)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = int(round(cx_1080 * sx)) - tw // 2 - bbox[0]
        ty = int(round(cy_1080 * sy)) - th // 2 - bbox[1]
        draw.text((tx + 2, ty + 2), txt, font=f_score, fill=(0, 0, 0, 150))
        draw.text((tx, ty), txt, font=f_score, fill=(255, 255, 255, 255))

    return layer


def _render_obs_spielstand(score_left: int, score_right: int, canvas_w: int, canvas_h: int) -> Image.Image:
    """Render the OBS 'Spielstand' scene (Logo background + Global Scoreboard)."""
    base = _load_slide(1).resize((canvas_w, canvas_h), Image.Resampling.LANCZOS)
    overlay = _obs_overlay_layer(score_left, score_right, canvas_w, canvas_h)
    base.alpha_composite(overlay)
    draw = ImageDraw.Draw(base)
    sy = canvas_h / 1080.0
    f_title = _font("impact.ttf", int(round(86 * sy)))
    txt = "SPIELSTAND"
    bbox = draw.textbbox((0, 0), txt, font=f_title)
    tw = bbox[2] - bbox[0]
    tx = (canvas_w - tw) // 2
    ty = int(round(48 * sy))
    draw.text((tx + 3, ty + 3), txt, font=f_title, fill=(0, 0, 0, 170))
    draw.text((tx, ty), txt, font=f_title, fill=(255, 196, 0, 255))
    return base.convert("RGB")


def _hide_green_reveal(slide_img: Image.Image) -> Image.Image:
    """Mask out the lower green reveal card on slide 11 to simulate 'before click'."""
    out = slide_img.copy()
    bg = Image.open(IMG_DIR / "bg-stage.png").convert("RGBA").resize(out.size, Image.Resampling.LANCZOS)
    # Green answer card starts at y = 5440000 / 6858000 = 0.793 of height
    y0 = int(out.height * 0.782)
    y1 = int(out.height * 0.965)
    patch = bg.crop((0, y0, out.width, y1))
    out.paste(patch, (0, y0))
    return out


def _encode_gif(frames: list[Image.Image], out_path: Path, fps: int = FPS) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg required to build palette-optimized GIFs")
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        for idx, fr in enumerate(frames):
            fr.save(tdir / f"f_{idx:04d}.png")
        pal = tdir / "palette.png"
        subprocess.run(
            [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-framerate", str(fps), "-i", str(tdir / "f_%04d.png"),
                "-vf", "palettegen=max_colors=128:stats_mode=diff",
                str(pal),
            ],
            check=True,
        )
        subprocess.run(
            [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-framerate", str(fps), "-i", str(tdir / "f_%04d.png"),
                "-i", str(pal),
                "-lavfi", "paletteuse=dither=bayer:bayer_scale=3",
                str(out_path),
            ],
            check=True,
        )


def main() -> None:
    MEDIA_OUT.mkdir(parents=True, exist_ok=True)

    # Load rotatable sunburst wheel sized to match PPTX proportions at W x H
    wheel_px = int(round(W * (15200000 / 12192000)))
    wheel = Image.open(IMG_DIR / "sunburst-wheel.png").convert("RGBA").resize((wheel_px, wheel_px), Image.Resampling.LANCZOS)

    s1 = _load_slide(1)   # Show Intro
    s3 = _load_slide(3)   # Spiel 1: Gruppen erkennen
    s4 = _load_slide(4)   # Spiel 1 Regeln
    s5 = _load_slide(5)   # Spiel 1 Runde 1/4
    s11 = _load_slide(11) # Spiel 2 Bilder-Quiz (with green reveal)
    s11_pre = _hide_green_reveal(s11)

    badge_intro = _extract_logo_badge(s1)
    badge_spiel1 = _extract_logo_badge(s3)

    # 1. Pure PowerPoint animated GIF
    pptx_frames: list[Image.Image] = []
    intro_anim = _render_spin_swivel_frames(wheel, badge_intro, num_frames=24, spin_deg=200.0, swivel_frac=0.75)
    pptx_frames.extend(intro_anim)
    pptx_frames.extend([intro_anim[-1]] * 10)

    s1_anim = _render_spin_swivel_frames(wheel, badge_spiel1, num_frames=22, spin_deg=180.0, swivel_frac=0.75)
    pptx_frames.extend(_crossfade(intro_anim[-1], s1_anim[0], 4))
    pptx_frames.extend(s1_anim)
    pptx_frames.extend([s1_anim[-1]] * 8)

    pptx_frames.extend(_crossfade(s1_anim[-1], s4, 4))
    pptx_frames.extend([s4.convert("RGB")] * 16)

    pptx_frames.extend(_crossfade(s4, s5, 4))
    pptx_frames.extend([s5.convert("RGB")] * 16)

    pptx_frames.extend(_crossfade(s5, s11_pre, 4))
    pptx_frames.extend([s11_pre.convert("RGB")] * 10)
    pptx_frames.extend(_crossfade(s11_pre, s11, 3))
    pptx_frames.extend([s11.convert("RGB")] * 18)

    _encode_gif(pptx_frames, MEDIA_OUT / "preview-pptx.gif", fps=FPS)
    print(f"Generated docs/media/preview-pptx.gif ({(MEDIA_OUT / 'preview-pptx.gif').stat().st_size / 1024:.0f} KB)")

    # 2. PowerPoint + OBS Live-View animated GIF
    def with_obs(slide_rgba: Image.Image, sl: int, sr: int) -> Image.Image:
        comp = slide_rgba.copy()
        comp.alpha_composite(_obs_overlay_layer(sl, sr, W, H))
        return comp.convert("RGB")

    obs_frames: list[Image.Image] = []
    f_rules = with_obs(s4, 0, 0)
    f_q1 = with_obs(s5, 0, 0)
    f_q1_pt = with_obs(s5, 0, 1)
    f_pic_pre = with_obs(s11_pre, 0, 1)
    f_pic_rev = with_obs(s11, 1, 1)
    f_stand = _render_obs_spielstand(1, 3, W, H)

    obs_frames.extend([f_rules] * 24)
    obs_frames.extend(_crossfade(f_rules, f_q1, 5))
    obs_frames.extend([f_q1] * 14)
    obs_frames.extend([f_q1_pt] * 16)
    obs_frames.extend(_crossfade(f_q1_pt, f_pic_pre, 5))
    obs_frames.extend([f_pic_pre] * 14)
    obs_frames.extend(_crossfade(f_pic_pre, f_pic_rev, 4))
    obs_frames.extend([f_pic_rev] * 20)
    obs_frames.extend(_crossfade(f_pic_rev, f_stand, 6))
    obs_frames.extend([f_stand] * 28)

    _encode_gif(obs_frames, MEDIA_OUT / "preview-obs-live.gif", fps=FPS)
    print(f"Generated docs/media/preview-obs-live.gif ({(MEDIA_OUT / 'preview-obs-live.gif').stat().st_size / 1024:.0f} KB)")

    # 3. High-res 1280x720 static OBS + PowerPoint Safe-Zone proof
    s5_hd = Image.open(SLIDES_DIR / "slide_05.png").convert("RGBA").resize((1280, 720), Image.Resampling.LANCZOS)
    s5_hd.alpha_composite(_obs_overlay_layer(2, 3, 1280, 720))
    s5_hd.convert("RGB").save(MEDIA_OUT / "obs-safezone-overview.png", optimize=True)
    print("Generated docs/media/obs-safezone-overview.png")


if __name__ == "__main__":
    main()
