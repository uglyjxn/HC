"""Komponiert und rendert die Musik von "Die dreizehnte Stunde".

Alles in d-Moll und aus einem Motiv (A D E F). Jedes Stück besteht aus gleich langen
Spuren, die im Spiel gemeinsam laufen und ein- und ausgeblendet werden (scripts: autoload/sound.gd).

  court_a / court_b   Titelbild: nur a (Spieluhr, Streicher). Glockenturm: dazu b (Gitarre, Cello, Geige)
  night_a / night_b   Lauf durch die Stadt im 13/8-Takt. Ruhe: nur a. Kampf: dazu b
  severin_a / _b      Domtor, 4/4. Ab der zweiten Phase kommt b dazu
  sting_*             kurze Signale

Aufruf: python3 tools/sound/music.py [Stück ...]
Braucht: numpy, scipy, soundfile, mido, pyloudnorm, fluidsynth und das Soundfont
MuseScore_General (Debian/Ubuntu: musescore-general-soundfont, MIT-Lizenz).
"""
import subprocess
import sys
import tempfile
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import mido
import numpy as np
import pyloudnorm
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100
FONT = "/usr/share/sounds/sf3/MuseScore_General_Full.sf3"
OUT = Path(__file__).resolve().parents[2] / "assets" / "music"
TAIL = 6.0

# GM-Programme
CELESTA, BOX, BELLS, DULCIMER, ORGAN, GUITAR = 8, 10, 14, 15, 19, 24
VIOLIN, CELLO, BASS, TREMOLO, PIZZ, HARP, TIMPANI = 40, 42, 43, 44, 45, 46, 47
STRINGS, CHOIR, TROMBONE, HORN, HARPSI, TAIKO, TOM = 48, 52, 57, 60, 6, 116, 117
DRUMS = -1

NAMES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def pitch(name):
    """'Bb4' -> 70, 'C#5' -> 73"""
    p = NAMES[name[0]]
    for c in name[1:-1]:
        p += {"#": 1, "b": -1}[c]
    return p + 12 * (int(name[-1]) + 1)


CHORDS = {
    "Dm": (2, (0, 3, 7)), "F": (5, (0, 4, 7)), "Bb": (10, (0, 4, 7)), "C": (0, (0, 4, 7)),
    "Gm": (7, (0, 3, 7)), "A": (9, (0, 4, 7)), "A7": (9, (0, 4, 7, 10)), "Eb": (3, (0, 4, 7)),
    "Em7b5": (4, (0, 3, 6, 10)), "D": (2, (0, 4, 7)), "G": (7, (0, 4, 7)), "Am": (9, (0, 3, 7)),
    "Dm/C": (2, (0, 3, 7)), "Dm/F": (2, (0, 3, 7)),
}


def root(chord, low):
    """Basston, möglichst nah über low."""
    pc = NAMES[chord.split("/")[1]] if "/" in chord else CHORDS[chord][0]
    return low + (pc - low) % 12


def voicing(chord, low, count):
    """Akkordtöne aufwärts ab low."""
    base, steps = CHORDS[chord]
    tones = {(base + s) % 12 for s in steps}
    return [p for p in range(low, low + 40) if p % 12 in tones][:count]


def smooth(chords, low, high, count=3):
    """Lagen mit kleinen Schritten, damit Flächen nicht springen."""
    out, last = [], None
    for c in chords:
        base, steps = CHORDS[c]
        tones = {(base + s) % 12 for s in steps}
        pool = [p for p in range(low, high + 1) if p % 12 in tones]
        options = [pool[i:i + count] for i in range(len(pool) - count + 1)]
        options = [o for o in options if len({p % 12 for p in o}) == count]
        last = min(options, key=lambda o: abs(sum(o) / count - (low + high) / 2) * .3 + (sum(abs(a - b) for a, b in zip(o, last)) if last else 0))
        out.append(last)
    return out


class Part:
    def __init__(self, program, gain=0.0, pan=0.0, wet=.25, lo=None, hi=None, loose=.008, legato=1.0):
        self.program, self.gain, self.pan, self.wet = program, gain, pan, wet
        self.lo, self.hi, self.loose, self.legato = lo, hi, loose, legato
        self.notes = []

    def add(self, at, length, p, vel):
        self.notes.append((at, length, pitch(p) if isinstance(p, str) else int(p), vel))
        return self

    def line(self, at, text, vel=80, shift=0):
        """'A4:1 D5:1.5 -:2' hintereinander"""
        for word in text.split():
            name, length = word.split(":")
            length = float(length)
            if name != "-":
                self.add(at, length, pitch(name) + shift, vel)
            at += length
        return self


