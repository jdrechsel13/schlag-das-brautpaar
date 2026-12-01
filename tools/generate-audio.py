#!/usr/bin/env python3
"""Generate studio-grade, MIT-licensed TV game-show SFX and synced stingers.

All sounds are synthesized procedurally at 48 kHz stereo (zero third-party
samples) with layered harmonics, percussive transients, analog soft-clipping,
and multi-tap studio hall reverb.
"""

from __future__ import annotations

import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np


SR = 48000
ROOT = Path(__file__).resolve().parents[1]
AUDIO_DIR = ROOT / "assets" / "audio"


def _adsr(n: int, attack: float, decay: float, sustain: float, release: float) -> np.ndarray:
    a = max(1, int(attack * SR))
    d = max(1, int(decay * SR))
    r = max(1, int(release * SR))
    s = max(0, n - a - d - r)
    if a + d + r > n:
        scale = n / (a + d + r)
        a = max(1, int(a * scale))
        d = max(1, int(d * scale))
        r = max(1, n - a - d)
        s = 0
    env = np.concatenate([
        np.linspace(0.0, 1.0, a, endpoint=False),
        np.linspace(1.0, sustain, d, endpoint=False),
        np.full(s, sustain),
        np.linspace(sustain, 0.0, r),
    ])
    if len(env) < n:
        env = np.pad(env, (0, n - len(env)))
    return env[:n]


def _one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Simple zero-dependency smooth lowpass filter (vectorized via FFT)."""
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    spec = np.fft.rfft(x)
    # 2nd-order smooth Butterworth-like magnitude roll-off
    h = 1.0 / np.sqrt(1.0 + (freqs / max(cutoff_hz, 20.0)) ** 4)
    return np.fft.irfft(spec * h, n=n)


def _bandpass(x: np.ndarray, low_hz: float, high_hz: float) -> np.ndarray:
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    spec = np.fft.rfft(x)
    hp = 1.0 / np.sqrt(1.0 + (low_hz / np.maximum(freqs, 1.0)) ** 4)
    lp = 1.0 / np.sqrt(1.0 + (freqs / max(high_hz, 20.0)) ** 4)
    hp[0] = 0.0
    return np.fft.irfft(spec * hp * lp, n=n)


def _studio_reverb(stereo: np.ndarray, mix: float = 0.24, decay: float = 0.48) -> np.ndarray:
    """Multi-tap studio hall reverb with stereo diffusion and high-frequency damping."""
    n = stereo.shape[0]
    wet = np.zeros_like(stereo)
    taps_l = [(0.019, 0.42), (0.037, 0.34), (0.061, 0.27), (0.089, 0.21), (0.127, 0.16), (0.179, 0.12), (0.241, 0.09), (0.317, 0.06)]
    taps_r = [(0.023, 0.41), (0.043, 0.33), (0.067, 0.26), (0.097, 0.20), (0.137, 0.15), (0.193, 0.11), (0.257, 0.08), (0.337, 0.055)]
    for (dl, gl), (dr, gr) in zip(taps_l, taps_r):
        sl = int(dl * SR)
        sr = int(dr * SR)
        if sl < n:
            wet[sl:, 0] += stereo[: n - sl, 0] * gl * decay + stereo[: n - sl, 1] * gl * decay * 0.35
        if sr < n:
            wet[sr:, 1] += stereo[: n - sr, 1] * gr * decay + stereo[: n - sr, 0] * gr * decay * 0.35
    # Second diffusion pass for smooth tail
    wet2 = np.zeros_like(wet)
    for delay_s, gain in [(0.113, 0.45), (0.211, 0.32), (0.353, 0.20), (0.509, 0.12)]:
        s = int(delay_s * SR)
        if s < n:
            wet2[s:, 0] += wet[: n - s, 1] * gain
            wet2[s:, 1] += wet[: n - s, 0] * gain
    wet = wet + wet2 * 0.65
    wet[:, 0] = _one_pole_lowpass(wet[:, 0], 4200.0)
    wet[:, 1] = _one_pole_lowpass(wet[:, 1], 4200.0)
    return stereo * (1.0 - mix * 0.4) + wet * mix


def _brass_note(freq: float, dur: float, amp: float = 0.5, bright: float = 1.0) -> np.ndarray:
    """Rich detuned broadcast synth-brass note (stereo)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), dtype=np.float64)
    # 5 detuned voices spread in stereo
    voices = [
        (0.0, 0.5, 0.5),
        (-0.0055, 0.78, 0.22),
        (0.0055, 0.22, 0.78),
        (-0.011, 0.90, 0.10),
        (0.011, 0.10, 0.90),
    ]
    # Additive band-limited brass harmonics (sawtooth-like with brass formant)
    max_h = min(14, int(10500 / max(freq, 40.0)))
    for detune, pan_l, pan_r in voices:
        f = freq * (1.0 + detune)
        sig = np.zeros(n)
        for h in range(1, max_h + 1):
            # Brass brightness rises slightly after attack
            h_amp = (1.0 / (h ** 0.92)) * (1.15 if h in (2, 3, 4) else 1.0)
            if h > 4:
                h_amp *= bright
            sig += h_amp * np.sin(2.0 * np.pi * f * h * t + h * 0.37)
        out[:, 0] += sig * pan_l
        out[:, 1] += sig * pan_r
    # Warm lowpass + brass attack bloom
    env = _adsr(n, attack=0.028, decay=0.14, sustain=0.72, release=min(0.28, dur * 0.42))
    out[:, 0] = _one_pole_lowpass(out[:, 0], 3400.0 * bright) * env * amp * 0.28
    out[:, 1] = _one_pole_lowpass(out[:, 1], 3400.0 * bright) * env * amp * 0.28
    return out


