#!/usr/bin/env python3
"""
Procedural audio for REBOOT: Last Class Standing.

    python3 tools/make_audio.py

  * Text blips - one looping "chatter" file per voice type, played while a
    line types out (characters.rpy picks the voice for each speaker). Swap
    any file for a recorded one with the same name.
  * Kaede's route - "Roll Call", the piece she writes: nineteen notes, one for
    each student, that only resolve on the last one. A fragment of it (the
    unfinished version), the full piece, and a single tuned A.

Writes OGG Vorbis into game/audio/ (needs numpy and ffmpeg with libvorbis).
"""
import os
import subprocess
import tempfile
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO = os.path.join(ROOT, "game", "audio")
RATE = 32000
rng = np.random.default_rng(19)


def write_ogg(name, samples, quality=4):
    """Normalise to -3 dBFS and encode game/audio/<name>.ogg."""
    peak = np.max(np.abs(samples)) or 1.0
    pcm = (samples / peak * 0.708 * 32767).astype(np.int16)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        dest = os.path.join(AUDIO, name + ".ogg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis",
                        "-q:a", str(quality), dest], check=True)
    print("wrote", os.path.relpath(dest, ROOT), "%.1fs" % (len(samples) / RATE))


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


# ---------------------------------------------------------------------------
# Text blips
# ---------------------------------------------------------------------------

## voice: (base pitch Hz, wave, blip length s, gap s, pitch spread semitones, level)
VOICES = {
    "high":   (760, "tri", 0.030, 0.062, 3, 0.9),
    "mid":    (540, "tri", 0.032, 0.066, 3, 0.9),
    "low":    (350, "tri", 0.036, 0.070, 2, 1.0),
    "deep":   (220, "saw", 0.040, 0.074, 2, 0.8),
    "soft":   (620, "sine", 0.034, 0.088, 2, 0.8),
    "player": (450, "sine", 0.030, 0.070, 2, 0.6),
    "robot":  (270, "square", 0.034, 0.060, 5, 0.55),
}


def osc(kind, f, t):
    ph = (f * t) % 1.0
    if kind == "sine":
        return np.sin(2 * np.pi * f * t)
    if kind == "tri":
        return 0.7 * (4 * np.abs(ph - 0.5) - 1) + 0.3 * np.sin(2 * np.pi * f * t)
    if kind == "saw":
        return 0.5 * (2 * ph - 1) + 0.5 * np.sin(2 * np.pi * f * t)
    return np.sign(np.sin(2 * np.pi * f * t)) * 0.6


def blip_loop(name, base, kind, length, gap, spread, level, total=1.8):
    out = np.zeros(int(total * RATE))
    t0 = 0.0
    ## A little contour so it sounds like a sentence, not a metronome.
    steps = [0, 2, 1, 3, 1, 0, 2, -1, 1, 0, 3, 2, 0, 1, -1, 2]
    i = 0
    while t0 + length < total - 0.02:
        semis = steps[i % len(steps)] * spread / 3.0 + rng.uniform(-0.3, 0.3)
        f = base * 2 ** (semis / 12.0)
        n = int(length * RATE)
        t = np.arange(n) / RATE
        env = np.minimum(1.0, t / 0.002) * np.exp(-t / (length * 0.45))
        s = osc(kind, f, t) * env * level
        if kind == "square":
            s = np.round(s * 6) / 6  # a touch of bitcrush for the headmaster
        a = int(t0 * RATE)
        out[a:a + n] += s
        t0 += length + gap * rng.uniform(0.85, 1.25)
        ## Word breaks.
        if i % 5 == 4:
            t0 += gap * 0.9
        i += 1
    write_ogg("blip_" + name, out, quality=3)


# ---------------------------------------------------------------------------
# Piano
# ---------------------------------------------------------------------------

