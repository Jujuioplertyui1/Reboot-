#!/usr/bin/env python3
"""
Audio for REBOOT: Last Class Standing, built from real recordings.

    python3 tools/make_audio.py              # everything
    python3 tools/make_audio.py piano sfx    # only some parts

Parts (all written into game/audio/):

  piano   Kaede's "Roll Call" (the unfinished fragment and the whole piece)
          and the single keys heard in the hall, played note by note on the
          Salamander Grand Piano.
  sfx     Story and interface sounds, cut from Kenney's recorded sound packs
          (UI Audio, Interface Sounds, Impact Sounds), a few layered with low
          piano strings, given a little room and levelled.
  music   Background music by Tanner Helland, levelled to -18 LUFS and
          encoded as OGG.
  blips   Optional text blips (off unless the player turns them on): tiny
          recorded clicks, pitched per voice.

Source recordings are downloaded once into tools/.cache/audio/ (not
committed). Needs numpy and ffmpeg built with libvorbis. Licences and
credits: CREDITS.md.
"""
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "game", "audio")
CACHE = os.path.join(ROOT, "tools", ".cache", "audio")
SR = 48000


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------

## kind: (GitHub repository, branch, folder). Files are fetched raw, one at a
## time, so nothing else from these repositories is downloaded.
SOURCES = {
    ## Kenney (kenney.nl), CC0 / public domain: mirrors of the original packs.
    "ui": ("Calinou/kenney-ui-audio", "master", "addons/kenney_ui_audio/"),
    "iface": ("Calinou/kenney-interface-sounds", "master", "addons/kenney_interface_sounds/"),
    "impact": ("Boyquotes/kenney-impact-sounds-for-godot", "main", "addons/kenney impact sounds/"),
    ## Salamander Grand Piano V3 by Alexander Holm, CC-BY 3.0.
    "piano": ("sfzinstruments/salamandergrandpiano", "master", "Samples/"),
    ## Music by Tanner Helland (tannerhelland.com), CC-BY 4.0.
    "music": ("tannerhelland/free-music", "master", ""),
}


def fetch(kind, name):
    """Local path of a source file, downloaded into the cache the first time."""
    repo, branch, folder = SOURCES[kind]
    dest = os.path.join(CACHE, kind, *name.split("/"))
    if not os.path.exists(dest):
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (
            repo, branch, urllib.parse.quote(folder + name))
        print("  fetching", url)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        with open(dest + ".part", "wb") as f:
            f.write(data)
        os.replace(dest + ".part", dest)
    return dest


_decoded = {}