def _bell_chime(freq: float, dur: float, amp: float = 0.4, pan: float = 0.5) -> np.ndarray:
    """Sparkling TV quiz chime / glockenspiel-Rhodes hybrid."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    partials = [
        (1.0, 1.0, 2.2),
        (2.0, 0.52, 3.8),
        (3.0, 0.24, 5.5),
        (4.02, 0.14, 7.2),
        (5.43, 0.08, 10.5),
        (6.8, 0.05, 14.0),
    ]
    sig = np.zeros(n)
    for ratio, weight, damp in partials:
        if freq * ratio < 17000:
            sig += weight * np.sin(2.0 * np.pi * freq * ratio * t) * np.exp(-damp * t)
    # Tiny crisp mallet transient
    attack = np.minimum(1.0, t / 0.004)
    fade_out = np.ones(n)
    tail = min(n, int(0.06 * SR))
    fade_out[-tail:] = np.linspace(1.0, 0.0, tail)
    sig = sig * attack * fade_out * amp * 0.55
    return np.column_stack([sig * (1.0 - pan * 0.5), sig * (0.5 + pan * 0.5)])


def _sub_impact(dur: float = 0.75, f_start: float = 125.0, f_end: float = 36.0, amp: float = 0.85) -> np.ndarray:
    """Cinematic TV sub-bass boom + punchy kick transient."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f_end + (f_start - f_end) * np.exp(-16.0 * t)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    boom = np.sin(phase) * np.exp(-4.6 * t) * np.minimum(1.0, t / 0.003)
    # Snappy transient click/punch
    rng = np.random.default_rng(42)
    noise = _bandpass(rng.standard_normal(n), 180.0, 3200.0) * np.exp(-42.0 * t) * 0.38
    mono = np.tanh((boom + noise) * 1.35) * amp
    return np.column_stack([mono, mono])