def piano_note(f, dur, vel=1.0):
    """A soft grand-piano-ish tone: inharmonic partials, two detuned strings,
    faster decay for higher partials, a felt-hammer thump, damper release."""
    tail = 1.4
    n = int((dur + tail) * RATE)
    t = np.arange(n) / RATE
    s = np.zeros(n)
    B = 0.00018
    tau = 1.9 * (261.6 / f) ** 0.45
    for k in range(1, 11):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > RATE / 2.2:
            break
        amp = np.exp(-0.42 * (k - 1)) * (1.0 if k != 2 else 0.8)
        dk = tau / (1 + 0.55 * (k - 1))
        for det in ((-0.0007, 0.0007) if k <= 4 else (0.0,)):
            s += amp * np.sin(2 * np.pi * fk * (1 + det) * t + rng.uniform(0, 6.28)) * np.exp(-t / dk)
    att = np.minimum(1.0, t / 0.004)
    ## Damper: once the key is released the note dies away quickly.
    rel = np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.22))
    hammer = rng.normal(0, 1, n) * np.exp(-t / 0.004) * 0.08
    hammer = np.convolve(hammer, np.ones(8) / 8, mode="same")
    return (s * att * rel + hammer) * vel


def reverb(x, seconds=1.8, wet=0.22):
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    ir = rng.normal(0, 1, n) * np.exp(-t / 0.42)
    ir = np.convolve(ir, np.ones(24) / 24, mode="same")  # darken it
    ir /= np.sqrt(np.sum(ir ** 2))
    size = len(x) + n
    nfft = 1 << (size - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x)]
    return x * (1 - wet) + y * wet * 2.2


def render(events, total):
    """events: (start_beat, midi, length_beats, velocity)"""
    beat = 0.46
    out = np.zeros(int((total * beat + 2.5) * RATE))
    for start, note, length, vel in events:
        s = piano_note(midi(note), length * beat, vel)
        a = int(start * beat * RATE)
        out[a:a + len(s)] += s[:len(out) - a]
    return reverb(out)


## "Roll Call": three six-note phrases that circle and never land, over IV,
## ii7 and V7, then the nineteenth note resolves to the tonic (D-flat major).
DB = 61
MELODY = [
    ## phrase 1 - careful, someone walking into a room of strangers
    (0, 68, 1), (1, 73, 1), (2, 72, 0.5), (2.5, 68, 0.5), (3, 70, 1), (4, 65, 2),
    ## phrase 2 - more voices, crowding in
    (6, 68, 0.5), (6.5, 75, 1), (7.5, 73, 0.5), (8, 70, 1), (9, 72, 1), (10, 75, 2),
    ## phrase 3 - tripping over each other, climbing, not quite fitting
    (12, 77, 0.5), (12.5, 75, 0.5), (13, 73, 1), (14, 70, 0.5), (14.5, 68, 0.5), (15, 72, 3),
    ## 19 - the last note
    (18.5, 73, 5),
]
CHORDS = [
    (0, [42, 49, 58]),          # G-flat (IV)
    (6, [39, 46, 54, 61]),      # E-flat minor 7 (ii7)
    (12, [44, 51, 54, 60]),     # A-flat 7 (V7)
    (18.5, [37, 44, 53, 56]),   # D-flat (I)
]


def roll_call(upto=None, final=True):
    ev = [ ]
    mel = MELODY if final else MELODY[:-1]
    if upto is not None:
        mel = mel[:upto]
    end = max(s + l for s, _, l in mel)
    for s, n, l in mel:
        ev.append((s, n, l, 0.9 if n != 73 or s < 18 else 1.0))
    for i, (s, notes) in enumerate(CHORDS):
        if s >= end:
            continue
        nxt = CHORDS[i + 1][0] if i + 1 < len(CHORDS) else s + 5
        span = min(nxt, end) - s
        ## gently broken chord, low and quiet under the melody
        for j, n in enumerate(notes):
            ev.append((s + j * 0.25, n, max(0.5, span - j * 0.25), 0.42 if j else 0.5))
    return render(ev, end)


def main():
    os.makedirs(AUDIO, exist_ok=True)
    for name, v in VOICES.items():
        blip_loop(name, *v)
    write_ogg("piano_a4", render([(0, 69, 3, 1.0)], 3))
    ## Event 3: what she has so far - two phrases, stopping mid-air.
    write_ogg("roll_call_fragment", roll_call(upto=12, final=False))
    ## Event 5: all nineteen notes.
    write_ogg("roll_call", roll_call())


if __name__ == "__main__":
    main()