def render(part, bpm, seconds, rng):
    """Eine Stimme durch das Soundfont, ohne dessen Hall."""
    tpq = 960
    mid = mido.MidiFile(ticks_per_beat=tpq)
    track = mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
    channel = 9 if part.program == DRUMS else 0
    if channel == 0:
        track.append(mido.Message("program_change", program=part.program, channel=0))
    events = []
    beat = 60 / bpm
    for at, length, p, vel in part.notes:
        start = max(0, at + rng.normal(0, part.loose) / beat)
        v = int(np.clip(vel + rng.normal(0, 4), 8, 124))
        events.append((start, 1, p, v))
        events.append((start + max(.05, length * part.legato), 0, p, 0))
    now = 0
    for at, on, p, v in sorted(events, key=lambda e: (e[0], e[1])):
        tick = int(at * tpq)
        track.append(mido.Message("note_on" if on else "note_off", note=p, velocity=v, time=tick - now, channel=channel))
        now = tick
    with tempfile.TemporaryDirectory() as tmp:
        mid.save(f"{tmp}/a.mid")
        subprocess.run(["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.5", "-r", str(SR), "-O", "float", "-T", "wav",
                        "-F", f"{tmp}/a.wav", FONT, f"{tmp}/a.mid"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, _ = sf.read(f"{tmp}/a.wav", always_2d=True)
    n = int((seconds + TAIL) * SR)
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


def hall(rng, seconds=2.8):
    """Kirchenhall: dichtes Rauschen, Höhen klingen früher ab."""
    t = np.arange(int(seconds * SR)) / SR
    ir = np.zeros((len(t), 2))
    for lo, hi, decay in [(120, 500, 1), (500, 2000, .8), (2000, 6000, .45)]:
        band = sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), rng.standard_normal((len(t), 2)), axis=0)
        ir += band * np.exp(-6.9 * t / (seconds * decay))[:, None]
    pre = int(.022 * SR)
    ir = np.concatenate([np.zeros((pre, 2)), ir])
    return ir / np.sqrt(np.sum(ir ** 2, axis=0))


def mixdown(parts, bpm, beats, name, wrap=True):
    rng = np.random.default_rng(zlib.crc32(name.encode()))
    seconds = beats * 60 / bpm
    ir = hall(rng)
    seeds = [np.random.default_rng(rng.integers(1 << 31)) for _ in parts]
    with ThreadPoolExecutor(4) as pool:
        raws = list(pool.map(lambda a: render(a[0], bpm, seconds, a[1]), zip(parts, seeds)))
    n = int((seconds + TAIL) * SR)
    dry, send = np.zeros((n, 2)), np.zeros((n, 2))
    for part, x in zip(parts, raws):
        # Jede Stimme zuerst auf gleiche Lautheit, dann gain. So zählt nur, was hier steht.
        if part.lo: x = sosfilt(butter(2, part.lo, "high", fs=SR, output="sos"), x, axis=0)
        if part.hi: x = sosfilt(butter(1, part.hi, "low", fs=SR, output="sos"), x, axis=0)
        level = pyloudnorm.Meter(SR).integrated_loudness(x)
        x = x * 10 ** ((-24 - level + part.gain) / 20)
        angle = (part.pan + 1) * np.pi / 4
        x = (x * .6 + x[:, ::-1] * .4) * np.array([np.cos(angle), np.sin(angle)]) * np.sqrt(2)
        dry += x
        send += x * part.wet
    wet = np.stack([fftconvolve(send[:, c], ir[:, c])[:n] for c in range(2)], 1)
    out = dry + wet * 1.6
    # Etwas Glanz, das Soundfont klingt dumpf.
    out += .6 * sosfilt(butter(1, 3000, "high", fs=SR, output="sos"), out, axis=0)
    out = sosfilt(butter(2, 30, "high", fs=SR, output="sos"), out, axis=0)
    end = int(round(seconds * SR))
    if wrap:
        # Ausklang auf den Anfang legen: Die Schleife geht ohne Loch weiter.
        tail = out[end:]
        out = out[:end].copy()
        out[:len(tail)] += tail
    else:
        k = int(1.2 * SR)
        out[-k:] *= np.linspace(1, 0, k)[:, None]
    return out