def _tom_hit(freq: float = 115.0, dur: float = 0.34, amp: float = 0.55, pan: float = 0.5) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (0.62 + 0.38 * np.exp(-26.0 * t))
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-9.5 * t) * np.minimum(1.0, t / 0.002)
    rng = np.random.default_rng(int(freq * 10))
    stick = _bandpass(rng.standard_normal(n), 900.0, 5000.0) * np.exp(-65.0 * t) * 0.25
    sig = np.tanh((body + stick) * 1.2) * amp
    return np.column_stack([sig * (1.0 - pan * 0.4), sig * (0.6 + pan * 0.4)])


def _whoosh_riser(dur: float = 0.42, amp: float = 0.45) -> np.ndarray:
    """Filtered stereo noise riser leading cleanly into an impact."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(101)
    nl = rng.standard_normal(n)
    nr = rng.standard_normal(n)
    # Combine low, mid, high filtered bands with progressive envelopes
    env = (t / dur) ** 2.2
    fade_end = np.ones(n)
    fe = max(1, int(0.018 * SR))
    fade_end[-fe:] = np.linspace(1.0, 0.0, fe)
    low = _bandpass(nl, 120.0, 900.0) * (t / dur)
    mid = _bandpass(nl, 600.0, 2600.0) * ((t / dur) ** 2.0)
    high = _bandpass(nl, 1800.0, 7500.0) * ((t / dur) ** 3.2)
    low_r = _bandpass(nr, 120.0, 900.0) * (t / dur)
    mid_r = _bandpass(nr, 600.0, 2600.0) * ((t / dur) ** 2.0)
    high_r = _bandpass(nr, 1800.0, 7500.0) * ((t / dur) ** 3.2)
    # Subtle rising tonal sweep underneath
    f_sweep = 90.0 * (2.8 ** (t / dur))
    sweep = np.sin(2.0 * np.pi * np.cumsum(f_sweep) / SR) * env * 0.22
    l = (low * 0.4 + mid * 0.65 + high * 0.55 + sweep) * fade_end * amp
    r = (low_r * 0.4 + mid_r * 0.65 + high_r * 0.55 + sweep) * fade_end * amp
    return np.column_stack([l, r])


def _mix_at(canvas: np.ndarray, clip: np.ndarray, start_s: float) -> None:
    idx = int(start_s * SR)
    if idx >= len(canvas):
        return
    end = min(len(canvas), idx + len(clip))
    canvas[idx:end] += clip[: end - idx]


def _finalize(stereo: np.ndarray, target_peak: float = 0.89) -> np.ndarray:
    # Gentle master warm saturation + DC removal + fade-out protection
    stereo = stereo - np.mean(stereo, axis=0, keepdims=True)
    stereo = np.tanh(stereo * 1.12) / np.tanh(1.12)
    peak = np.max(np.abs(stereo))
    if peak > 1e-6:
        stereo = stereo * (target_peak / peak)
    fade = min(len(stereo), int(0.03 * SR))
    stereo[-fade:, :] *= np.linspace(1.0, 0.0, fade)[:, None]
    return stereo


def _write_wav(path: Path, stereo: np.ndarray) -> None:
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _write_mp3(path: Path, stereo: np.ndarray) -> None:
    tmp_wav = path.with_suffix(".tmp.wav")
    _write_wav(tmp_wav, stereo)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH")
    subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(tmp_wav),
            "-c:a",
            "libmp3lame",
            "-b:a",
            "192k",
            str(path),
        ],
        check=True,
    )
    tmp_wav.unlink(missing_ok=True)


def _arena_kick(dur: float = 0.32, amp: float = 0.85) -> np.ndarray:
    """Punchy modern TV-arena kick drum."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = 44.0 + 115.0 * np.exp(-34.0 * t)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-8.5 * t) * np.minimum(1.0, t / 0.002)
    rng = np.random.default_rng(77)
    click = _bandpass(rng.standard_normal(n), 1200.0, 5200.0) * np.exp(-95.0 * t) * 0.35
    sig = np.tanh((body + click) * 1.45) * amp
    return np.column_stack([sig, sig])


