#!/usr/bin/env python3
"""Inject your own locally owned audio files into PowerPoint and OBS in one step.

This tool never downloads copyrighted audio from the internet. Instead, drop
your own legally owned/licensed audio files into a local folder (default:
`custom-audio/`, ignored by Git) and run this script. It automatically converts
formats (MP3/WAV/M4A/OGG/FLAC via ffmpeg if installed), embeds your custom
Show-Intro / Game-Bumper / Finale directly into a local PowerPoint deck
(`presentation/Schlag-das-Custom.pptx`), and writes a ready-to-import OBS
collection (`obs/Schlag-das-Custom.json`).

Usage:
  python tools/apply-custom-audio.py --init
  python tools/apply-custom-audio.py custom-audio/
  python tools/apply-custom-audio.py custom-audio/ --in-place
  python tools/apply-custom-audio.py --restore-default
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PPTX = ROOT / "presentation" / "Schlag-das-Vorlage.pptx"
CUSTOM_PPTX = ROOT / "presentation" / "Schlag-das-Custom.pptx"
DEFAULT_OBS = ROOT / "obs" / "Schlag-das.json"
CUSTOM_OBS = ROOT / "obs" / "Schlag-das-Custom.json"
DEFAULT_CUSTOM_DIR = ROOT / "custom-audio"

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}

# Slots supported by PowerPoint and OBS, in match priority order:
# (slot_key, target_filename, is_pptx, keyword_groups)
SLOTS = [
    ("title_intro", "title-intro.mp3", True, [["title-intro"], ["intro"]]),
    ("game_bumper", "game-bumper.mp3", True, [["game-bumper"], ["bumper"], ["hiter"], ["jingle"], ["soundtrack.mp3"]]),
    ("finale_fanfare", "finale-fanfare.mp3", True, [["finale-fanfare"], ["finale"], ["winner"], ["fanfare"]]),
    ("success", "success.wav", False, [["success"], ["correct"], ["richtig"]]),
    ("failure", "failure.wav", False, [["failure"], ["wrong"], ["falsch"], ["buzzer"]]),
    ("score", "score.wav", False, [["score"], ["level-up"], ["level_up"], ["spielstand"]]),
    ("countdown", "countdown.wav", False, [["countdown.wav"], ["countdown"]]),
    ("countdown_5s", "countdown-5s.wav", False, [["countdown-5s"], ["5s"]]),
    ("music_concentration", "music-concentration.mp3", False, [["music-concentration"], ["konzentration"], ["concentration"], ["soundtrack 1"]]),
    ("music_action", "music-action.mp3", False, [["music-action"], ["action"], ["soundtrack 2"]]),
    ("music_show", "music-show.mp3", False, [["music-show"], ["pause"], ["game-show"], ["soundtrack 3"]]),
]

OBS_SOURCE_TO_SLOT = {
    "Sound success source": "success",
    "Sound failure source": "failure",
    "Spielstand Sound": "score",
    "Buzzer": "countdown",
    "Countdown 5s": "countdown_5s",
    "Musik Action": "music_action",
    "Musik Konzentration": "music_concentration",
    "Musik Show & Pause": "music_show",
}

INIT_README = """# Eigene Sounds & Musik einbinden (lokal, wird von Git ignoriert)

Lege deine eigenen, rechtmäßig erworbenen/lizenzierten Audiodateien einfach
in diesen Ordner (MP3, WAV, M4A, OGG oder FLAC). Danach einmal ausführen:

  Windows (PowerShell):  .\\tools\\apply-custom-audio.ps1
  macOS / Linux (Bash):  ./tools/apply-custom-audio.sh
  Direkt mit Python:     python tools/apply-custom-audio.py custom-audio/

