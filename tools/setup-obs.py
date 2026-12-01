#!/usr/bin/env python3
"""One-click OBS Studio setup for 'Schlag das Brautpaar'.

Automates the entire OBS Studio setup on Windows, macOS, and Linux:
1. Resolves all image & audio paths to absolute local paths (no 'Missing Files' dialog).
2. Pre-loads `scripts/schlag_das_controller.py` directly into `modules.scripts-tool`
   with all 15 text sources bound and sensible default hotkeys configured!
3. Pre-wires default hotkeys for sound effects (Success, Failure, 3s/5s Countdown).
4. Installs the collection into OBS Studio's scenes directory (backing up any existing file).
5. If OBS Studio is currently running with obs-websocket enabled, reloads the scene
   collection live automatically!

Usage:
  python tools/setup-obs.py                # uses Custom audio if present, else Standard (MIT + CC BY 4.0)
  python tools/setup-obs.py --default      # force standard MIT + CC BY 4.0 audio
  python tools/setup-obs.py --custom       # force local Custom audio (obs/Schlag-das-Custom.json)
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import platform
import secrets
import shutil
import socket
import struct
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OBS_JSON = ROOT / "obs" / "Schlag-das.json"
CUSTOM_OBS_JSON = ROOT / "obs" / "Schlag-das-Custom.json"
CONTROLLER_SCRIPT = ROOT / "scripts" / "schlag_das_controller.py"


def _obs_appdata_dir() -> Path:
    system = platform.system()
    if system == "Windows":
        return Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "obs-studio"
    if system == "Darwin":
        return Path.home() / "Library" / "Application Support" / "obs-studio"
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "obs-studio"


def _hk(key: str, *, shift: bool = False) -> list[dict]:
    entry = {"control": True, "alt": True, "key": key}
    if shift:
        entry["shift"] = True
    return [entry]


def _default_script_entry() -> dict:
    return {
        "path": CONTROLLER_SCRIPT.resolve().as_posix(),
        "settings": {
            "score_a": "Counter Team A",
            "score_b": "Counter Team B",
            "score_a_global": "Counter Team A Global",
            "score_b_global": "Counter Team B Global",
            "round": "Runde",
            "round_total_a": "CtrAR",
            "round_total_b": "CtrBR",
            "round_a_0": "CtrAR1",
            "round_a_1": "CtrAR2",
            "round_a_2": "CtrAR3",
            "round_a_3": "CtrAR4",
            "round_b_0": "CtrBR1",
            "round_b_1": "CtrBR2",
            "round_b_2": "CtrBR3",
            "round_b_3": "CtrBR4",
            "value_score_a": 0,
            "value_score_b": 0,
            "value_global_a": 0,
            "value_global_b": 0,
            "value_round": 0,
            "sdb_score_b_up": _hk("OBS_KEY_A"),
            "sdb_score_b_down": _hk("OBS_KEY_A", shift=True),
            "sdb_score_a_up": _hk("OBS_KEY_S"),
            "sdb_score_a_down": _hk("OBS_KEY_S", shift=True),
            "sdb_global_b_up": _hk("OBS_KEY_D"),
            "sdb_global_b_down": _hk("OBS_KEY_D", shift=True),
            "sdb_global_a_up": _hk("OBS_KEY_F"),
            "sdb_global_a_down": _hk("OBS_KEY_F", shift=True),
            "sdb_round_a_up": _hk("OBS_KEY_Y"),
            "sdb_round_a_down": _hk("OBS_KEY_Y", shift=True),
            "sdb_round_b_up": _hk("OBS_KEY_X"),
            "sdb_round_b_down": _hk("OBS_KEY_X", shift=True),
            "sdb_next_round": _hk("OBS_KEY_C"),
            "sdb_prev_round": _hk("OBS_KEY_C", shift=True),
            "sdb_reset_game": _hk("OBS_KEY_R"),
            "sdb_reset_all": _hk("OBS_KEY_R", shift=True),
        },
    }


def _configure_obs_hotkeys(data: dict) -> None:
    """Wire ergonomic German QWERTZ hotkeys (zero AltGr conflicts!) for scenes, SFX, and music."""
    # Sound effects: right hand upper row U I O P (Strg+Alt+U/I/O/P)
    sound_keys = {
        "Sound success source": "OBS_KEY_U",
        "Sound failure source": "OBS_KEY_I",
        "Buzzer": "OBS_KEY_O",
        "Countdown 5s": "OBS_KEY_P",
    }
    # Scenes: top row F1..F6 (Strg+Alt+F1..F6 — never collides with PowerPoint F5!)
    scene_keys = {
        "Monitor/ PPP": "OBS_KEY_F1",
        "Quiz": "OBS_KEY_F2",
        "4 Runden": "OBS_KEY_F3",
        "Spielstand": "OBS_KEY_F4",
        "Quiz Mini": "OBS_KEY_F5",
        "Black": "OBS_KEY_F6",
    }
    # Music toggles inside 'Sounds' scene: right hand middle row J K L (same key on show+hide = toggle!)
    music_keys = {
        "Musik Action": "OBS_KEY_J",
        "Musik Konzentration": "OBS_KEY_K",
        "Musik Show & Pause": "OBS_KEY_L",
    }

    for src in data.get("sources", []):
        name = src.get("name", "")
        if name in sound_keys:
            src.setdefault("hotkeys", {})["MediaSource.Restart"] = _hk(sound_keys[name])
        if name in scene_keys:
            src.setdefault("hotkeys", {})["OBSBasic.SelectScene"] = _hk(scene_keys[name])
        if name == "Sounds":
            hk = src.setdefault("hotkeys", {})
            for it in src.get("settings", {}).get("items", []):
                mkey = music_keys.get(it.get("name", ""))
                if mkey:
                    item_id = it["id"]
                    hk[f"libobs.show_scene_item.{item_id}"] = _hk(mkey)
                    hk[f"libobs.hide_scene_item.{item_id}"] = _hk(mkey)


def _check_obs_python_path(obs_dir: Path) -> None:
    gini = obs_dir / "global.ini"
    if not gini.exists():
        return
    txt = gini.read_text(encoding="utf-8", errors="ignore")
    if "Path64bit=" in txt:
        for line in txt.splitlines():
            if line.strip().startswith("Path64bit="):
                py_path = line.split("=", 1)[1].strip()
                if py_path and Path(py_path).exists():
                    print(f"OBS Python-Pfad erkannt: {py_path}")
                    return
    print(
        f"Hinweis: Falls das Python-Skript in OBS nicht aktiv wird, setze unter "
        f"'OBS -> Werkzeuge -> Skripte -> Python-Einstellungen' den Ordner: {Path(sys.executable).parent}"
    )


def _try_reload_live_obs(obs_dir: Path, collection_name: str, write_target_fn) -> bool:
    """If OBS Studio is running with obs-websocket v5 enabled, switch away, write JSON, and reload."""
    ws_cfg = obs_dir / "plugin_config" / "obs-websocket" / "config.json"
    if not ws_cfg.exists():
        return False
    cfg = json.loads(ws_cfg.read_text(encoding="utf-8"))
    if not cfg.get("server_enabled"):
        return False
    port = int(cfg.get("server_port", 4455))

    try:
        sock = socket.create_connection(("127.0.0.1", port), timeout=3)
    except OSError:
        return False

    try:
        key = base64.b64encode(secrets.token_bytes(16)).decode()
        sock.sendall(
            (
                f"GET / HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\n"
                f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode()
        )
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += sock.recv(4096)
        buf = buf.split(b"\r\n\r\n", 1)[1]

        def read_exact(n: int) -> bytes:
            nonlocal buf
            while len(buf) < n:
                chunk = sock.recv(65536)
                if not chunk:
                    raise RuntimeError("EOF")
                buf += chunk
            out, buf = buf[:n], buf[n:]
            return out

        def send_json(obj: dict) -> None:
            payload = json.dumps(obj).encode("utf-8")
            mask = secrets.token_bytes(4)
            hdr = bytearray([0x81])
            if len(payload) < 126:
                hdr.append(0x80 | len(payload))
            elif len(payload) < 65536:
                hdr.append(0x80 | 126)
                hdr.extend(struct.pack("!H", len(payload)))
            else:
                hdr.append(0x80 | 127)
                hdr.extend(struct.pack("!Q", len(payload)))
            hdr.extend(mask)
            sock.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

        def recv_json() -> dict:
            chunks = []
            while True:
                b1, b2 = read_exact(2)
                fin, op, masked, ln = (b1 & 0x80) != 0, b1 & 0x0F, (b2 & 0x80) != 0, b2 & 0x7F
                if ln == 126:
                    ln = struct.unpack("!H", read_exact(2))[0]
                elif ln == 127:
                    ln = struct.unpack("!Q", read_exact(8))[0]
                mask = read_exact(4) if masked else None
                data = read_exact(ln)
                if mask:
                    data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
                if op == 0x9:
                    sock.sendall(b"\x8a\x80" + secrets.token_bytes(4))
                    continue
                chunks.append(data)
                if fin:
                    return json.loads(b"".join(chunks).decode("utf-8"))

        def call(req_type: str, rdata: dict | None = None) -> dict:
            rid = secrets.token_hex(6)
            send_json({"op": 6, "d": {"requestType": req_type, "requestId": rid, "requestData": rdata or {}}})
            while True:
                m = recv_json()
                if m["op"] == 7 and m["d"]["requestId"] == rid:
                    return m["d"].get("responseData", {})

        hello = recv_json()
        ident: dict = {"rpcVersion": 1}
        auth = hello["d"].get("authentication")
        if auth:
            pw = cfg.get("server_password", "")
            sec = base64.b64encode(hashlib.sha256((pw + auth["salt"]).encode()).digest()).decode()
            ident["authentication"] = base64.b64encode(hashlib.sha256((sec + auth["challenge"]).encode()).digest()).decode()
        send_json({"op": 1, "d": ident})
        if recv_json().get("op") != 2:
            return False

        cols = call("GetSceneCollectionList")
        other = next((c for c in cols.get("sceneCollections", []) if c != collection_name), None)
        if cols.get("currentSceneCollectionName") == collection_name and other:
            call("SetCurrentSceneCollection", {"sceneCollectionName": other})
            time.sleep(0.6)
        # Write our fresh JSON AFTER OBS has flushed the old collection!
        write_target_fn()
        call("SetCurrentSceneCollection", {"sceneCollectionName": collection_name})
        time.sleep(0.9)
        call("SetCurrentProgramScene", {"sceneName": "Quiz"})
        return True
    except Exception:
        return False
    finally:
        try:
            sock.close()
        except Exception:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Richtet OBS Studio mit Szenen, Pfaden, Python-Skript und Hotkeys in einem Schritt ein.")
    parser.add_argument("--name", default="Schlag das Brautpaar", help="Name der OBS-Szenensammlung")
    parser.add_argument("--default", action="store_true", help="Immer Standard-Audio (obs/Schlag-das.json) verwenden")
    parser.add_argument("--custom", action="store_true", help="Lokale Custom-Audio-Konfiguration (obs/Schlag-das-Custom.json) verwenden")
    parser.add_argument("--no-reload", action="store_true", help="Laufendes OBS nicht automatisch neu laden")
    args = parser.parse_args()

    if args.custom:
        source_json = CUSTOM_OBS_JSON
    elif args.default:
        source_json = DEFAULT_OBS_JSON
    else:
        source_json = CUSTOM_OBS_JSON if CUSTOM_OBS_JSON.exists() else DEFAULT_OBS_JSON

    if not source_json.exists():
        print(f"OBS-Vorlage nicht gefunden: {source_json}", file=sys.stderr)
        return 1

    obs_dir = _obs_appdata_dir()
    scenes_dir = obs_dir / "basic" / "scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    data = json.loads(source_json.read_text(encoding="utf-8"))
    data["name"] = args.name

    # Resolve all relative asset paths to absolute local paths
    for src in data.get("sources", []):
        st = src.get("settings", {})
        for k in ("file", "local_file"):
            if k in st and st[k] and not Path(st[k]).is_absolute():
                st[k] = (ROOT / st[k]).resolve().as_posix()

    # Pre-load schlag_das_controller.py with all 15 text sources & German QWERTZ hotkeys!
    data.setdefault("modules", {})["scripts-tool"] = [_default_script_entry()]
    _configure_obs_hotkeys(data)

    target_file = scenes_dir / (args.name.replace(" ", "_") + ".json")
    if target_file.exists():
        backup = target_file.with_suffix(".json.pre-setup.bak")
        if not backup.exists():
            shutil.copy2(target_file, backup)

    def _write_json() -> None:
        target_file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    reloaded = False
    if not args.no_reload:
        reloaded = _try_reload_live_obs(obs_dir, args.name, _write_json)
    if not reloaded:
        _write_json()

    print(f"OBS-Szenensammlung installiert: {target_file}")
    print(f"Quelle: {source_json.relative_to(ROOT).as_posix()}")
    print(f"Python-Skript vorinstalliert: {CONTROLLER_SCRIPT.resolve().as_posix()}")
    print("DE-QWERTZ-Hotkeys vorkonfiguriert (Strg+Alt + A/S Spiel, D/F Gesamt, Y/X/C 4-Runden, R Reset, U/I/O/P Sounds, J/K/L Musik, F1..F6 Szenen).")
    _check_obs_python_path(obs_dir)

    if reloaded:
        print("Live-OBS erkannt: Szenensammlung & Python-Skript wurden per OBS WebSocket automatisch neu geladen!")
    else:
        print("Starte OBS Studio (oder wähle unter 'Szenensammlung' -> 'Schlag das Brautpaar').")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