def _arena_snare(dur: float = 0.36, amp: float = 0.68) -> np.ndarray:
    """Big broadcast stadium snare + clap with stereo room snap."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 175.0 + 75.0 * np.exp(-38.0 * t)
    body = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * np.exp(-16.0 * t) * 0.65
    rng = np.random.default_rng(88)
    nl = _bandpass(rng.standard_normal(n), 750.0, 8200.0) * np.exp(-13.0 * t)
    nr = _bandpass(rng.standard_normal(n), 750.0, 8200.0) * np.exp(-13.0 * t)
    snap = np.minimum(1.0, t / 0.002)
    l = np.tanh((body + nl * 0.85) * 1.35) * snap * amp
    r = np.tanh((body + nr * 0.85) * 1.35) * snap * amp
    return np.column_stack([l, r])


def _power_chord(root_hz: float, dur: float, amp: float = 0.55, drive: float = 2.8) -> np.ndarray:
    """Double-tracked electric guitar / rock-synth power chord (root + 5th + octave)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    notes = [(root_hz, 1.0), (root_hz * 1.498, 0.85), (root_hz * 2.0, 0.72), (root_hz * 2.996, 0.40)]
    sig_l = np.zeros(n)
    sig_r = np.zeros(n)
    for freq, w in notes:
        max_h = min(14, int(9000 / max(freq, 40.0)))
        for h in range(1, max_h + 1):
            hw = w / (h ** 0.85)
            sig_l += hw * np.sin(2.0 * np.pi * freq * (1.0 - 0.0038) * h * t + h * 0.5)
            sig_r += hw * np.sin(2.0 * np.pi * freq * (1.0 + 0.0041) * h * t + h * 1.2)
    # Guitar amp overdrive + speaker cabinet filter (130 Hz - 4200 Hz)
    sig_l = _bandpass(np.tanh(sig_l * drive * 0.42), 130.0, 4400.0)
    sig_r = _bandpass(np.tanh(sig_r * drive * 0.42), 130.0, 4400.0)
    env = _adsr(n, attack=0.012, decay=0.10, sustain=0.78, release=min(0.24, dur * 0.35))
    return np.column_stack([sig_l * env * amp, sig_r * env * amp])