Empfohlene Dateinamen (alle optional – fehlende Slots behalten den Standardton):
  PowerPoint-Folien:
    title-intro.mp3          -> Show-Intro auf Folie 1
    game-bumper.mp3          -> Spiel-Bumper auf allen "SPIEL X"-Folien
    finale-fanfare.mp3       -> Siegerehrung auf der Finale-Folie

  OBS Studio:
    success.wav              -> Richtige Antwort
    failure.wav              -> Falsche Antwort / Buzzer
    score.wav                -> Spielstand / Punktgewinn
    countdown.wav            -> 3-Sekunden-Countdown
    countdown-5s.wav         -> 5-Sekunden-Countdown
    music-action.mp3         -> Hintergrundmusik für Aktiv-Spiele
    music-concentration.mp3  -> Hintergrundmusik für Konzentrations- & Quizspiele
    music-show.mp3           -> Hintergrundmusik für Pause / Show-Moderation

Tipp: Du kannst auch beliebige eigene Dateinamen über eine optionale
`audio-map.json` in diesem Ordner zuordnen, z. B.:
  {
    "title_intro": "Mein_Show_Intro.mp3",
    "game_bumper": "Mein_Spiel_Jingle.mp3"
  }
"""


def _collect_audio_files(folder: Path) -> list[Path]:
    files = []
    for p in sorted(folder.rglob("*")):
        if not p.is_file():
            continue
        if "built" in p.relative_to(folder).parts:
            continue
        if p.suffix.lower() in AUDIO_EXTS:
            files.append(p)
    return files


def _resolve_slots(folder: Path) -> dict[str, Path]:
    matched: dict[str, Path] = {}
    map_file = folder / "audio-map.json"
    if map_file.exists():
        mapping = json.loads(map_file.read_text(encoding="utf-8"))
        for slot_key, rel in mapping.items():
            cand = (folder / rel).resolve()
            if cand.exists():
                matched[slot_key] = cand
            else:
                print(f"Warnung: In audio-map.json nicht gefunden: {rel}", file=sys.stderr)

    candidates = _collect_audio_files(folder)
    used_paths: set[Path] = set(matched.values())

    for slot_key, target_name, _is_pptx, kw_groups in SLOTS:
        if slot_key in matched:
            continue
        # 1. Exact filename match (case-insensitive)
        for p in candidates:
            if p.name.lower() == target_name.lower() and p not in used_paths:
                matched[slot_key] = p
                used_paths.add(p)
                break
        if slot_key in matched:
            continue
        # 2. Keyword match in filename
        for group in kw_groups:
            found = None
            for p in candidates:
                if p in used_paths:
                    continue
                low = p.name.lower()
                if all(kw in low for kw in group):
                    found = p
                    break
            if found is not None:
                matched[slot_key] = found
                used_paths.add(found)
                break

    return matched


def _prepare_audio(src: Path, dst: Path, max_seconds: float | None = None) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    same_ext = src.suffix.lower() == dst.suffix.lower()

    if same_ext and max_seconds is None:
        shutil.copy2(src, dst)
        return

    if not ffmpeg:
        if same_ext:
            shutil.copy2(src, dst)
            return
        raise RuntimeError(
            f"ffmpeg wird benötigt, um {src.name} nach {dst.suffix} zu konvertieren."
        )

    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(src)]
    if max_seconds is not None and max_seconds > 1.0:
        fade_start = max(0.0, max_seconds - 0.8)
        cmd += ["-t", f"{max_seconds:.2f}", "-af", f"afade=t=out:st={fade_start:.2f}:d=0.80"]

    if dst.suffix.lower() == ".mp3":
        cmd += ["-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]

    cmd.append(str(dst))
    subprocess.run(cmd, check=True)


def _inject_pptx(base_pptx: Path, out_pptx: Path, pptx_media: dict[str, Path]) -> int:
    """Replace embedded audio inside a PPTX — even if Microsoft PowerPoint renamed
    `title-intro.mp3` / `game-bumper.mp3` to `media1.mp3` / `media2.mp3` on save!"""
    if not base_pptx.exists():
        raise FileNotFoundError(f"Basis-Präsentation fehlt: {base_pptx}")

    import re

    replacements: dict[str, bytes] = {}
    with ZipFile(base_pptx, "r") as zin:
        names = set(zin.namelist())
        # 1. Direct filename match (freshly generated PPTX)
        for fname, path in pptx_media.items():
            target = f"ppt/media/{fname}"
            if target in names:
                replacements[target] = path.read_bytes()

        # 2. Resolve renamed PowerPoint media targets via slide relationships (slide1 -> intro, others -> bumper)
        rels_files = sorted(
            [n for n in names if n.startswith("ppt/slides/_rels/slide") and n.endswith(".xml.rels")],
            key=lambda s: int(re.search(r"slide(\d+)", s).group(1)),
        )
        for rels_name in rels_files:
            slide_num = int(re.search(r"slide(\d+)", rels_name).group(1))
            xml_txt = zin.read(rels_name).decode("utf-8", errors="ignore")
            for m in re.finditer(r'Target="\.\./media/([^"]+\.(?:mp3|wav))"', xml_txt, re.IGNORECASE):
                media_zip_path = f"ppt/media/{m.group(1)}"
                if media_zip_path in replacements or media_zip_path not in names:
                    continue
                if slide_num == 1 and "title-intro.mp3" in pptx_media:
                    replacements[media_zip_path] = pptx_media["title-intro.mp3"].read_bytes()
                elif slide_num > 1 and "game-bumper.mp3" in pptx_media:
                    replacements[media_zip_path] = pptx_media["game-bumper.mp3"].read_bytes()

        tmp = out_pptx.with_suffix(".pptx.tmp")
        with ZipFile(tmp, "w", ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item, replacements.get(item.filename, zin.read(item.filename)))
    tmp.replace(out_pptx)
    return len(replacements)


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
    import re
    m = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", proc.stderr)
    return float(m.group(1)) if m else None


def _build_custom_obs(base_obs: Path, out_obs: Path, built_slots: dict[str, Path]) -> int:
    data = json.loads(base_obs.read_text(encoding="utf-8"))
    replaced = 0
    for src in data.get("sources", []):
        name = src.get("name", "")
        slot = OBS_SOURCE_TO_SLOT.get(name)
        if slot and slot in built_slots:
            rel_path = built_slots[slot].relative_to(ROOT).as_posix()
            src.setdefault("settings", {})["local_file"] = rel_path
            replaced += 1
        # Auto-level every OBS audio source to uniform broadcast targets (-15 LUFS SFX / -24 LUFS music)
        target = AUDIO_TARGET_LUFS.get(name)
        if src.get("id") == "ffmpeg_source" and target is not None:
            raw_file = src.get("settings", {}).get("local_file", "")
            if raw_file:
                fp = Path(raw_file) if Path(raw_file).is_absolute() else (ROOT / raw_file)
                lufs = _measure_lufs(fp)
                if lufs is not None:
                    vol = max(0.05, min(1.0, 10.0 ** ((target - lufs) / 20.0)))
                    src["volume"] = round(vol, 4)
    out_obs.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return replaced


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Eigene lokale Sounds & Musik in PowerPoint und OBS einbinden."
    )
    parser.add_argument(
        "source_dirs",
        nargs="*",
        default=[str(DEFAULT_CUSTOM_DIR)],
        help="Ein oder mehrere lokale Ordner mit deinen Audiodateien in Prioritätsreihenfolge (Standard: custom-audio/)",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Erstellt den lokalen Ordner custom-audio/ samt Kurzanleitung.",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="Überschreibt presentation/Schlag-das-Vorlage.pptx direkt statt Schlag-das-Custom.pptx zu erzeugen.",
    )
    parser.add_argument(
        "--trim-intro",
        type=float,
        default=None,
        help="Optional: Show-Intro automatisch auf N Sekunden kürzen (mit sanftem Fade-out).",
    )
    parser.add_argument(
        "--trim-bumper",
        type=float,
        default=None,
        help="Optional: Spiel-Bumper automatisch auf N Sekunden kürzen (mit sanftem Fade-out).",
    )
    parser.add_argument(
        "--restore-default",
        action="store_true",
        help="Stellt die Standard-Vorlage (MIT + CC BY 4.0) sauber wieder her.",
    )
    args = parser.parse_args()

    if args.init:
        DEFAULT_CUSTOM_DIR.mkdir(parents=True, exist_ok=True)
        (DEFAULT_CUSTOM_DIR / "LIESMICH.txt").write_text(INIT_README, encoding="utf-8")
        print(f"Ordner vorbereitet: {DEFAULT_CUSTOM_DIR.relative_to(ROOT)}/")
        print("Lege dort deine eigenen Audiodateien ab und starte das Skript danach ohne --init.")
        return 0

    if args.restore_default:
        subprocess.run([sys.executable, str(ROOT / "tools" / "build-public-presentation.py")], check=True)
        print("Standard-Vorlage presentation/Schlag-das-Vorlage.pptx wurde wiederhergestellt.")
        return 0

    matched: dict[str, Path] = {}
    for raw_dir in args.source_dirs:
        src_dir = Path(raw_dir)
        if not src_dir.is_absolute():
            src_dir = (ROOT / src_dir).resolve()
        if not src_dir.exists():
            print(f"Ordner nicht gefunden: {src_dir}", file=sys.stderr)
            print("Tipp: Starte zuerst mit `--init`, um custom-audio/ anzulegen.", file=sys.stderr)
            return 1
        for k, v in _resolve_slots(src_dir).items():
            matched.setdefault(k, v)

    if not matched:
        print(f"Keine passenden Audiodateien in {args.source_dirs} gefunden.", file=sys.stderr)
        return 1

    built_dir = DEFAULT_CUSTOM_DIR / "built"
    built_dir.mkdir(parents=True, exist_ok=True)
    slot_meta = {k: (fname, is_pptx) for k, fname, is_pptx, _ in SLOTS}

    built_slots: dict[str, Path] = {}
    pptx_media: dict[str, Path] = {}

    print("Erkannte lokale Audiodateien:")
    for slot_key, src_path in matched.items():
        target_name, is_pptx = slot_meta[slot_key]
        dst_path = built_dir / target_name
        trim = None
        if slot_key == "title_intro":
            trim = args.trim_intro
        elif slot_key == "game_bumper":
            trim = args.trim_bumper
        _prepare_audio(src_path, dst_path, max_seconds=trim)
        built_slots[slot_key] = dst_path
        if is_pptx:
            pptx_media[target_name] = dst_path
        print(f"  [{slot_key:20s}] {src_path.name} -> {dst_path.relative_to(ROOT).as_posix()}")

    out_pptx = DEFAULT_PPTX if args.in_place else CUSTOM_PPTX
    if pptx_media:
        replaced_pptx = _inject_pptx(DEFAULT_PPTX, out_pptx, pptx_media)
        print(f"\nPowerPoint aktualisiert: {out_pptx.relative_to(ROOT).as_posix()} ({replaced_pptx} eingebettete Audio-Dateien ersetzt)")
    else:
        print("\nHinweis: Keine PowerPoint-Stinger (title-intro / game-bumper / finale-fanfare) im Ordner gefunden.")

    obs_count = _build_custom_obs(DEFAULT_OBS, CUSTOM_OBS, built_slots)
    print(f"OBS-Szenensammlung erzeugt: {CUSTOM_OBS.relative_to(ROOT).as_posix()} ({obs_count} Audioquellen verknüpft)")
    print("Hinweis: Beide Custom-Dateien stehen in .gitignore und werden niemals versehentlich gepusht.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