def finish(stems, target):
    """Lautheit über die Summe aller Spuren einstellen, Spitzen weich begrenzen."""
    total = sum(stems.values())
    gain = 10 ** ((target - pyloudnorm.Meter(SR).integrated_loudness(total)) / 20)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, x in stems.items():
        x = x * gain
        x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .35 * np.tanh((np.abs(x) - .6) / .35)), x)
        # In Blöcken schreiben: libsndfile stürzt bei langen Vorbis-Dateien in einem Rutsch ab.
        with sf.SoundFile(OUT / f"{name}.ogg", "w", SR, 2, format="OGG", subtype="VORBIS") as f:
            for i in range(0, len(x), SR):
                f.write(x[i:i + SR])
        print(f"{name}: {len(x) / SR:.2f} s, {pyloudnorm.Meter(SR).integrated_loudness(x):.1f} LUFS, Spitze {np.max(np.abs(x)):.2f}")


# --- Titel und Glockenturm: langsamer Walzer ------------------------------
def court():
    bpm = 84
    A1 = ["Dm", "Dm/C", "Bb", "A7", "Gm", "Dm/F", "Em7b5", "A"]
    A2 = ["Dm", "C", "Bb", "F", "Gm", "Dm/F", "A7", "Dm"]
    B = ["F", "C", "Gm", "Dm", "Bb", "F", "Em7b5", "A7"]
    I = ["Dm", "Gm", "Dm", "A", "Bb", "Gm", "A", "A7"]
    chords = I + A1 + A2 + B + A2
    m1 = "A4:1 D5:1 E5:1 F5:2 E5:1 D5:1.5 C5:.5 Bb4:1 A4:2 C#5:1 D5:1 Bb4:1 G4:1 A4:2 F4:1 G4:1 Bb4:1 D5:1 C#5:3"
    m2 = "A4:1 D5:1 E5:1 G5:2 E5:1 F5:1.5 E5:.5 D5:1 C5:2 A4:1 Bb4:1 D5:1 G5:1 F5:1 E5:1 D5:1 E5:1 C#5:1 E5:1 D5:3"
    mb = "C5:1 F5:1 A5:1 G5:2 E5:1 G5:1 F5:.5 D5:.5 Bb4:1 A4:3 Bb4:1 D5:1 F5:1 F5:1 C5:1 A4:1 G4:1 Bb4:1 E5:1 E5:1.5 D5:.5 C#5:1"
    intro = "D5:3 -:3 A4:1 D5:1 F5:1 E5:3 -:3 Bb4:1 D5:1 G5:1 E5:3 -:3"

    pad = Part(STRINGS, -4, 0, .5, 140, 3800, legato=1.04)
    low = Part(CELLO, -7, -.1, .4, None, 1500, legato=1.02)
    box = Part(BOX, -3, .25, .55, 300)
    bells = Part(BELLS, -8, -.35, .8, 100, 3000)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 53, 72))):
        for p in v: pad.add(i * 3, 3, p, 46 + (8 if 24 <= i < 32 else 0))
        low.add(i * 3, 3, root(c, 36), 52)
    box.line(0, intro, 72, 12)
    # Die Spieluhr führt nur stellenweise, sonst tropft sie Akkordtöne.
    box.line(16 * 3, m2, 66, 12)
    box.line(32 * 3, m2, 70, 12)
    for i in list(range(8, 16)) + list(range(24, 32)):
        v = voicing(chords[i], 74, 4)
        for k, j in enumerate([0, 2, 1] if i % 2 == 0 else [2, 1, 3]):
            if (i + k) % 4 != 3: box.add(i * 3 + k, 1, v[j % len(v)], 50)
    for bar in (0, 8, 16, 24, 32):
        bells.add(bar * 3, 3, "D4", 60)
    bells.add(7 * 3, 3, "A3", 48)

    guitar = Part(GUITAR, -2, -.3, .25, 90)
    cello = Part(CELLO, 1, .12, .45, 80, 5500, legato=1.03)
    violin = Part(VIOLIN, -5, .4, .55, 250, 5000, legato=1.03)
    pizz = Part(PIZZ, -5, 0, .35, None, 2500)
    for i, c in enumerate(chords):
        v = voicing(c, 50, 5)
        shape = [0, 2, 3, 4, 3, 2] if i % 2 == 0 else [1, 3, 4, 2, 3, 2]
        guitar.add(i * 3, 2.8, root(c, 40), 70)
        for k, j in enumerate(shape):
            if k or i % 2: guitar.add(i * 3 + k * .5, 1.2, v[min(j, len(v) - 1)], 54 + (8 if k in (2, 4) else 0))
        pizz.add(i * 3, 1, root(c, 38), 66)
    cello.line(8 * 3, m1, 78, -12)
    cello.line(16 * 3, m2, 84, -12)
    violin.line(24 * 3, mb, 78)
    cello.line(32 * 3, m2, 86, -12)
    # Zweite Stimme der Geige zum Schluss, meist eine Terz höher
    violin.line(32 * 3, "F5:3 G5:3 A5:2 F5:1 F5:3 D5:2 Bb5:1 A5:3 G5:2 E5:1 F5:3", 62)
    beats = len(chords) * 3
    finish({"court_a": mixdown([pad, low, box, bells], bpm, beats, "court_a"),
            "court_b": mixdown([guitar, cello, violin, pizz], bpm, beats, "court_b")}, -19)