def _synth_bass_pulse(freq: float, dur: float, amp: float = 0.42) -> np.ndarray:
    """Tight modern electronic 8th-note pulsing bass."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for h in range(1, 9):
        sig += (1.0 / (h ** 0.9)) * np.sin(2.0 * np.pi * freq * h * t)
    sig = _one_pole_lowpass(np.tanh(sig * 1.3), 750.0)
    env = _adsr(n, attack=0.006, decay=0.06, sustain=0.55, release=0.04)
    mono = sig * env * amp
    return np.column_stack([mono, mono])


def build_title_intro() -> np.ndarray:
    """6.4 s high-energy TV arena-rock show intro (synced to Title Slide + logo turn & sunburst)."""
    buf = np.zeros((int(6.4 * SR), 2), dtype=np.float64)
    beat = 0.46  # ~130 BPM driving TV broadcast tempo
    t0 = 0.42

    # 1. Opening whoosh riser into massive arena drop
    _mix_at(buf, _whoosh_riser(0.44, amp=0.56), 0.0)
    _mix_at(buf, _sub_impact(0.95, 135.0, 36.0, amp=0.92), t0)

    # 2. Driving 4-on-the-floor arena drums across 10 energetic beats
    bass_pattern = [82.41, 82.41, 98.00, 110.00, 82.41, 82.41, 123.47, 110.00, 123.47, 146.83]
    for b in range(10):
        tb = t0 + b * beat
        _mix_at(buf, _arena_kick(0.32, amp=0.78), tb)
        if b % 2 == 1:
            _mix_at(buf, _arena_snare(0.36, amp=0.62), tb)
        bass_root = bass_pattern[b]
        _mix_at(buf, _synth_bass_pulse(bass_root, beat * 0.48, amp=0.40), tb)
        _mix_at(buf, _synth_bass_pulse(bass_root, beat * 0.46, amp=0.34), tb + beat * 0.5)

    # 3. Bold, punchy arena power-chord guitar/synth riff
    chords = [
        (t0 + 0.0 * beat, 82.41, beat * 0.90, 0.56),   # E
        (t0 + 1.5 * beat, 98.00, beat * 0.55, 0.52),   # G
        (t0 + 2.0 * beat, 110.00, beat * 0.90, 0.58),  # A
        (t0 + 3.0 * beat, 98.00, beat * 0.48, 0.50),   # G
        (t0 + 3.5 * beat, 110.00, beat * 0.48, 0.54),  # A
        (t0 + 4.0 * beat, 82.41, beat * 0.90, 0.58),   # E
        (t0 + 5.5 * beat, 110.00, beat * 0.55, 0.54),  # A
        (t0 + 6.0 * beat, 123.47, beat * 0.90, 0.60),  # B
        (t0 + 7.5 * beat, 110.00, beat * 0.55, 0.56),  # A
        (t0 + 8.0 * beat, 123.47, beat * 0.90, 0.62),  # B
        (t0 + 9.0 * beat, 146.83, beat * 0.95, 0.66),  # D
    ]
    for start, root, dur, amp in chords:
        _mix_at(buf, _power_chord(root, dur, amp=amp, drive=2.9), start)
        _mix_at(buf, _brass_note(root * 4.0, dur, amp=amp * 0.48, bright=1.12), start)

    # 4. Big final climax arena drop on beat 10 (t = 5.02 s -> fades cleanly to 6.4 s)
    t_end = t0 + 10 * beat
    _mix_at(buf, _sub_impact(1.15, 125.0, 34.0, amp=0.92), t_end)
    _mix_at(buf, _arena_kick(0.32, amp=0.82), t_end)
    _mix_at(buf, _power_chord(82.41, 1.25, amp=0.68, drive=3.0), t_end)
    for freq, amp in [(164.81, 0.44), (246.94, 0.40), (329.63, 0.48), (493.88, 0.40), (659.25, 0.34)]:
        _mix_at(buf, _brass_note(freq, 1.25, amp=amp, bright=1.20), t_end)
    _mix_at(buf, _bell_chime(1318.51, 1.25, amp=0.22, pan=0.35), t_end + 0.02)
    _mix_at(buf, _bell_chime(1975.53, 1.25, amp=0.18, pan=0.65), t_end + 0.06)

    return _finalize(_studio_reverb(buf, mix=0.26, decay=0.52))


def build_game_bumper() -> np.ndarray:
    """5.5 s punchy TV arena game-intro bumper (synced to SPIEL X 4.6 s logo turn + 360° sunburst)."""
    buf = np.zeros((int(5.5 * SR), 2), dtype=np.float64)
    beat = 0.45
    t0 = 0.28

    _mix_at(buf, _whoosh_riser(0.30, amp=0.52), 0.0)
    _mix_at(buf, _sub_impact(0.75, 128.0, 36.0, amp=0.88), t0)

    # Driving 2-bar arena groove (8 beats + climax drop at ~3.88 s -> decay to 5.5 s)
    bass_seq = [82.41, 82.41, 98.00, 110.00, 82.41, 98.00, 110.00, 123.47]
    for b in range(8):
        tb = t0 + b * beat
        _mix_at(buf, _arena_kick(0.30, amp=0.78), tb)
        if b % 2 == 1:
            _mix_at(buf, _arena_snare(0.32, amp=0.60), tb)
        br = bass_seq[b]
        _mix_at(buf, _synth_bass_pulse(br, beat * 0.48, amp=0.38), tb)
        _mix_at(buf, _synth_bass_pulse(br, beat * 0.45, amp=0.32), tb + beat * 0.5)

    # Sharp arena power-chord stabs leading into climax
    riff = [
        (t0 + 0.0 * beat, 82.41, 0.40, 0.58),
        (t0 + 2.0 * beat, 98.00, 0.36, 0.54),
        (t0 + 3.0 * beat, 110.00, 0.36, 0.56),
        (t0 + 4.0 * beat, 82.41, 0.40, 0.58),
        (t0 + 5.5 * beat, 110.00, 0.30, 0.56),
        (t0 + 6.0 * beat, 123.47, 0.40, 0.60),
        (t0 + 7.0 * beat, 146.83, 0.42, 0.64),
    ]
    for start, root, dur, amp in riff:
        _mix_at(buf, _power_chord(root, dur, amp=amp, drive=2.9), start)
        _mix_at(buf, _brass_note(root * 4.0, dur, amp=amp * 0.42, bright=1.15), start)

    # Big climax hit at t0 + 8.0*beat (~3.88 s -> lush decay to 5.5 s)
    t_hit = t0 + 8.0 * beat
    _mix_at(buf, _sub_impact(1.05, 122.0, 35.0, amp=0.90), t_hit)
    _mix_at(buf, _arena_kick(0.32, amp=0.82), t_hit)
    _mix_at(buf, _power_chord(82.41, 1.35, amp=0.66, drive=2.8), t_hit)
    for freq, amp in [(164.81, 0.42), (329.63, 0.46), (493.88, 0.40), (659.25, 0.32)]:
        _mix_at(buf, _brass_note(freq, 1.35, amp=amp, bright=1.18), t_hit)
    _mix_at(buf, _bell_chime(1318.51, 1.35, amp=0.22, pan=0.4), t_hit + 0.02)
    return _finalize(_studio_reverb(buf, mix=0.25, decay=0.50))


def build_finale_fanfare() -> np.ndarray:
    """4.4 s celebratory Finale / Siegerehrung arena fanfare."""
    buf = np.zeros((int(4.4 * SR), 2), dtype=np.float64)
    # Fast stadium drum buildup
    for i, t_hit in enumerate([0.05, 0.17, 0.29, 0.41]):
        _mix_at(buf, _tom_hit(98.0 + i * 8, 0.24, amp=0.34 + i * 0.10, pan=0.35 + (i % 2) * 0.3), t_hit)
    _mix_at(buf, _sub_impact(0.85, 125.0, 35.0, amp=0.88), 0.52)
    _mix_at(buf, _arena_kick(0.32, amp=0.78), 0.52)
    _mix_at(buf, _arena_snare(0.34, amp=0.58), 0.90)
    _mix_at(buf, _arena_kick(0.32, amp=0.82), 1.28)

    # Ascending triumphant arena brass + guitar fanfare: C -> E -> G -> HUGE Cmaj9!
    melody = [
        (0.52, 261.63, 0.26, 0.54),
        (0.52, 130.81, 0.30, 0.48),
        (0.76, 329.63, 0.26, 0.56),
        (1.00, 392.00, 0.28, 0.60),
        (1.00, 196.00, 0.30, 0.48),
    ]
    for start, freq, dur, amp in melody:
        _mix_at(buf, _brass_note(freq, dur, amp=amp, bright=1.14), start)
    _mix_at(buf, _power_chord(130.81, 0.68, amp=0.46, drive=2.4), 0.52)

    _mix_at(buf, _sub_impact(1.15, 118.0, 33.0, amp=0.92), 1.28)
    _mix_at(buf, _power_chord(130.81, 2.2, amp=0.54, drive=2.5), 1.28)
    for freq, amp in [(130.81, 0.52), (196.00, 0.46), (261.63, 0.52), (329.63, 0.46), (392.00, 0.46), (523.25, 0.44), (587.33, 0.24)]:
        _mix_at(buf, _brass_note(freq, 2.2, amp=amp, bright=1.22), 1.28)

    # Sparkling winner bell cascade
    for i, freq in enumerate([523.25, 659.25, 783.99, 1046.50, 1318.51, 1567.98]):
        _mix_at(buf, _bell_chime(freq, 1.6, amp=0.26, pan=0.15 + i * 0.14), 1.32 + i * 0.075)

    return _finalize(_studio_reverb(buf, mix=0.30, decay=0.58))


def build_success() -> np.ndarray:
    """1.45 s crisp, joyful TV quiz correct-answer chime."""
    buf = np.zeros((int(1.45 * SR), 2), dtype=np.float64)
    # Bright E-major sparkle arpeggio (E5 -> G#5 -> B5 -> E6)
    notes = [(0.00, 659.25, 0.70, 0.55, 0.30), (0.075, 830.61, 0.75, 0.58, 0.45), (0.15, 987.77, 0.85, 0.62, 0.60), (0.23, 1318.51, 1.15, 0.72, 0.50)]
    for start, freq, dur, amp, pan in notes:
        _mix_at(buf, _bell_chime(freq, dur, amp=amp, pan=pan), start)
    # Subtle warm pad underneath the final chord
    _mix_at(buf, _brass_note(329.63, 0.75, amp=0.18, bright=0.70), 0.15)
    _mix_at(buf, _brass_note(493.88, 0.75, amp=0.15, bright=0.70), 0.22)
    return _finalize(_studio_reverb(buf, mix=0.26, decay=0.45))


def build_failure() -> np.ndarray:
    """1.05 s unmistakable TV game-show double-pulse wrong buzzer."""
    buf = np.zeros((int(1.05 * SR), 2), dtype=np.float64)

    def _buzz_pulse(dur: float, f1: float, f2: float, amp: float) -> np.ndarray:
        n = int(dur * SR)
        t = np.arange(n) / SR
        sig_l = np.zeros(n)
        sig_r = np.zeros(n)
        # Rich buzzy sawtooth/square cluster (tritone + slight detune)
        for base, weight in [(f1, 1.0), (f2, 0.88), (f1 * 1.008, 0.65), (f2 * 0.993, 0.60)]:
            for h in range(1, 13):
                h_w = weight / (h ** 0.78)
                sig_l += h_w * np.sin(2.0 * np.pi * base * h * t)
                sig_r += h_w * np.sin(2.0 * np.pi * base * 1.003 * h * t + 0.4)
        # Warm analog overdrive + lowpass so it's authoritative, never piercing
        sig_l = _one_pole_lowpass(np.tanh(sig_l * 0.85), 1450.0)
        sig_r = _one_pole_lowpass(np.tanh(sig_r * 0.85), 1450.0)
        env = _adsr(n, attack=0.012, decay=0.04, sustain=0.88, release=0.08)
        return np.column_stack([sig_l * env * amp, sig_r * env * amp])

    # Classic "BZZT - BZZZT!" TV wrong buzzer (descending slightly on pulse 2)
    _mix_at(buf, _buzz_pulse(0.24, 116.54, 164.81, 0.68), 0.00)
    _mix_at(buf, _buzz_pulse(0.56, 103.83, 146.83, 0.76), 0.30)
    return _finalize(_studio_reverb(buf, mix=0.14, decay=0.30), target_peak=0.66)


def build_score() -> np.ndarray:
    """1.60 s uplifting game-show point / scoreboard reveal flourish."""
    buf = np.zeros((int(1.60 * SR), 2), dtype=np.float64)
    _mix_at(buf, _tom_hit(135.0, 0.22, amp=0.36, pan=0.5), 0.0)
    notes = [
        (0.00, 523.25, 0.42, 0.48, 0.25),  # C5
        (0.065, 587.33, 0.42, 0.48, 0.35),  # D5
        (0.13, 659.25, 0.48, 0.52, 0.45),  # E5
        (0.195, 783.99, 0.55, 0.56, 0.55),  # G5
        (0.27, 1046.50, 1.15, 0.72, 0.50),  # C6
    ]
    for start, freq, dur, amp, pan in notes:
        _mix_at(buf, _bell_chime(freq, dur, amp=amp, pan=pan), start)
    # Warm brass bloom on top note
    _mix_at(buf, _brass_note(261.63, 0.85, amp=0.24, bright=0.85), 0.26)
    _mix_at(buf, _brass_note(392.00, 0.85, amp=0.22, bright=0.85), 0.26)
    return _finalize(_studio_reverb(buf, mix=0.26, decay=0.46))


def _countdown_tick(freq: float, amp: float = 0.68) -> np.ndarray:
    """Crisp broadcast countdown tick (woodblock click + tension pulse)."""
    dur = 0.24
    n = int(dur * SR)
    t = np.arange(n) / SR
    tone = (np.sin(2.0 * np.pi * freq * t) + 0.35 * np.sin(2.0 * np.pi * freq * 2.0 * t)) * np.exp(-22.0 * t)
    wood = np.sin(2.0 * np.pi * (freq * 1.85) * t) * np.exp(-55.0 * t) * 0.55
    rng = np.random.default_rng(int(freq))
    click = _bandpass(rng.standard_normal(n), 1500.0, 6500.0) * np.exp(-120.0 * t) * 0.35
    sig = (tone + wood + click) * np.minimum(1.0, t / 0.002) * amp
    return np.column_stack([sig, sig])


def build_countdown(ticks: int = 3) -> np.ndarray:
    """3-2-1-GO (3.85 s) or 5-4-3-2-1-GO (5.85 s) broadcast countdown + horn."""
    total_s = ticks + 0.95
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float64)
    tick_freqs = [523.25, 587.33, 659.25] if ticks == 3 else [440.0, 440.0, 493.88, 587.33, 659.25]
    for i, f in enumerate(tick_freqs):
        _mix_at(buf, _countdown_tick(f, amp=0.72), float(i))
    # Final resonant TV horn/gong at t = ticks
    _mix_at(buf, _sub_impact(0.55, 130.0, 42.0, amp=0.55), float(ticks))
    for freq, amp in [(293.66, 0.42), (440.00, 0.42), (587.33, 0.50), (880.00, 0.34)]:
        _mix_at(buf, _brass_note(freq, 0.72, amp=amp, bright=1.18), float(ticks))
    _mix_at(buf, _bell_chime(1174.66, 0.85, amp=0.40, pan=0.5), float(ticks))
    return _finalize(_studio_reverb(buf, mix=0.22, decay=0.40))


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    wav_jobs = {
        "success.wav": build_success(),
        "failure.wav": build_failure(),
        "score.wav": build_score(),
        "countdown.wav": build_countdown(ticks=3),
        "countdown-5s.wav": build_countdown(ticks=5),
    }
    mp3_jobs = {
        "title-intro.mp3": build_title_intro(),
        "game-bumper.mp3": build_game_bumper(),
        "finale-fanfare.mp3": build_finale_fanfare(),
    }
    for name, audio in wav_jobs.items():
        _write_wav(AUDIO_DIR / name, audio)
        print(f"Generated assets/audio/{name} ({len(audio) / SR:.2f}s)")
    for name, audio in mp3_jobs.items():
        _write_mp3(AUDIO_DIR / name, audio)
        print(f"Generated assets/audio/{name} ({len(audio) / SR:.2f}s)")

    # Remove obsolete tiny sine-beep MP3s if present
    for legacy in ("title-score.mp3", "title-success.mp3"):
        p = AUDIO_DIR / legacy
        if p.exists():
            p.unlink()
            print(f"Removed legacy sine beep assets/audio/{legacy}")


if __name__ == "__main__":
    main()
