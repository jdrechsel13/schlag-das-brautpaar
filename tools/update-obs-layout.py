#!/usr/bin/env python3
"""Update obs/Schlag-das.json with huge back-row-readable scores, horizontal 4-Runden
strip (R1|R2|R3|R4 side-by-side), clean broadcast SPIELSTAND banner, and OBS 30+ relative coords."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OBS_PATH = ROOT / "obs" / "Schlag-das.json"

WHITE = 0xFFFFFFFF
GOLD = 0xFF00C4FF  # #FFC400 in OBS ABGR
BLACK = 0xFF000000

# Broadcast target output loudness (LUFS) for OBS audio sources:
# - SFX sit gently at -22.0 LUFS (+2 dB over music: crisp & clear, never startling on a PA!)
# - Background music beds sit at -24.0 LUFS (audible & energizing, easy to speak over)
AUDIO_TARGET_LUFS: dict[str, float] = {
    "Sound success source": -22.0,
    "Sound failure source": -22.0,
    "Buzzer": -22.0,
    "Countdown 5s": -22.0,
    "Spielstand Sound": -22.0,
    "Musik Action": -24.0,
    "Musik Konzentration": -24.0,
    "Musik Show & Pause": -24.0,
}


def _measure_lufs(audio_path: Path) -> float | None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not audio_path.exists():
        return None
    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(audio_path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    m = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", proc.stderr)
    return float(m.group(1)) if m else None


def _balance_audio_volumes(data: dict) -> None:
    """Calibrate OBS linear volume sliders using real EBU R128 loudness measurements."""
    for src in data.get("sources", []):
        if src.get("id") != "ffmpeg_source":
            continue
        name = src.get("name", "")
        target = AUDIO_TARGET_LUFS.get(name)
        if target is None:
            continue
        raw_file = src.get("settings", {}).get("local_file", "")
        if not raw_file:
            continue
        fp = Path(raw_file) if Path(raw_file).is_absolute() else (ROOT / raw_file)
        lufs = _measure_lufs(fp)
        if lufs is None:
            continue
        gain_db = target - lufs
        vol = max(0.05, min(1.0, 10.0 ** (gain_db / 20.0)))
        src["volume"] = round(vol, 4)
        print(f"  Audio-Pegel [{name:22s}]: Datei {lufs:5.1f} LUFS -> Ziel {target:5.1f} LUFS (OBS vol={src['volume']:.3f})")


def _set_text_style(
    src: dict,
    size: int,
    color: int = WHITE,
    face: str = "Segoe UI",
    bold: bool = True,
    outline: bool = True,
    outline_size: int = 3,
    text: str | None = None,
) -> None:
    s = src.setdefault("settings", {})
    if text is not None:
        s["text"] = text
    s["font"] = {
        "face": face,
        "flags": 1 if bold else 0,
        "size": size,
        "style": "Bold" if bold else "Regular",
    }
    s["color"] = color
    s["align"] = "center"
    s["valign"] = "center"
    s["bk_opacity"] = 0
    s["outline"] = outline
    s["outline_size"] = outline_size if outline else 0
    s["outline_color"] = BLACK
    s["antialiasing"] = True


def _place(
    item: dict,
    x: float,
    y: float,
    sx: float = 1.0,
    sy: float = 1.0,
    align: int = 5,  # 5 = Top-Left, 0 = Center
    bounds_type: int = 0,
    bx: float = 0.0,
    by: float = 0.0,
    bounds_crop: bool = False,
) -> None:
    item["scale_ref"] = {"x": 1920, "y": 1080}
    item["pos"] = {"x": float(x), "y": float(y)}
    item["pos_rel"] = {"x": (float(x) - 960.0) / 540.0, "y": (float(y) - 540.0) / 540.0}
    item["scale"] = {"x": float(sx), "y": float(sy)}
    item["scale_rel"] = {"x": float(sx), "y": float(sy)}
    item["align"] = align
    item["bounds_type"] = bounds_type
    item["bounds"] = {"x": float(bx), "y": float(by)}
    item["bounds_rel"] = {"x": float(bx) / 540.0, "y": float(by) / 540.0}
    item["bounds_align"] = 0
    item["bounds_crop"] = bounds_crop


def _rename_scene(data: dict, old_name: str, new_name: str) -> None:
    for s in data.get("sources", []):
        if s.get("name") == old_name:
            s["name"] = new_name
        if s.get("id") == "scene":
            for it in s.get("settings", {}).get("items", []):
                if it.get("name") == old_name:
                    it["name"] = new_name
    for key in ("scene_order",):
        for entry in data.get(key, []):
            if entry.get("name") == old_name:
                entry["name"] = new_name
    for key in ("current_scene", "current_program_scene"):
        if data.get(key) == old_name:
            data[key] = new_name


def _ensure_spielstand_banner(data: dict, by_name: dict) -> None:
    """Ensure the clean dark-gold broadcast pill exists behind 'Spielstand Text' in scene 'Spielstand'."""
    banner_name = "Spielstand Banner"
    banner_src = by_name.get(banner_name)
    if banner_src is None:
        banner_uuid = str(uuid.uuid4())
        banner_src = {
            "prev_ver": 503316480,
            "name": banner_name,
            "uuid": banner_uuid,
            "id": "image_source",
            "versioned_id": "image_source",
            "settings": {"file": "assets/images/SpielstandBanner.png"},
            "mixers": 0,
            "sync": 0,
            "flags": 0,
            "volume": 1.0,
            "balance": 0.5,
            "enabled": True,
            "muted": False,
            "push-to-mute": False,
            "push-to-mute-delay": 0,
            "push-to-talk": False,
            "push-to-talk-delay": 0,
            "hotkeys": {},
            "deinterlace_mode": 0,
            "deinterlace_field_order": 0,
            "monitoring_type": 0,
            "private_settings": {},
        }
        data["sources"].append(banner_src)
        by_name[banner_name] = banner_src
    else:
        banner_src.setdefault("settings", {})["file"] = "assets/images/SpielstandBanner.png"

    sc = by_name.get("Spielstand")
    if sc is None:
        return
    items = sc.setdefault("settings", {}).setdefault("items", [])
    existing = next((it for it in items if it.get("name") == banner_name), None)
    if existing is None:
        next_id = max((int(it.get("id", 0)) for it in items), default=0) + 1
        sc["settings"]["id_counter"] = max(int(sc["settings"].get("id_counter", 0)), next_id)
        existing = {
            "name": banner_name,
            "source_uuid": banner_src["uuid"],
            "visible": True,
            "locked": False,
            "rot": 0.0,
            "crop_left": 0,
            "crop_top": 0,
            "crop_right": 0,
            "crop_bottom": 0,
            "blend_method": "default",
            "blend_type": "normal",
            "show_transition": {"duration": 0},
            "hide_transition": {"duration": 0},
            "private_settings": {},
            "id": next_id,
            "group_item_backup": False,
        }
        # Insert directly BEFORE 'Spielstand Text' so the pill sits cleanly behind the text
        txt_idx = next((i for i, it in enumerate(items) if it.get("name") == "Spielstand Text"), len(items))
        items.insert(txt_idx, existing)
    _place(existing, 960, 68, 0.50, 0.50, align=0)


def main() -> None:
    data = json.loads(OBS_PATH.read_text(encoding="utf-8"))

    _rename_scene(data, "BEAN BAG", "4 Runden")

    by_name = {s["name"]: s for s in data.get("sources", [])}

    # 0. Remove obsolete broken filters on image sources
    for name in ("Team A Bild", "Team B Bild", "Schlag das … Logo"):
        if name in by_name and "filters" in by_name[name]:
            by_name[name]["filters"] = []

    # 1. Huge, unmistakable TV broadcast typography (box size unchanged!)
    for name in ("Counter Team A", "Counter Team B", "Counter Team A Global", "Counter Team B Global"):
        if name in by_name:
            _set_text_style(by_name[name], size=228, color=WHITE, face="Segoe UI", bold=True, outline=False)
    for name in ("CtrAR", "CtrBR"):
        if name in by_name:
            _set_text_style(by_name[name], size=168, color=WHITE, face="Segoe UI", bold=True, outline=False)
    for i in range(1, 5):
        for prefix in ("CtrAR", "CtrBR"):
            name = f"{prefix}{i}"
            if name in by_name:
                _set_text_style(by_name[name], size=54, color=WHITE, face="Segoe UI", bold=True, outline=False)
    if "Runde" in by_name:
        _set_text_style(by_name["Runde"], size=44, color=GOLD, face="Segoe UI", bold=True, outline=True, outline_size=3, text="Runde 1")
    if "Spielstand Text" in by_name:
        _set_text_style(
            by_name["Spielstand Text"],
            size=58,
            color=WHITE,
            face="Segoe UI",
            bold=True,
            outline=False,
            text="S P I E L S T A N D",
        )

    _ensure_spielstand_banner(data, by_name)

    # Tall unified widget geometry (1920x1080):
    #   Left card:  x = 24..304    (w = 280), center_x = 164
    #   Right card: x = 1616..1896 (w = 280), center_x = 1756
    #   Portrait (Game Layout): y = 500..770  (h = 270)
    #   Score dock:             y = 770..1056 (h = 286)

    # 2. Game Layout: upper portrait half (560x540 @ 0.50 -> 280x270)
    if "Game Layout" in by_name:
        for it in by_name["Game Layout"]["settings"]["items"]:
            n = it["name"]
            if n == "Team B Bild":
                _place(it, 24, 500, 0.50, 0.50, align=5)
            elif n == "Team A Rahmen":
                _place(it, 1616, 500, 0.50, 0.50, align=5)
            elif n == "Team A Bild":
                _place(it, 1624, 508, 1.0, 1.0, align=5, bounds_type=3, bx=264, by=216, bounds_crop=True)

    # 3. Quiz & Spielstand: tall 280x286 score dock + HUGE 228px score (auto-scales double digits cleanly!)
    for sc_name in ("Quiz", "Spielstand"):
        if sc_name not in by_name:
            continue
        for it in by_name[sc_name]["settings"]["items"]:
            n = it["name"]
            if n == "QuizTeamA":
                _place(it, 24, 770, 0.50, 0.50, align=5)
            elif n == "QuizTeamB":
                _place(it, 1616, 770, 0.50, 0.50, align=5)
            elif n in ("Counter Team B", "Counter Team B Global"):
                _place(it, 164, 910, 1.0, 1.0, align=0, bounds_type=2, bx=246, by=252)
            elif n in ("Counter Team A", "Counter Team A Global"):
                _place(it, 1756, 910, 1.0, 1.0, align=0, bounds_type=2, bx=246, by=252)
            elif n == "Spielstand Text":
                _place(it, 960, 68, 1.0, 1.0, align=0)
            elif n == "Spielstand Banner":
                _place(it, 960, 68, 0.50, 0.50, align=0)
            elif n == "Schlag das … Logo":
                _place(it, 0, 0, 1.0, 1.0, align=5)

    # 4. Quiz Mini: compact bottom-corner score-only badges
    if "Quiz Mini" in by_name:
        for it in by_name["Quiz Mini"]["settings"]["items"]:
            n = it["name"]
            if n == "QuizTeamA":
                _place(it, 24, 924, 0.34, 0.24, align=5)
            elif n == "QuizTeamB":
                _place(it, 1706, 924, 0.34, 0.24, align=5)
            elif n == "Counter Team B":
                _place(it, 119, 992, 1.0, 1.0, align=0, bounds_type=2, bx=160, by=110)
            elif n == "Counter Team A":
                _place(it, 1801, 992, 1.0, 1.0, align=0, bounds_type=2, bx=160, by=110)

    # 5. '4 Runden' scene: tall 280x286 dock with huge 168px total + 4 horizontal R1|R2|R3|R4 columns (54px digits!)
    if "4 Runden" in by_name:
        # 4 side-by-side column centers:
        # Left card inner x = 30..298 (width 268 -> 67 px each): centers = 63.5, 130.5, 197.5, 264.5
        # Right card inner x = 1622..1890: centers = 1655.5, 1722.5, 1789.5, 1856.5
        cols_a = [64, 131, 198, 265]
        cols_b = [1656, 1723, 1790, 1857]
        row_y = 1018
        for it in by_name["4 Runden"]["settings"]["items"]:
            n = it["name"]
            if n == "4RoundsTeamA":
                _place(it, 24, 770, 0.50, 0.50, align=5)
            elif n == "4RoundsTeamB":
                _place(it, 1616, 770, 0.50, 0.50, align=5)
            elif n == "CtrAR":
                _place(it, 164, 862, 1.0, 1.0, align=0, bounds_type=2, bx=244, by=166)
            elif n == "CtrBR":
                _place(it, 1756, 862, 1.0, 1.0, align=0, bounds_type=2, bx=244, by=166)
            elif n == "Runde":
                _place(it, 960, 44, 1.0, 1.0, align=0)
            elif n.startswith("CtrAR") and len(n) == 6:
                gx = cols_a[int(n[-1]) - 1]
                _place(it, gx, row_y, 1.0, 1.0, align=0, bounds_type=2, bx=58, by=64)
            elif n.startswith("CtrBR") and len(n) == 6:
                gx = cols_b[int(n[-1]) - 1]
                _place(it, gx, row_y, 1.0, 1.0, align=0, bounds_type=2, bx=58, by=64)

    _balance_audio_volumes(data)

    OBS_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Updated obs/Schlag-das.json (huge 228px scores, horizontal 4-Runden R1|R2|R3|R4, clean SPIELSTAND banner, balanced audio).")


if __name__ == "__main__":
    main()