# --- Die Nacht: 13/8 = 3+3+3+2+2, eine Achtel ist ein Schlag ---------------
def night():
    bpm = 288
    n = 13
    S1 = ["Dm", "Dm", "Bb", "C", "Dm", "Dm", "Gm", "A"]
    S2 = ["Dm", "C", "Bb", "A", "Dm", "C", "Gm", "A"]
    S3 = ["F", "C", "Gm", "Dm", "Bb", "F", "Gm", "A"]
    S4 = ["Dm", "Dm", "Eb", "Eb", "Dm", "Dm", "Bb", "A"]
    chords = S1 + S2 + S3 + S4
    starts = [0, 3, 6, 9, 11]
    m2 = ("D5:3 A5:3 G5:3 F5:2 E5:2 E5:3 C5:3 G5:3 F5:2 E5:2 D5:3 F5:3 Bb5:3 A5:2 G5:2 A5:3 E5:3 C#5:3 E5:2 A4:2 "
          "D5:6 F5:3 E5:2 D5:2 C5:6 E5:3 G5:4 Bb5:3 A5:3 G5:3 F5:2 D5:2 E5:9 C#5:4")
    m3 = ("A5:6 C6:3 A5:2 F5:2 G5:9 E5:2 G5:2 Bb5:6 A5:3 G5:2 D5:2 F5:9 E5:2 D5:2 "
          "D5:3 F5:3 D5:3 Bb4:2 D5:2 C5:3 F5:3 A5:3 G5:2 F5:2 G5:6 Bb5:3 A5:2 G5:2 A5:9 G5:2 E5:2")

    pad = Part(STRINGS, -5, 0, .55, 130, 3000, legato=1.03)
    drone = Part(BASS, -5, 0, .3, None, 900, legato=1.02)
    guitar = Part(GUITAR, 0, -.3, .3, 100)
    harp = Part(HARP, -4, .35, .5, 200)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 50, 69))):
        t = i * n
        for p in v: pad.add(t, n, p, 48)
        drone.add(t, n, root(c, 28), 62)
        g = voicing(c, 50, 6)
        guitar.add(t, 5, root(c, 40), 72)
        for k, j in {2: 1, 3: 2, 5: 3, 6: 4, 8: 3, 9: 2, 11: 3}.items():
            guitar.add(t + k, 3, g[j], 60 if k in starts else 48)
        if i % 2 == 1:
            h = voicing(c, 69, 5)
            for k, j in zip(starts, [4, 3, 2, 1, 0]): harp.add(t + k, 4, h[j], 50)

    low = Part(CELLO, 0, -.2, .15, None, 3500, legato=.55)
    spicc = Part(STRINGS, -3, .15, .2, 150, 5000, legato=.4)
    bass = Part(BASS, -1, 0, .1, None, 1400, legato=.7)
    dulcimer = Part(DULCIMER, 0, .35, .25, 250)
    violin = Part(VIOLIN, 1, -.05, .4, 250, 5500, legato=1.02)
    horn = Part(HORN, -4, -.3, .5, 100, 3000, legato=1.0)
    taiko = Part(TAIKO, 1, 0, .3, 45, 4500)
    toms = Part(TOM, -3, .25, .3, 60, 5000)
    perc = Part(DRUMS, -8, -.25, .2, 400, 9000)
    choir = Part(CHOIR, -4, 0, .6, 150, 4000, legato=1.02)
    riff = [0, 2, 3, 0, 3, 4, 0, 2, 3, 4, 3, 2, 1]
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 50, 69))):
        t, part = i * n, i // 8
        r = root(c, 38)
        fifth = r + (6 if c == "Em7b5" else 7)
        for k, p in enumerate([r, r, fifth, r, r, fifth + 5, r, r, fifth, r, fifth, r, fifth]):
            low.add(t + k, 1, p, 96 if k in starts else 68)
        for k in starts: bass.add(t + k, 1.6, root(c, 28), 92 if k == 0 else 78)
        s = voicing(c, 57, 5)
        for k in range(n):
            # In der Melodie nur die Betonungen, damit Platz bleibt
            if part in (0, 3) or k in starts:
                spicc.add(t + k, 1, s[riff[k] % len(s)], 88 if k in starts else 58)
        if part in (0, 2):
            d = voicing(c, 62, 5)
            for k in range(n):
                if k not in (1, 7) or i % 2: dulcimer.add(t + k, 2, d[riff[k]], 90 if k in starts else 62)
        # Trommeln: 3+3+3+2+2, alle vier Takte ein Wirbel
        fill = i % 4 == 3
        for k, vel in zip(starts, [116, 84, 100, 90, 96]): taiko.add(t + k, 2, 41 if k in (0, 6) else 48, vel)
        for k in ([2, 5, 8, 10, 12] if not fill else [2, 4, 5, 7, 8, 9, 10, 11, 12]):
            toms.add(t + k, 1, 48 + (k * 5) % 12, 60 + (k * 3 if fill else 0))
        for k in range(n):
            perc.add(t + k, .5, 54 if k in starts else 70, 74 if k in starts else 46)
        if i % 8 == 0: perc.add(t, 8, 49, 74)
        if part in (2, 3):
            for p in v: choir.add(t, n, p + (12 if part == 3 else 0), 62)
        if part == 3 and i % 2 == 0:
            horn.line(t, "D4:9 E4:2 F4:2" if c == "Dm" else ("Eb4:9 F4:2 G4:2" if c == "Eb" else "F4:9 E4:2 D4:2"), 88)
    violin.line(8 * n, m2, 88)
    dulcimer.line(8 * n, m2, 78)
    violin.line(16 * n, m3, 94)
    horn.line(16 * n, m3, 74, -12)
    beats = len(chords) * n
    finish({"night_a": mixdown([pad, drone, guitar, harp], bpm, beats, "night_a"),
            "night_b": mixdown([low, spicc, bass, dulcimer, violin, horn, taiko, toms, perc, choir], bpm, beats, "night_b")}, -17)