def load(path, semis=0.0, seconds=None):
    """Decode any audio file to float stereo at SR. `semis` repitches it the
    way a sampler does (speed and pitch together); `seconds` stops early."""
    key = (path, round(semis, 4), seconds)
    if key not in _decoded:
        af = "aresample=%d" % SR
        if semis:
            af += ",asetrate=%d,aresample=%d" % (round(SR * 2 ** (semis / 12.0)), SR)
        cmd = ["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "2"]
        if seconds:
            cmd += ["-t", "%.3f" % seconds]
        raw = subprocess.run(cmd + ["-f", "f32le", "-"], check=True,
                             capture_output=True).stdout
        _decoded[key] = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    return _decoded[key].copy()


def kenney(kind, name, semis=0.0):
    return load(fetch(kind, name + (".wav" if kind in ("ui", "iface") else ".ogg")), semis)


# ---------------------------------------------------------------------------
# Editing
# ---------------------------------------------------------------------------

def blank(seconds):
    return np.zeros((int(round(seconds * SR)), 2))


def place(out, x, at, gain=1.0):
    """Mix x into out, starting `at` seconds in (anything past the end is cut)."""
    a = int(round(at * SR))
    k = min(len(x), len(out) - a)
    if a >= 0 and k > 0:
        out[a:a + k] += x[:k] * gain
    return out


def shift(x, semis):
    """Quick repitch for very short sounds (linear interpolation)."""
    r = 2 ** (semis / 12.0)
    src = np.arange(int(len(x) / r)) * r
    pos = np.arange(len(x))
    return np.stack([np.interp(src, pos, x[:, c]) for c in range(2)], 1)


def pan(x, p):
    """Balance a stereo sound: -1 left, 0 centre, +1 right (equal power)."""
    th = (p + 1) * np.pi / 4
    return x * (np.array([np.cos(th), np.sin(th)]) * np.sqrt(2))


def mono(x):
    return np.repeat(x.mean(1, keepdims=True), 2, 1)


def band(x, lo=None, hi=None, order=2):
    """Zero-phase high-pass at `lo` and/or low-pass at `hi` Hz."""
    n = len(x)
    nfft = 1 << (n + SR // 10 - 1).bit_length()
    f = np.fft.rfftfreq(nfft, 1.0 / SR)
    h = np.ones_like(f)
    if lo:
        h /= np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** (2 * order))
    if hi:
        h /= np.sqrt(1 + (f / hi) ** (2 * order))
    return np.fft.irfft(np.fft.rfft(x, nfft, axis=0) * h[:, None], nfft, axis=0)[:n]


def fade(x, fade_in=0.0, fade_out=0.0):
    x = x.copy()
    if fade_in:
        k = min(len(x), int(fade_in * SR))
        x[:k] *= np.linspace(0, 1, k)[:, None]
    if fade_out:
        k = min(len(x), int(fade_out * SR))
        x[len(x) - k:] *= (np.linspace(1, 0, k) ** 2)[:, None]
    return x


def trim(x, db=-50.0):
    """Cut the silence before and after a sound (below `db` re. its peak)."""
    a = np.abs(x).max(1)
    on = np.nonzero(a > a.max() * 10 ** (db / 20.0))[0]
    if not len(on):
        return x
    return x[max(0, on[0] - int(0.002 * SR)):on[-1] + 1]


def room(x, rt60=1.2, wet=0.25, damp=0.45, predelay=0.012, seed=3):
    """Add a stereo room: a decaying noise tail whose highs die sooner than
    its lows. The tail is appended, so the result is longer than x."""
    rng = np.random.default_rng(seed)
    n = int(rt60 * SR)
    pre = int(predelay * SR)
    t = np.arange(n) / SR
    x = np.vstack([x, np.zeros((n + pre, 2))])
    nfft = 1 << (len(x) + n + pre - 1).bit_length()
    tail = np.empty_like(x)
    for ch in range(2):
        noise = rng.normal(0, 1, n)
        low = np.convolve(noise, np.ones(10) / 10, mode="same")
        ir = low * np.exp(-6.9 * t / rt60) + (noise - low) * np.exp(-6.9 * t / (rt60 * damp))
        ir = np.concatenate([np.zeros(pre), ir * np.minimum(1.0, t / 0.004)])
        ir /= np.sqrt(np.sum(ir ** 2))
        tail[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch], nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x + tail * wet


# ---------------------------------------------------------------------------
# Levels and files
# ---------------------------------------------------------------------------

def peak_db(x):
    return 20 * np.log10(np.abs(x).max() + 1e-12)


def to_peak(x, db):
    return x * 10 ** ((db - peak_db(x)) / 20.0)


def loudness(x):
    """Integrated loudness in LUFS (EBU R128), measured by ffmpeg."""
    err = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2",
         "-i", "-", "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode("utf-8", "replace")
    return float(json.loads(err[err.rindex("{"):])["input_i"])


def to_lufs(x, lufs, ceiling=-1.5):
    """Level to an integrated loudness without letting a peak pass `ceiling`."""
    gain = min(lufs - loudness(x), ceiling - peak_db(x))
    return x * 10 ** (gain / 20.0)


def save(name, x, quality=4):
    """game/audio/<name>: .wav as 16-bit PCM, .ogg as Vorbis."""
    dest = os.path.join(AUDIO, *name.split("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    x = np.clip(x, -1.0, 1.0)
    if name.endswith(".wav"):
        with wave.open(dest, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((x * 32767).round().astype("<i2").tobytes())
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2",
                        "-i", "-", "-c:a", "libvorbis", "-q:a", str(quality), dest],
                       input=x.astype("<f4").tobytes(), check=True)
    print("  wrote %-36s %6.2fs  peak %5.1f dBFS" % ("game/audio/" + name, len(x) / SR, peak_db(x)))


# ---------------------------------------------------------------------------
# Piano
# ---------------------------------------------------------------------------

## Salamander samples every third semitone (C, D#, F#, A) at 16 velocities;
## other notes are the nearest sample nudged by a semitone, as its own player
## does.
PIANO_NOTE = {0: "C", 3: "D#", 6: "F#", 9: "A"}
PIANO_LAYER_LEVEL = {6: 0.5, 9: 0.8, 12: 1.0, 15: 1.15}


def piano(note, held, vel=0.8, layer=None):
    """One key of the grand (MIDI `note`) held down for `held` seconds, then
    damped. `vel` (0-1) picks the velocity layer, which changes the tone as
    well as the level: v6 is a soft touch, v9 normal, v12 firm, v15 a fist."""
    if layer is None:
        layer = 6 if vel < 0.6 else 9 if vel < 0.93 else 12
    base = 3 * int(round(note / 3.0))
    name = "%s%dv%d.flac" % (PIANO_NOTE[base % 12], base // 12 - 1, layer)
    ring = 0.12 + 0.3 * min(1.0, max(0.0, (72 - note) / 36.0))  # bass strings stop slower
    x = load(fetch("piano", name), note - base, held + 7 * ring)
    t = np.arange(len(x)) / SR
    x *= np.where(t < held, 1.0, np.exp(-(t - held) / ring))[:, None]
    return x * (vel / PIANO_LAYER_LEVEL[layer])


BEAT = 0.46


def beat_time(b):
    """Seconds at beat b: steady, then a ritardando into the nineteenth note."""
    return b * BEAT + 0.014 * max(0.0, b - 15.0) ** 2


## "Roll Call": three six-note phrases that circle and never land, over IV,
## ii7 and V7 of D-flat major; the nineteenth note is the home note, low and
## warm, inside the home chord. (beat, MIDI note, length in beats, velocity)
MELODY = [
    ## 1-6: careful, someone walking into a room full of strangers
    (0, 68, 1, .74), (1, 73, 1, .80), (2, 72, .5, .72), (2.5, 68, .5, .70), (3, 70, 1, .78), (4, 65, 2, .72),
    ## 7-12: more voices, crowding in
    (6, 68, .5, .80), (6.5, 75, 1, .88), (7.5, 73, .5, .80), (8, 70, 1, .84), (9, 72, 1, .86), (10, 75, 2, .90),
    ## 13-18: tripping over each other, climbing, not quite fitting
    (12, 77, .5, .96), (12.5, 75, .5, .90), (13, 73, 1, .92), (14, 70, .5, .84), (14.5, 68, .5, .80), (15, 72, 3, .86),
    ## 19: the last note
    (18.5, 49, 5, .86),
]
## (beat, notes from the bottom up, velocity of the first): gently broken.
CHORDS = [
    (0, [42, 49, 58], .5),          # G-flat (IV)
    (6, [39, 46, 54, 61], .5),      # E-flat minor 7 (ii7)
    (12, [44, 51, 54, 60], .52),    # A-flat 7 (V7)
    (18.5, [37, 44, 53, 56], .46),  # D-flat (I), around the last note
]
CHORD_MIX = 0.6


def roll_call(upto=None, final=True):
    rng = np.random.default_rng(19)
    mel = MELODY if final else MELODY[:-1]
    if upto:
        mel = mel[:upto]
    end = max(b + l for b, _, l, _ in mel)
    keys = []  # (start s, note, held s, velocity, gain)
    for b, n, l, v in mel:
        keys.append((beat_time(b) + rng.normal(0, 0.004), n, beat_time(b + l) - beat_time(b),
                     v * (1 + rng.normal(0, 0.03)), 1.0))
    for i, (b, notes, v) in enumerate(CHORDS):
        if b >= end:
            continue
        stop = min(CHORDS[i + 1][0], end) if i + 1 < len(CHORDS) else end
        for j, n in enumerate(notes):
            s = b + 0.25 * j
            keys.append((beat_time(s) + rng.normal(0, 0.006), n, max(0.25, beat_time(stop) - beat_time(s)),
                         v * (0.84 if j else 1.0) * (1 + rng.normal(0, 0.04)), CHORD_MIX))
    out = blank(beat_time(end) + 3.0)
    for t0, n, held, v, gain in keys:
        place(out, piano(n, held, v), max(0.0, t0), gain)
    out = room(out, rt60=1.9, wet=0.3, damp=0.5)
    return to_lufs(fade(trim(out, -62), 0, 0.25), -20)


def single_key(note, held, vel, lufs):
    """One key in the hall, left to ring for `held` seconds."""
    out = blank(held + 3.0)
    place(out, piano(note, held, vel), 0.0)
    out = room(out, rt60=2.4, wet=0.35, damp=0.5)
    return to_lufs(fade(trim(out, -62), 0, 0.2), lufs)


def part_piano():
    ## Event 3: what she has so far - two phrases, stopping mid-air.
    save("roll_call_fragment.ogg", roll_call(upto=12, final=False))
    ## Event 5: all nineteen notes.
    save("roll_call.ogg", roll_call())
    ## "She played the last note one more time, just that one."
    save("roll_call_last.ogg", single_key(49, 5.5, 0.86, -21))
    ## "A. It rang out clean and bright, all the way to the back row."
    save("piano_a4.ogg", single_key(69, 3.2, 0.97, -20))
    ## "I pressed one key, very gently."
    save("piano_a4_soft.ogg", single_key(69, 2.4, 0.5, -27))


# ---------------------------------------------------------------------------
# Sound effects
# ---------------------------------------------------------------------------

def sfx_hover():
    """A light tick as the pointer crosses something."""
    x = band(trim(kenney("ui", "rollover4"), -40), lo=250)
    return to_peak(fade(x, 0, 0.015), -14)


def sfx_select():
    """A real switch, clicked."""
    out = room(trim(kenney("ui", "click4"), -45), rt60=0.25, wet=0.12)
    return to_peak(fade(trim(out, -55), 0, 0.03), -7)


def sfx_chime():
    """The school PA: "ding-dong, ding-dong" (the opening of the Westminster
    Quarters, which Japanese school chimes play) on the grand, as heard
    through a ceiling speaker in a classroom."""
    out = blank(3.6)
    for t0, n, held in ((0.0, 76, 0.9), (0.55, 72, 0.9), (1.1, 74, 0.9), (1.65, 67, 1.5)):
        place(out, piano(n, held, 0.9), t0)
    pa = band(mono(out), lo=420, hi=3600, order=3)
    pa = np.tanh(to_peak(pa, -2) * 1.8) / np.tanh(1.8)  # a cheap speaker, driven a little
    out = room(pa, rt60=0.9, wet=0.4, damp=0.6)
    return to_peak(fade(trim(out, -55), 0, 0.2), -5)


def sfx_tablets():
    """Nineteen e-Handbooks chiming at once, slightly out of step."""
    ping = band(trim(kenney("iface", "confirmation_003"), -50), lo=650)
    rng = np.random.default_rng(19)
    out = blank(1.4)
    for _ in range(19):
        x = shift(ping, rng.normal(0, 0.15))
        place(out, pan(x, rng.uniform(-0.9, 0.9)), rng.uniform(0, 0.45) ** 1.4, rng.uniform(0.35, 1.0))
    out = room(out, rt60=0.9, wet=0.3)
    return to_peak(fade(trim(out, -55), 0, 0.1), -6)


def sfx_glitch():
    """A signal tearing: Kenney's glitch bursts and scratch noise, cut up and
    stuttered."""
    bursts = [trim(kenney("iface", "glitch_%03d" % i), -50) for i in (1, 2, 3, 4)]
    scratch = [kenney("iface", "scratch_%03d" % i) for i in (1, 2, 5)]
    rng = np.random.default_rng(7)
    out = blank(0.72)
    t = 0.0
    while t < 0.6:
        if rng.random() < 0.35:
            src = scratch[rng.integers(len(scratch))]
            k = int(rng.uniform(0.03, 0.08) * SR)
            a = int(rng.integers(0, max(1, len(src) - k)))
            seg = fade(src[a:a + k], 0.002, 0.006)
        else:
            seg = bursts[rng.integers(len(bursts))]
        for _ in range(int(rng.choice([1, 1, 2, 3]))):  # stutter
            place(out, seg, t, rng.uniform(0.6, 1.0))
            t += len(seg) / SR + float(rng.choice([0.0, 0.008, 0.02]))
    return to_peak(fade(band(out, lo=120), 0, 0.05), -6)


def sfx_static():
    """A CRT monitor waking up: the power switch, the degauss thump, then a
    wash of static with mains buzz in it that settles down."""
    rng = np.random.default_rng(5)
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    hiss = band(rng.normal(0, 1, (n, 2)) * 0.6 + rng.normal(0, 1, (n, 1)), lo=300, hi=7500)
    hiss *= (1 + 0.45 * (np.sin(2 * np.pi * 60 * t) > 0.3))[:, None]  # the buzz in the hiss
    crackle = np.zeros((n, 2))
    for _ in range(70):
        a = int(rng.integers(0, n - 400))
        crackle[a:a + 400] += rng.normal(0, 1, (400, 2)) * np.exp(-np.arange(400) / 40.0)[:, None] * rng.uniform(1, 4)
    env = np.minimum(1.0, t / 0.03) * (0.35 + 0.65 * np.exp(-t / 0.45))
    out = (hiss + band(crackle, lo=900)) * env[:, None]
    out = to_peak(out, -9)
    thump = trim(kenney("impact", "impact_soft_medium_001", -5), -50)
    place(out, to_peak(band(thump, hi=400), -12), 0.0)
    place(out, to_peak(trim(kenney("ui", "switch3"), -45), -10), 0.0)
    return to_peak(fade(out, 0, 0.25), -8)


def sfx_heartbeat():
    """Two heartbeats, felt more than heard: soft body impacts, slowed down."""
    lub = trim(kenney("impact", "impact_soft_heavy_003", -6), -50)
    dub = trim(kenney("impact", "impact_soft_medium_002", -4), -50)
    out = blank(1.6)
    for t0, gain in ((0.0, 1.0), (0.78, 0.85)):
        place(out, lub, t0, gain)
        place(out, dub, t0 + 0.23, gain * 0.55)
    return to_peak(fade(band(out, hi=220), 0, 0.1), -2)


def slam_dry():
    """A hand slammed flat on a desk: wood, body, the desk boards."""
    out = blank(0.4)
    place(out, trim(kenney("impact", "impact_wood_heavy_000"), -50), 0.0)
    place(out, trim(kenney("impact", "impact_punch_heavy_000"), -50), 0.0, 0.8)
    place(out, trim(kenney("impact", "impact_plank_medium_001"), -50), 0.003, 0.5)
    return out


def sfx_slam():
    """The stamp: title cards, bond-ups, a bullet hitting home."""
    out = room(slam_dry(), rt60=0.7, wet=0.25)
    return to_peak(fade(trim(out, -55), 0, 0.08), -1.5)


def sfx_doom():
    """The headmaster arrives: the slam, plus a fist on the lowest keys of the
    grand (A, C, E-flat, F-sharp - a diminished chord) left to ring."""
    out = blank(2.6)
    place(out, to_peak(slam_dry(), -3), 0.0)
    for n in (21, 24, 27, 30, 33):
        place(out, piano(n, 1.5, 1.0, layer=15), 0.004, 0.32)
    out = room(out, rt60=1.6, wet=0.3, damp=0.5)
    return to_peak(fade(trim(out, -55), 0, 0.3), -1)


SFX = [
    ("sfx_hover", sfx_hover), ("sfx_select", sfx_select), ("sfx_chime", sfx_chime),
    ("sfx_tablets", sfx_tablets), ("sfx_glitch", sfx_glitch), ("sfx_static", sfx_static),
    ("sfx_heartbeat", sfx_heartbeat), ("sfx_slam", sfx_slam), ("sfx_doom", sfx_doom),
]


def part_sfx():
    for name, make in SFX:
        save(name + ".wav", make())


# ---------------------------------------------------------------------------
# Music
# ---------------------------------------------------------------------------

## (file in game/audio/, source file in tannerhelland/free-music): the best
## copy the repository has (FLAC, else OGG, else MP3), levelled together.
MUSIC = [
    ("music/syntheticity.ogg", "ogg/Syntheticity.ogg"),            # title screen
    ("music/honky_tonk_villain.ogg", "ogg/Honky-Tonk Villain.ogg"),  # PROCTOR
    ("music/daybreak.ogg", "flac/Daybreak.flac"),                  # Free Time
    ("music/ominosity.ogg", "mp3/Ominosity.mp3"),                  # the motive
]


def part_music():
    for dest, src in MUSIC:
        x = fade(trim(load(fetch("music", src)), -60), 0.01, 0.05)
        save(dest, to_lufs(x, -18), quality=4)


# ---------------------------------------------------------------------------
# Text blips
# ---------------------------------------------------------------------------

## voice: (Kenney UI click, semitones, gap s, pitch spread, level, low-pass Hz)
VOICES = {
    "high": ("click4", 4, 0.062, 3, 0.9, None),
    "mid": ("click4", 0, 0.066, 3, 0.9, None),
    "low": ("click4", -4, 0.070, 2, 1.0, None),
    "deep": ("click1", -3, 0.074, 2, 1.0, 3000),
    "soft": ("rollover4", 0, 0.088, 2, 0.8, 3500),
    "player": ("rollover4", -3, 0.070, 2, 0.6, 4000),
    "robot": ("click3", -2, 0.060, 5, 0.7, None),
}


def blip_loop(src, semis, gap, spread, level, lowpass, total=1.8):
    rng = np.random.default_rng(11)
    click = trim(kenney("ui", src), -45)
    if lowpass:
        click = band(click, hi=lowpass)
    out = blank(total)
    ## A little contour so it sounds like a sentence, not a metronome.
    steps = [0, 2, 1, 3, 1, 0, 2, -1, 1, 0, 3, 2, 0, 1, -1, 2]
    t, i = 0.0, 0
    while t < total - 0.08:
        x = shift(click, semis + steps[i % len(steps)] * spread / 3.0 + rng.uniform(-0.3, 0.3))
        place(out, x, t, rng.uniform(0.8, 1.0))
        t += gap * rng.uniform(0.85, 1.25) + (gap * 0.9 if i % 5 == 4 else 0.0)  # word breaks
        i += 1
    return to_peak(out, -9 + 20 * np.log10(level))


def part_blips():
    for name, v in VOICES.items():
        save("blip_%s.ogg" % name, blip_loop(*v), quality=3)


PARTS = {"piano": part_piano, "sfx": part_sfx, "music": part_music, "blips": part_blips}


def main(names):
    names = names or list(PARTS)
    unknown = [n for n in names if n not in PARTS]
    if unknown:
        sys.exit("unknown part %s - choose from: %s" % (", ".join(unknown), " ".join(PARTS)))
    for n in names:
        print(n)
        PARTS[n]()


if __name__ == "__main__":
    main(sys.argv[1:])
