#!/usr/bin/env python3
"""
Synthesised placeholder audio for REBOOT: Last Class Standing.

Writes small 16-bit mono WAV files into game/audio. Replace them with real
sound design whenever you like (keep the names, or update audio.rpy).

Usage:  python3 tools/make_sfx.py          (needs numpy)
"""
import os
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "game", "audio")
SR = 22050
rng = np.random.default_rng(42)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, attack=0.005, release=0.2):
    e = np.ones(n)
    a = max(1, int(SR * attack))
    r = max(1, int(SR * release))
    e[:a] = np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r)
    return e


def write(name, sig, gain=0.8):
    sig = np.asarray(sig, float)
    peak = np.max(np.abs(sig)) or 1.0
    data = (sig / peak * gain * 32767).astype(np.int16)
    os.makedirs(AUDIO, exist_ok=True)
    path = os.path.join(AUDIO, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("wrote", os.path.relpath(path, ROOT), f"{len(data) / SR:.2f}s")


def slam():
    """Big impact: pitch-dropping sine + noise burst."""
    x = t(1.2)
    f = 140 * np.exp(-x * 4) + 38
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 3)
    hit = rng.normal(0, 1, len(x)) * np.exp(-x * 30)
    return np.tanh((body * 1.4 + hit * 0.6) * 2)


def hover():
    x = t(0.06)
    return np.sin(2 * np.pi * 1800 * x) * env(len(x), 0.002, 0.05)


def select():
    x = t(0.22)
    a = np.sin(2 * np.pi * 880 * x) * (x < 0.08)
    b = np.sin(2 * np.pi * 1320 * x) * (x >= 0.08)
    return (a + b) * env(len(x), 0.002, 0.1) + rng.normal(0, 0.15, len(x)) * np.exp(-x * 40)


def glitch():
    x = t(0.7)
    sig = np.zeros(len(x))
    pos = 0
    while pos < len(x):
        seg = int(SR * rng.uniform(0.01, 0.06))
        kind = rng.integers(0, 3)
        tt = np.arange(seg) / SR
        if kind == 0:
            s = np.sign(np.sin(2 * np.pi * rng.uniform(80, 2000) * tt))
        elif kind == 1:
            s = rng.normal(0, 1, seg)
        else:
            s = np.zeros(seg)
        sig[pos:pos + seg] = s[: len(sig[pos:pos + seg])] * rng.uniform(0.3, 1.0)
        pos += seg
    return sig * env(len(x), 0.001, 0.05) * 0.6


def chime():
    """Ding-dong-ding-dong school PA chime (minor, a bit off)."""
    notes = [659.25, 523.25, 587.33, 392.0]
    out = []
    for n in notes:
        x = t(0.55)
        tone = (np.sin(2 * np.pi * n * x) + 0.35 * np.sin(2 * np.pi * n * 2.01 * x)
                + 0.15 * np.sin(2 * np.pi * n * 3.02 * x))
        out.append(tone * np.exp(-x * 4))
    return np.concatenate(out)


def static():
    x = t(1.5)
    n = rng.normal(0, 1, len(x))
    n = np.convolve(n, np.ones(3) / 3, "same")
    return n * env(len(x), 0.05, 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * x))


def heartbeat():
    x = t(1.6)
    sig = np.zeros(len(x))
    for start in (0.0, 0.28):
        i = int(start * SR)
        y = t(0.25)
        thump = np.sin(2 * np.pi * (60 * np.exp(-y * 8) + 40) * y) * np.exp(-y * 18)
        sig[i:i + len(y)] += thump[: len(sig) - i]
    return sig


def drone_loop():
    """A tense 16-second loop: low drone, ticking hi-hat, sparse pink-noise swells."""
    bpm = 120
    beat = 60 / bpm
    bars = 8
    length = beat * 4 * bars
    x = t(length)
    root = 55.0  # A1
    drone = (np.sin(2 * np.pi * root * x) + 0.5 * np.sin(2 * np.pi * root * 1.5 * x)
             + 0.3 * np.sin(2 * np.pi * root * 2 * x + np.sin(2 * np.pi * 0.25 * x)))
    drone *= 0.35 * (0.8 + 0.2 * np.sin(2 * np.pi * x / length))

    sig = drone.copy()
    # ticking 16ths
    tick_len = int(SR * 0.03)
    tick = rng.normal(0, 1, tick_len) * np.exp(-np.arange(tick_len) / SR * 160)
    tick = np.diff(tick, prepend=0)  # brighter
    for i in range(int(length / (beat / 4))):
        p = int(i * beat / 4 * SR)
        amp = 0.25 if i % 4 == 0 else 0.1
        sig[p:p + tick_len] += tick[: len(sig) - p] * amp

    # dark arpeggio, A minor with a flat second for unease
    arp = [220.0, 261.63, 233.08, 329.63, 220.0, 261.63, 311.13, 293.66]
    note_len = beat / 2
    for i in range(int(length / note_len)):
        f = arp[i % len(arp)] * (0.5 if (i // 16) % 2 else 1.0)
        p = int(i * note_len * SR)
        y = t(note_len * 0.9)
        tone = np.sign(np.sin(2 * np.pi * f * y)) * 0.12 + np.sin(2 * np.pi * f * y) * 0.2
        tone *= np.exp(-y * 6)
        sig[p:p + len(y)] += tone[: len(sig) - p]

    # kick on 1 and 3
    for i in range(bars * 4):
        if i % 2 == 0:
            p = int(i * beat * SR)
            y = t(0.3)
            k = np.sin(2 * np.pi * (90 * np.exp(-y * 20) + 45) * y) * np.exp(-y * 9)
            sig[p:p + len(y)] += k[: len(sig) - p] * 0.9

    # short crossfade so the loop point is click-free
    fade = int(SR * 0.02)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    return np.tanh(sig * 1.2)


def main():
    write("sfx_slam.wav", slam())
    write("sfx_hover.wav", hover(), 0.35)
    write("sfx_select.wav", select(), 0.6)
    write("sfx_glitch.wav", glitch(), 0.5)
    write("sfx_chime.wav", chime(), 0.6)
    write("sfx_static.wav", static(), 0.4)
    write("sfx_heartbeat.wav", heartbeat(), 0.9)
    write("bgm_lastclass.wav", drone_loop(), 0.55)


if __name__ == "__main__":
    main()