# --- Severin: schnelle Orgel über Pauken ----------------------------------
def severin():
    bpm = 150
    T = ["Dm", "Bb", "Gm", "A", "Dm", "Bb", "Em7b5", "A"]
    K = ["Dm", "Dm", "Eb", "Eb", "Gm", "Bb", "A", "A"]
    chords = ["Dm", "Dm", "Bb", "A", "Dm", "Dm", "Eb", "A"] + T + T + K + ["F", "C", "Gm", "Dm", "Bb", "Gm", "A", "A7"]
    theme = ("D5:1.5 E5:.5 F5:2 D5:1.5 C5:.5 Bb4:2 G4:1 Bb4:1 D5:1 G5:1 E5:2 C#5:2 "
             "A4:1 D5:1 E5:1 F5:1 F5:1.5 G5:.5 F5:1 D5:1 E5:1 G5:1 Bb5:2 A5:3 C#5:1")
    last = ("C5:1 F5:1 A5:2 G5:1.5 F5:.5 E5:2 D5:1 G5:1 Bb5:2 A5:2 F5:2 "
            "F5:1.5 G5:.5 F5:1 D5:1 Bb5:1.5 A5:.5 G5:2 A5:2 E5:2 G5:2 E5:1 C#5:1")
    organ = Part(ORGAN, 0, 0, .55, 120, 6000, legato=.85)
    pedal = Part(ORGAN, -3, 0, .4, None, 1200, legato=.98)
    harpsi = Part(HARPSI, -5, .35, .2, 300)
    low = Part(STRINGS, -1, -.2, .2, None, 3500, legato=.45)
    lead = Part(TROMBONE, 0, -.15, .4, 80, 4200, legato=.95)
    high = Part(STRINGS, -1, .2, .4, 250, 6000, legato=1.0)
    timp = Part(TIMPANI, -1, .1, .4, 40, 4000)
    taiko = Part(TAIKO, 1, 0, .25, 38, 4000)
    for i, c in enumerate(chords):
        t, part = i * 4, i // 8
        v = voicing(c, 62, 6)
        shape = [0, 2, 1, 3, 2, 4, 3, 1] if i % 2 == 0 else [4, 2, 3, 1, 2, 0, 1, 3]
        quiet = part in (1, 4)
        for k in range(16):
            if quiet and k % 4 == 1: continue
            (organ if not quiet or k % 2 == 0 else harpsi).add(t + k * .25, .25, v[min(shape[k % 8], len(v) - 1)] + (12 if part == 0 and i >= 4 else 0), 84 if k % 4 == 0 else 62)
            harpsi.add(t + k * .25, .25, v[min(shape[k % 8], len(v) - 1)], 76 if k % 4 == 0 else 56)
        pedal.add(t, 4, root(c, 36), 80)
        r = root(c, 38)
        for k in range(8): low.add(t + k * .5, .5, r + (12 if k in (3, 6) else 0), 98 if k in (0, 3, 6) else 74)
        for at, vel in [(0, 104), (1.5, 78), (3, 90)]: timp.add(t + at, 1, root(c, 38) if c != "Eb" else 39, vel)
        if i % 4 == 3:
            for k in range(8): timp.add(t + 2 + k * .25, .25, 45, 60 + k * 7)
        for at, vel in [(0, 112), (1.5, 88), (2, 72), (3, 100), (3.5, 70)]: taiko.add(t + at, 1, 43, vel)
    lead.line(32, theme, 96, -12)
    lead.line(64, theme, 100, -12)
    high.line(64, theme, 88)
    high.line(128, last, 96)
    lead.line(128, last, 96, -12)
    lead.line(96, "D4:6 F4:2 Eb4:6 G4:2 G4:4 F4:4 E4:4 C#4:4", 96)

    choir = Part(CHOIR, 2, 0, .6, 150, 5000, legato=1.0)
    bells = Part(BELLS, -3, .3, .7, 100, 4500)
    runs = Part(VIOLIN, -4, -.35, .3, 300, 6500, legato=.6)
    trem = Part(TREMOLO, -3, .3, .35, 200, 5000)
    drums = Part(TAIKO, 2, -.1, .3, 38, 5000)
    cymbal = Part(DRUMS, -8, .15, .3, 300, 9000)
    horn = Part(HORN, -1, -.3, .45, 90, 3500)
    scale = [74, 76, 77, 79, 81, 82, 85, 86]
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 60, 77))):
        t = i * 4
        for p in v:
            choir.add(t, 2.5, p, 96)
            choir.add(t + 3, 1, p, 88)
            trem.add(t, 4, p + 12, 66)
        for p in voicing(c, 50, 2): horn.add(t, 3.6, p, 84)
        if i % 2 == 0: bells.add(t, 4, 62 if c in ("Dm", "Bb", "Gm") else root(c, 57), 88)
        if i % 4 in (1, 3):
            up = i % 4 == 1
            tones = [p - (1 if c == "Eb" and p % 12 == 4 else 0) for p in scale]
            for k in range(8): runs.add(t + 2 + k * .25, .25, tones[k if up else 7 - k], 70 + k * 3)
        for k in range(16):
            if k in (0, 3, 4, 6, 8, 10, 11, 12, 14, 15): drums.add(t + k * .25, .5, 48 if k % 4 else 41, 108 if k % 4 == 0 else 72)
        if i % 4 == 0: cymbal.add(t, 4, 49, 92)
        for k in range(8): cymbal.add(t + k * .5, .4, 54, 78 if k % 2 else 56)
    beats = len(chords) * 4
    finish({"severin_a": mixdown([organ, pedal, harpsi, low, lead, high, timp, taiko], bpm, beats, "severin_a"),
            "severin_b": mixdown([choir, bells, runs, trem, drums, cymbal, horn], bpm, beats, "severin_b")}, -16)


# --- Kurze Signale --------------------------------------------------------
def sting(name, bpm, beats, parts, target):
    finish({name: mixdown(parts, bpm, beats, name, False)}, target)


def stings():
    # Raum befreit: das Motiv als Aufstieg, offen auf D
    d = Part(DULCIMER, 0, .2, .4, 200)
    h = Part(HARP, -2, -.2, .5)
    s = Part(STRINGS, -6, 0, .6, 150, 4000)
    for k, p in enumerate(["A4", "D5", "E5", "A5"]): d.add(k * .5, 2, p, 76 + k * 6)
    for k, p in enumerate(["D3", "A3", "D4", "E4", "A4", "D5"]): h.add(1.5 + k * .12, 3, p, 74)
    for p in ["D4", "A4", "E5"]: s.add(1.5, 3, p, 60)
    sting("sting_clear", 150, 4, [d, h, s], -20)
    # Segen angenommen: Harfe und Chor
    h = Part(HARP, 0, 0, .6, 150)
    c = Part(CHOIR, -2, 0, .8, 150, 5000)
    b = Part(CELESTA, -4, .3, .6, 300)
    for k, p in enumerate(["D4", "F4", "A4", "D5", "F5", "A5", "D6"]): h.add(k * .16, 3, p, 66 + k * 5)
    for p in ["D4", "A4", "D5", "F5"]: c.add(.4, 2.6, p, 78)
    for k, p in enumerate(["A5", "D6", "E6"]): b.add(1.2 + k * .33, 2, p, 70)
    sting("sting_boon", 100, 3.5, [h, c, b], -20)
    # Drei Uhr, die Nacht ist geschafft: endlich Dur
    st = Part(STRINGS, 0, 0, .5, 80)
    c = Part(CHOIR, -1, 0, .7, 150)
    b = Part(BELLS, 0, .2, .6, 100)
    h = Part(HORN, 0, -.2, .5)
    t = Part(TIMPANI, 0, 0, .4)
    for i, (chord, length) in enumerate([("Bb", 2), ("C", 2), ("D", 6)]):
        at = i * 2
        for p in voicing(chord, 50, 5): st.add(at, length, p, 84 + i * 8)
        for p in voicing(chord, 62, 3): c.add(at, length, p, 84 + i * 8)
        t.add(at, 2, root(chord, 38), 100)
        if i == 2:
            for k in range(3): b.add(at + k * 1.5, 3, "D5", 96)
    h.line(0, "F4:1 G4:1 G4:1 E4:1 F#4:1 A4:1 D5:4", 98)
    sting("sting_victory", 84, 10, [st, c, b, h, t], -18)
    # Die Uhr schlägt wieder zwei
    ce = Part(CELLO, 0, 0, .6, 50, 3500, legato=1.03)
    b = Part(BELLS, 1, .15, .8, 80, 3000)
    s = Part(STRINGS, -4, 0, .6, 60, 2500)
    ce.line(0, "F3:1 E3:1 D3:1 A2:1 Bb2:2 A2:2 D2:4", 84)
    for p in ["D3", "F3", "A3"]: s.add(0, 4, p, 58)
    for p in ["Bb2", "D3", "G3"]: s.add(4, 2, p, 58)
    for p in ["A2", "C#3", "E3"]: s.add(6, 2, p, 54)
    for p in ["D3", "A3"]: s.add(8, 4, p, 50)
    b.add(8, 4, "D4", 84)
    b.add(10, 4, "D4", 78)
    sting("sting_defeat", 76, 12, [ce, b, s], -19)
    # Glockenturm, bevor Severin erscheint
    b = Part(BELLS, 0, 0, .7, 60, 3000)
    lo = Part(TREMOLO, -2, 0, .5, 50, 2500)
    t = Part(TIMPANI, -1, 0, .4)
    b.add(0, 4, "D4", 100).add(2, 4, "D4", 104)
    for p in ["D2", "D3", "A3", "Eb4"]: lo.add(0, 4, p, 74)
    for k in range(16): t.add(k * .25, .25, "D2", 40 + k * 5)
    sting("sting_boss", 80, 4, [b, lo, t], -18)


PIECES = {"court": court, "night": night, "severin": severin, "stings": stings}
if __name__ == "__main__":
    for piece in sys.argv[1:] or PIECES:
        PIECES[piece]()
