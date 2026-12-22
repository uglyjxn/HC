"""Drei neue Fassungen je Musikstück und Umgebung, zum Anhören und Auswählen.

A Kammer: wenige echte Instrumente, nah aufgenommen. B Druck: Band und großes Orchester.
C Albtraum: Chor, Glas, tiefe Töne, viel Leere.
Aufruf: python3 tools/sound/music_choices.py <Ziel> [court_A night_B stings_C amb_A ...]
Schreibt <Ziel>/<A|B|C>/<Name>.ogg mit den Dateinamen aus assets/music und assets/sound.
"""
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import soundfile as sf
import effects as fx
import music as m
from music import Part, root, voicing, smooth, mixdown, finish, DRUMS
from music import CELESTA, BOX, BELLS, DULCIMER, ORGAN, GUITAR, VIOLIN, CELLO, BASS, TREMOLO, PIZZ, HARP, TIMPANI, STRINGS
from music import CHOIR, TROMBONE, HORN, HARPSI, TAIKO, TOM

PIANO, VIBES, XYLO, ACCORDION, STEEL, CLEAN, DRIVEN, DISTORTED = 0, 11, 13, 21, 25, 27, 29, 30
UPRIGHT, PICKED, VIOLA, ENSEMBLE, BRASS, OBOE, CLARINET, FLUTE = 32, 34, 41, 49, 61, 68, 71, 73
WHISTLE, GLASS, FIDDLE, TUBA = 78, 92, 110, 58
KICK, RIM, SNARE, CLAP, HAT, OPEN, CRASH, RIDE, SHAKER, WOOD, WOODLOW = 36, 37, 38, 39, 42, 46, 49, 51, 70, 76, 77


def bars(part, start, bar, text, vel=80, shift=0):
    """Melodie taktweise, '|' trennt Takte. Prüft, dass jeder Takt aufgeht."""
    for i, piece in enumerate(text.split("|")):
        length = sum(float(w.split(":")[1]) for w in piece.split())
        assert abs(length - bar) < 1e-6, f"Takt {i + 1}: {length} statt {bar} in {piece}"
        part.line(start + i * bar, piece, vel, shift)
    return part


# --- Glockenturm und Titel ------------------------------------------------
def court_A():
    """Klavier und Cello"""
    circle = ["Dm", "Gm", "C", "F", "Bb", "Em7b5", "A7", "Dm"]
    chords = circle + circle + ["Bb", "C", "Am", "Dm", "Gm", "C", "F", "A7"] + circle
    t1 = ("A4:1.5 F4:.5 D5:1|D5:2 Bb4:1|G4:1.5 E4:.5 C5:1|C5:2 A4:1|F4:1 Bb4:1 D5:1|D5:1 Bb4:1 G4:1|A4:1 C#5:1 E5:1|D5:3")
    t2 = ("A5:1.5 G5:.5 F5:1|D5:1 G5:1 Bb5:1|G5:1.5 F5:.5 E5:1|C5:1 F5:1 A5:1|F5:1.5 E5:.5 D5:1|G5:1 E5:1 Bb4:1|C#5:1 E5:1 G5:1|F5:1 D5:2")
    t3 = "D5:2 F5:1|E5:2 G5:1|E5:1.5 D5:.5 C5:1|A4:3|Bb4:1 D5:1 G5:1|E5:1 D5:1 C5:1|A5:2 F5:1|E5:1 C#5:1 A4:1"
    left = Part(PIANO, -3, -.15, .3, 50, loose=.014)
    right = Part(PIANO, 0, .15, .35, 150, loose=.014)
    for i, c in enumerate(chords):
        v = voicing(c, 50, 4)
        left.add(i * 3, 3, root(c, 36), 58)
        for k, j in enumerate([0, 1, 2, 3, 2]): left.add(i * 3 + .5 + k * .5, 1.5, v[j], 42 + 4 * (k == 1))
    bars(right, 0, 3, t1, 64)
    for i in range(8, 16): right.add(i * 3 + 1, 2, voicing(chords[i], 74, 2)[1], 44)
    bars(right, 48, 3, t3, 66, 12)
    bars(right, 72, 3, t1, 62, 12)
    cello = Part(CELLO, 1, -.1, .4, 70, 6000, legato=1.04, loose=.015)
    violin = Part(VIOLIN, -3, .35, .45, 220, 6000, legato=1.03, loose=.015)
    pizz = Part(PIZZ, -5, 0, .3, None, 3000)
    bars(cello, 24, 3, t2, 80, -12)
    bars(cello, 72, 3, t2, 84, -12)
    bars(violin, 48, 3, t3, 74)
    for i, c in enumerate(chords):
        pizz.add(i * 3, 1, root(c, 38), 60)
        if i < 8:
            cello.add(i * 3, 3, root(c, 43), 62)
            for k in (1, 2): pizz.add(i * 3 + k, 1, voicing(c, 57, 2)[k - 1], 46)
        elif 16 <= i < 24: cello.add(i * 3, 3, root(c, 43), 68)
    for i, v in enumerate(smooth(circle, 62, 77, 3)): violin.add(72 + i * 3, 3, v[2], 56)
    return {"a": [left, right], "b": [cello, violin, pizz]}, 76, 96


def court_B():
    """Straßenmusik: Akkordeon, Gitarre, Fiedel"""
    A = ["Dm", "Dm", "Gm", "A7", "Dm", "Bb", "A7", "Dm"]
    chords = A + ["F", "C", "Gm", "Dm", "Bb", "F", "A7", "A7"] + A + ["D", "G", "D", "A7", "Gm", "Dm", "A7", "Dm"]
    mA = ("D5:1 E5:1 F5:1 A5:2 F5:1|E5:1 F5:1 E5:1 D5:2 A4:1|Bb4:1 D5:1 G5:1 Bb5:2 G5:1|A5:1 G5:1 E5:1 C#5:3|"
          "D5:1 E5:1 F5:1 A5:2 D6:1|D6:1 C6:1 Bb5:1 F5:2 D5:1|E5:1 G5:1 Bb5:1 A5:1 E5:1 C#5:1|D5:5 -:1")
    mB = ("C5:1 F5:1 A5:1 C6:3|Bb5:1 A5:1 G5:1 E5:3|Bb5:2 A5:1 G5:2 D5:1|A5:3 F5:3|"
          "D5:1 F5:1 Bb5:1 D6:2 Bb5:1|C6:2 A5:1 F5:3|E5:1 F5:1 G5:1 A5:1 Bb5:1 A5:1|G5:1 E5:1 C#5:1 A4:3")
    mC = ("F#5:2 A5:1 D6:3|B5:2 A5:1 G5:3|F#5:1 G5:1 A5:1 F#5:2 D5:1|E5:1 F#5:1 G5:1 E5:3|"
          "Bb5:2 A5:1 G5:3|A5:2 F5:1 D5:3|C#5:1 D5:1 E5:1 G5:1 F5:1 E5:1|D5:5 -:1")
    guitar = Part(STEEL, 0, -.3, .15, 90)
    chordion = Part(ACCORDION, -7, .3, .2, 200, 4000, legato=.9)
    bass = Part(UPRIGHT, -2, 0, .1, None, 2500, legato=.8)
    for i, c in enumerate(chords):
        v = voicing(c, 55, 4)
        for h in (0, 3):
            r = root(c, 40) if h == 0 else root(c, 40) + (7 if root(c, 40) < 46 else -5)
            guitar.add(i * 6 + h, 1.5, r, 78)
            bass.add(i * 6 + h, 2, r - 12, 80)
            for k in (1, 2):
                for n, p in enumerate(v): guitar.add(i * 6 + h + k + n * .03, .6, p, 56 if k == 1 else 48)
        for p in smooth([c], 57, 72)[0]: chordion.add(i * 6, 5.7, p, 52)
    lead = Part(ACCORDION, 1, .1, .2, 200, 7000, legato=.92)
    fiddle = Part(FIDDLE, -1, -.35, .25, 250, 6500, legato=.95, loose=.015)
    clarinet = Part(CLARINET, -4, .45, .25, 150, legato=.95)
    hand = Part(DRUMS, -9, -.1, .15, 200, 9000)
    bars(lead, 0, 6, mA, 84)
    bars(fiddle, 48, 6, mB, 84)
    bars(lead, 96, 6, mA, 88)
    bars(fiddle, 96, 6, mA, 80)
    bars(clarinet, 144, 6, mC, 84)
    bars(lead, 144, 6, mC, 78, -12)
    for i, c in enumerate(chords):
        if i // 8 in (1, 2):
            top = voicing(c, 62, 3)
            for k in (0, 3): clarinet.add(i * 6 + k, 2.6, top[1 if k else 0], 58)
        for k in range(6): hand.add(i * 6 + k, .4, 54 if k % 3 else SHAKER, 66 if k % 3 == 1 else 48)
    return {"a": [guitar, bass, chordion], "b": [lead, fiddle, clarinet, hand]}, 172, 192


def court_C():
    """Schlaflos: Glas, Chor, eine einsame Bratsche, 5/4"""
    chords = ["Dm", "Dm", "Eb", "Dm", "Bb", "Gm", "Eb", "A", "Dm", "Dm", "Gm", "Eb", "Bb", "Gm", "A", "A"]
    mel = ("A4:2 D5:1 F5:2|E5:3 D5:2|Bb4:2 Eb5:1 G5:2|F5:3 D5:2|F5:2 D5:1 Bb4:2|D5:2 Bb4:1 G4:2|G4:2 Bb4:1 Eb5:2|C#5:5|"
           "D5:2 F5:1 A5:2|A5:3 F5:2|G5:2 D5:1 Bb4:2|Eb5:3 Bb4:2|D5:2 F5:1 D5:2|Bb4:2 D5:3|E5:2 C#5:3|A4:5")
    glass = Part(GLASS, -2, 0, .7, 150, 6000, legato=1.05)
    drone = Part(BASS, -4, 0, .4, None, 700, legato=1.03)
    box = Part(BOX, -2, .3, .7, 300, loose=.03)
    tick = Part(DRUMS, -14, -.45, .5, 500)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 57, 76))):
        for p in v: glass.add(i * 5, 5, p, 58)
        drone.add(i * 5, 5, root(c, 26), 70)
        up = voicing(c, 74, 5)
        for k, j in ((0, 2), (1.5, 3), (2, 1), (3.5, 4)) if i % 2 == 0 else ((.5, 4), (2, 2), (3, 0)): box.add(i * 5 + k, 2, up[j], 56)
        for k in range(5): tick.add(i * 5 + k, .3, WOOD if k % 2 == 0 else WOODLOW, 62)
    viola = Part(VIOLA, 1, -.1, .6, 120, 4500, legato=1.05, loose=.03)
    choir = Part(CHOIR, -2, .1, .8, 120, 3500, legato=1.05)
    vibes = Part(VIBES, -5, .4, .8, 200, 4000)
    bells = Part(BELLS, -7, -.3, .9, 90, 2500)
    bars(viola, 0, 5, mel, 80)
    for i, v in enumerate(smooth(chords, 50, 69)):
        if i % 8 > 1:
            for p in v: choir.add(i * 5, 5, p, 62)
        vibes.add(i * 5 + 4, 3, voicing(chords[i], 69, 3)[i % 3], 62)
        if i % 4 == 0: bells.add(i * 5, 5, "D4", 70)
    return {"a": [glass, drone, box, tick], "b": [viola, choir, vibes, bells]}, 60, 80


# --- Lauf durch die Nacht -------------------------------------------------
def night_A():
    """Folk-Hatz: Fiedel, Gitarre, Rahmentrommel, 7/8"""
    S1 = ["Dm", "Dm", "C", "C", "Bb", "C", "Dm", "Dm"]
    S2 = ["Dm", "C", "Bb", "F", "Gm", "Dm", "A", "A"]
    S3 = ["F", "F", "C", "C", "Gm", "Gm", "A", "A"]
    chords = S1 + S2 + S1 + S3 + S2 + S1
    m1 = ("D5:3 F5:2 A5:2|G5:1 F5:1 E5:1 D5:4|C5:3 E5:2 G5:2|F5:1 E5:1 D5:1 C5:4|D5:3 F5:2 Bb5:2|A5:1 G5:1 F5:1 E5:2 G5:2|F5:3 E5:2 D5:2|D5:7")
    m2 = "A5:3 A5:2 G5:2|G5:3 E5:2 C5:2|F5:3 D5:2 Bb4:2|C5:3 F5:2 A5:2|Bb5:3 A5:2 G5:2|F5:3 E5:2 D5:2|E5:3 F5:2 E5:2|C#5:3 A4:4"
    m3 = "C6:3 A5:2 F5:2|A5:5 G5:2|E5:3 G5:2 C6:2|G5:7|Bb5:3 G5:2 D5:2|G5:5 F5:2|E5:1 F5:1 E5:1 C#5:2 E5:2|A5:7"
    steel = Part(STEEL, 0, -.35, .15, 90)
    harp = Part(HARP, -4, .35, .4, 200)
    bass = Part(UPRIGHT, -2, 0, .1, None, 2500, legato=.8)
    for i, c in enumerate(chords):
        t, v = i * 7, voicing(c, 50, 6)
        for k, j in enumerate([0, 2, 3, 1, 4, 2, 3]): steel.add(t + k, 2, v[j], 80 if k in (0, 3, 5) else 54)
        steel.add(t, 3, root(c, 40), 76)
        bass.add(t, 3, root(c, 28), 84)
        bass.add(t + 5, 2, root(c, 28) + 7, 66)
        if i % 2: harp.add(t + 3, 4, voicing(c, 69, 3)[1], 56).add(t + 5, 4, voicing(c, 69, 3)[2], 52)
    fiddle = Part(FIDDLE, 2, .05, .2, 220, 7000, legato=.95, loose=.01)
    second = Part(ACCORDION, -2, .35, .2, 200, 5000, legato=.9)
    strum = Part(STEEL, -1, -.45, .1, 180, legato=.4)
    frame = Part(TAIKO, 1, 0, .15, 60, 5000)
    claps = Part(DRUMS, -5, .2, .25, 200)
    drone = Part(CELLO, -4, -.15, .2, None, 3000, legato=.9)
    for n, (mel, inst) in enumerate([(m1, [fiddle]), (m2, [fiddle]), (m1, [fiddle, second]), (m3, [second]), (m2, [fiddle, second]), (m1, [fiddle, second])]):
        for x in inst: bars(x, n * 56, 7, mel, 92, 0 if x is fiddle else -12 if n != 3 else 0)
    for i, v in enumerate(smooth(S3, 62, 77)):
        for k in (0, 3, 5): fiddle.add(168 + i * 7 + k, 1.6, v[1], 70).add(168 + i * 7 + k, 1.6, v[2], 70)
    for i, c in enumerate(chords):
        t, v = i * 7, voicing(c, 57, 4)
        for k in range(7):
            for n, p in enumerate(v): strum.add(t + k + n * .04, .8, p, 88 if k in (0, 3, 5) else 52)
        for k, vel in ((0, 112), (2, 58), (3, 92), (5, 96), (6, 62)): frame.add(t + k, 1, 43 if k == 0 else 50, vel)
        for k in (3, 5): claps.add(t + k, .5, CLAP, 84)
        for k in range(7): claps.add(t + k, .4, 54, 70 if k in (0, 3, 5) else 44)
        if i % 8 == 7:
            for k in range(7): frame.add(t + k, .5, 50, 66 + k * 7)
        r = root(c, 38)
        for k, l in ((0, 3), (3, 2), (5, 2)): drone.add(t + k, l, r, 84).add(t + k, l, r + 7, 70)
    return {"a": [steel, harp, bass], "b": [fiddle, second, strum, frame, claps, drone]}, 316, 336


def night_B():
    """Band: verzerrte Gitarren, Schlagzeug, Geige"""
    S1 = ["Dm", "Dm", "Bb", "C"] * 2
    S2 = ["Dm", "Bb", "F", "C", "Gm", "Dm", "Bb", "A"]
    S3 = ["Dm", "Eb", "Dm", "Eb", "Bb", "Bb", "A", "A"]
    chords = S1 + S2 + S1 + S3 + S2
    mel = ("A5:1.5 G5:.5 F5:1 D5:1|F5:1.5 E5:.5 D5:2|C5:1 F5:1 A5:1.5 G5:.5|G5:2 E5:2|Bb5:1.5 A5:.5 G5:1 D5:1|F5:2 A5:2|D6:1.5 C6:.5 Bb5:1 F5:1|E5:2 C#5:2")
    lick = ("D5:.5 D5:.5 F5:.5 D5:.5 A5:.5 G5:.5 F5:1|D5:.5 D5:.5 F5:.5 G5:.5 A5:1 -:1|Bb4:.5 D5:.5 F5:.5 D5:.5 Bb5:.5 A5:.5 F5:1|E5:.5 G5:.5 C5:.5 E5:.5 G5:1 -:1")
    clean = Part(CLEAN, 0, -.3, .35, 120)
    bass = Part(PICKED, -1, 0, .05, 38, 3000, legato=.9)
    pad = Part(ORGAN, -9, .2, .5, 150, 2500, legato=1.02)
    soft = Part(DRUMS, -6, .1, .15, 60)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 53, 71))):
        t, g = i * 4, voicing(c, 57, 5)
        for k, j in enumerate([0, 2, 3, 2, 4, 2, 3, 1]): clean.add(t + k * .5, 1.5, g[j], 74 if k % 4 == 0 else 58)
        for p in v: pad.add(t, 4, p, 56)
        r = root(c, 28)
        for k, up in ((0, 0), (.5, 0), (1.5, 0), (2, 0), (2.5, 7), (3.5, 12)): bass.add(t + k, .5, r + up, 92 if k in (0, 2) else 76)
        soft.add(t, .5, KICK, 88).add(t + 2.5, .5, KICK, 66).add(t + 2, .5, RIM, 78)
        for k in range(8): soft.add(t + k * .5, .3, HAT, 62 if k % 2 == 0 else 42)
    left, right = [Part(DISTORTED, 0, pan, .08, 95, 5500, legato=.8, loose=.012) for pan in (-.75, .75)]
    violin = Part(VIOLIN, 1, .1, .3, 250, 7000, legato=1.0)
    lead = Part(DRIVEN, -1, -.15, .25, 200, 5500, legato=.98)
    kit = Part(DRUMS, 4, 0, .12, 38)
    strings = Part(ENSEMBLE, -3, 0, .4, 200, 6000, legato=1.02)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 60, 77))):
        t, part, r = i * 4, i // 8, root(c, 38)
        chorus = part in (1, 4)
        hits = [(0, 4)] if part == 3 and i < 28 else [(0, 2), (2, 1.5), (3.5, .5)] if chorus else [(0, .5), (.5, .25), (.75, .25), (1.5, .5), (2, .5), (2.5, .25), (2.75, .25), (3, .5), (3.5, .5)]
        for g in (left, right):
            for k, l in hits:
                for p in (r, r + 7, r + 12): g.add(t + k, l, p, 104 if k in (0, 1.5, 3) else 84)
        half = part == 3
        for k in ((0, 2.5) if half else (0, 1.5, 2, 2.75) if chorus else (0, .75, 1.5, 2.5, 2.75)): kit.add(t + k, .5, KICK, 112)
        for k in ((2,) if half else (1, 3)): kit.add(t + k, .5, SNARE, 112)
        for k in range(8): kit.add(t + k * .5, .3, RIDE if chorus else HAT, 84 if k % 2 == 0 else 60)
        if i % 8 == 0 or chorus and i % 4 == 0: kit.add(t, 3, CRASH, 100)
        if i % 8 == 7:
            for k in range(8): kit.add(t + 2 + k * .25, .25, [SNARE, SNARE, 48, 48, 45, 45, 41, 41][k], 88 + k * 4)
        if chorus or half:
            for p in v: strings.add(t, 4, p, 82)
    for n in (0, 1): bars(violin, n * 16, 4, "|".join(lick.split("|")), 84)
    for n in (4, 5): bars(violin, n * 16, 4, lick, 90), bars(lead, n * 16, 4, lick, 84, -12)
    for at in (32, 128): bars(violin, at, 4, mel, 100), bars(lead, at, 4, mel, 92, -12)
    bars(lead, 96, 4, "D5:4|Eb5:3 G5:1|F5:4|Eb5:2 Bb4:2|D5:2 F5:2|Bb5:3 A5:1|A5:2 E5:2|C#5:4", 92)
    return {"a": [clean, bass, pad, soft], "b": [left, right, violin, lead, kit, strings]}, 140, 160


def night_C():
    """Verfolgt: Uhrticken, tiefes Klavier, Chor, 5/4"""
    D = ["Dm", "Dm", "Eb", "Dm"]
    chords = D + D + ["Dm", "Bb", "Gm", "A"] * 2 + ["Dm", "Eb", "Gm", "Eb", "Dm", "Bb", "A", "A"]
    low = Part(PIANO, 0, -.1, .35, None, 2500)
    glass = Part(GLASS, -5, .2, .7, 200, 5000, legato=1.04)
    tick = Part(DRUMS, -9, .45, .3, 400)
    drone = Part(BASS, -3, 0, .3, None, 700, legato=1.02)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 60, 77))):
        t, r = i * 5, root(c, 26)
        for k, up in ((0, 0), (1.5, 7), (3, 0), (4, 12)): low.add(t + k, 1.4, r + up, 84 if k == 0 else 64)
        drone.add(t, 5, r, 70)
        for p in v[1:]: glass.add(t, 5, p, 52)
        for k in range(10): tick.add(t + k * .5, .2, WOOD if k % 2 == 0 else WOODLOW, 74 if k in (0, 6) else 46)
    cel = Part(CELLO, 0, -.25, .15, None, 4000, legato=.45)
    choir = Part(CHOIR, 1, 0, .6, 130, 4500, legato=1.03)
    drums = Part(TAIKO, 2, 0, .3, 38, 4000)
    stab = Part(TROMBONE, -2, .2, .5, 60, 3500, legato=.6)
    trem = Part(TREMOLO, -2, .35, .4, 200, 7000)
    bells = Part(BELLS, -5, -.35, .7, 100, 3500)
    top = ("D5:3 F5:2|D5:3 F5:2|G5:3 D5:2|C#5:3 E5:2|A5:3 F5:2|Bb5:3 F5:2|Bb5:3 G5:2|A5:5|"
           "A5:3 F5:2|Bb5:3 G5:2|G5:2 Bb5:3|G5:3 Eb5:2|F5:3 A5:2|Bb5:3 F5:2|A5:3 E5:2|A5:2 C#6:3")
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 57, 74))):
        t, r, part = i * 5, root(c, 38), i // 8
        for k in range(10): cel.add(t + k * .5, .5, r + (12 if k in (3, 9) else 7 if k in (5, 8) else 0), 100 if k in (0, 3, 6, 8) else 70)
        for p in v: choir.add(t, 5, p, 74 + part * 8)
        for k, vel in ((0, 118), (1.5, 84), (3, 106), (4, 92), (4.5, 76)): drums.add(t + k, 1, 40 if k in (0, 3) else 47, vel)
        if part and i % 4 == 3:
            for k in range(8): drums.add(t + 3 + k * .25, .25, 47, 60 + k * 7)
        if part != 1 or i % 2:
            for k in (0, 1.5): stab.add(t + k, .7, r, 100).add(t + k, .7, r + 7, 92)
        if i % 4 == 0: bells.add(t, 5, "D4", 92)
    for x in range(0, 10): trem.add(x * 4, 4, ["D5", "Eb5"][x % 2], 60)
    bars(trem, 40, 5, top, 92)
    return {"a": [low, glass, tick, drone], "b": [cel, choir, drums, stab, trem, bells]}, 108, 120


# --- Severin --------------------------------------------------------------
def severin_A():
    """Totentanz: Sologeige und Cembalo, schneller Walzer"""
    T = ["Dm", "Dm", "Gm", "Gm", "A7", "A7", "Dm", "Dm"]
    U = ["F", "F", "C", "C", "Gm", "Gm", "A7", "A7"]
    V = ["Dm", "C", "Bb", "A"] * 2
    mT = "D5:1 F5:1 A5:1|D6:2 A5:1|Bb5:1 A5:1 G5:1|D5:2 G5:1|A5:1 G5:1 E5:1|C#5:2 E5:1|F5:1 E5:1 D5:1|A4:3"
    mU = "C6:3|A5:2 F5:1|G5:3|E5:2 C5:1|Bb5:3|G5:2 D5:1|E5:1 F5:1 G5:1|A5:3"
    mV = "F5:1 E5:1 D5:1|E5:1 D5:1 C5:1|D5:1 C5:1 Bb4:1|C#5:1 E5:1 A5:1|A5:1 F5:1 D5:1|G5:1 E5:1 C5:1|F5:1 D5:1 Bb4:1|A4:1 C#5:1 E5:1"
    plan = [(T, mT), (T, mT), (U, mU), (T, mT), (V, mV), (V, mV), (U, mU), (T, mT), (T, mT)]
    chords = sum((p[0] for p in plan), [])
    violin = Part(VIOLIN, 2, -.15, .3, 220, 8000, legato=.85)
    harpsi = Part(HARPSI, -1, .35, .2, 180)
    low = Part(PIZZ, -1, 0, .25, None, 4000)
    strings = Part(ENSEMBLE, -4, .1, .3, 150, 5000, legato=.5)
    timp = Part(TIMPANI, -3, .1, .4, 40, 4000)
    for n, (_, mel) in enumerate(plan): bars(violin, n * 24, 3, mel, 96)
    for i, c in enumerate(chords):
        t, v = i * 3, voicing(c, 57, 4)
        low.add(t, 1, root(c, 38) if i % 2 == 0 else root(c, 38) + (7 if root(c, 38) < 45 else -5), 92)
        for k in (1, 2):
            for p in v[:3]: strings.add(t + k, .6, p, 78 if k == 1 else 66)
        for k in range(6): harpsi.add(t + k * .5, .5, voicing(c, 62, 5)[[0, 2, 4, 3, 2, 1][k]], 84 if k == 0 else 62)
        if i % 2 == 0: timp.add(t, 2, root(c, 38), 88)
    bones = Part(XYLO, 0, .4, .25, 300)
    brass = Part(BRASS, 0, -.3, .35, 90, 5000, legato=.8)
    choir = Part(CHOIR, 0, 0, .6, 150, 5000, legato=1.0)
    drum = Part(TAIKO, 2, 0, .25, 38, 5000)
    kit = Part(DRUMS, -5, .15, .3, 200)
    bells = Part(BELLS, -4, -.4, .7, 100, 4500)
    for n, (_, mel) in enumerate(plan):
        bars(bones, n * 24, 3, mel, 92)
        if n in (1, 3, 7, 8): bars(brass, n * 24, 3, mel, 94, -12)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 57, 74))):
        t = i * 3
        for p in v: choir.add(t, 3, p, 88)
        if i // 8 in (0, 2, 4, 5, 6):
            for p in voicing(c, 50, 3): brass.add(t, 1, p, 88)
        drum.add(t, 1, 41, 112).add(t + 2, 1, 48, 82).add(t + 1, 1, 48, 66)
        kit.add(t + 1, .4, SNARE, 70).add(t + 2, .4, SNARE, 60).add(t + 2.5, .4, SNARE, 50)
        if i % 8 == 0: kit.add(t, 3, CRASH, 100)
        if i % 4 == 0: bells.add(t, 6, root(c, 57), 92)
    return {"a": [violin, harpsi, low, strings, timp], "b": [bones, brass, choir, drum, kit, bells]}, 190, 216


def severin_B():
    """Metal: Wand aus Gitarren, Orgel, Chor, Doppelpedal"""
    V = ["Dm", "Dm", "Bb", "C", "Dm", "Dm", "Gm", "A"]
    C = ["Dm", "Bb", "F", "C", "Dm", "Bb", "Gm", "A"]
    R = ["Dm", "Eb", "Dm", "Eb", "Gm", "Gm", "A", "A"]
    chords = V + C + V + R + C + C
    mel = "D5:3 E5:1|F5:3 D5:1|A5:3 G5:1|G5:2 E5:2|F5:3 A5:1|Bb5:3 F5:1|G5:2 D5:2|E5:2 C#5:2"
    run = ("D5:.5 A4:.5 D5:.5 F5:.5 E5:.5 D5:.5 F5:.5 A5:.5|G5:.5 F5:.5 E5:.5 D5:.5 E5:.5 F5:.5 D5:1|"
           "D5:.5 Bb4:.5 D5:.5 F5:.5 Bb5:.5 A5:.5 F5:.5 D5:.5|E5:.5 C5:.5 E5:.5 G5:.5 C6:1 G5:1|"
           "A5:.5 F5:.5 D5:.5 F5:.5 A5:.5 G5:.5 F5:.5 E5:.5|D5:.5 E5:.5 F5:.5 G5:.5 A5:1 D5:1|"
           "Bb5:.5 G5:.5 D5:.5 G5:.5 Bb5:.5 A5:.5 G5:.5 D5:.5|C#5:.5 E5:.5 A5:.5 G5:.5 E5:1 C#5:1")
    left, right = [Part(DISTORTED, 1, pan, .06, 95, 5500, legato=.75, loose=.01) for pan in (-.75, .75)]
    bass = Part(PICKED, 0, 0, .05, 38, 3500, legato=.8)
    kit = Part(DRUMS, 4, 0, .12, 38)
    organ = Part(ORGAN, -1, 0, .45, 150, 6000, legato=.95)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 60, 77))):
        t, part, r = i * 4, i // 8, root(c, 38)
        wide = part in (1, 4, 5)
        steps = [0, .5, .75, 1, 1.5, 2, 2.5, 2.75, 3, 3.5] if not wide else [0, 1.5, 2, 3.5]
        for k in steps:
            l = 1.4 if wide and k in (0, 2) else .4
            for g in (left, right):
                for p in (r, r + 7, r + 12): g.add(t + k, l, p, 108 if k in (0, 1.5, 3) else 88)
            bass.add(t + k, l, r - 12, 100)
        for k in (0, .75, 1.5, 2, 2.75, 3.5): kit.add(t + k, .4, KICK, 110)
        for k in ((2,) if part == 3 else (1, 3)): kit.add(t + k, .4, SNARE, 116)
        for k in range(8): kit.add(t + k * .5, .3, RIDE if wide else HAT, 86 if k % 2 == 0 else 60)
        if i % 4 == 0: kit.add(t, 3, CRASH, 104)
        if i % 8 == 7:
            for k in range(8): kit.add(t + 2 + k * .25, .25, [SNARE, SNARE, 48, 48, 45, 45, 41, 41][k], 92 + k * 4)
        for p in v: organ.add(t, 4 if wide else 1.5, p, 88)
    for n in (0, 2): bars(organ, n * 32, 4, run, 92, 12)
    choir = Part(CHOIR, 3, 0, .5, 150, 6000, legato=1.0)
    high = Part(ENSEMBLE, 1, .2, .3, 250, 7500, legato=1.0)
    lead = Part(DRIVEN, 1, -.2, .25, 200, 6000, legato=.98)
    pedal = Part(DRUMS, 0, 0, .08, 38, 6000)
    brass = Part(BRASS, 0, -.3, .35, 90, 5000, legato=.9)
    bells = Part(BELLS, -4, .35, .7, 100, 4500)
    for n in range(6):
        if n in (1, 4, 5): bars(high, n * 32, 4, mel, 104, 12 if n == 5 else 0), bars(lead, n * 32, 4, mel, 100)
        elif n in (0, 2): bars(lead, n * 32, 4, run, 94)
    bars(lead, 96, 4, "D5:4|Eb5:3 G5:1|F5:4|Eb5:2 Bb4:2|D5:2 G5:2|Bb5:4|A5:2 E5:2|C#5:4", 98)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 60, 77))):
        t = i * 4
        for p in v: choir.add(t, 3.4, p, 100).add(t + 3.5, .5, p, 92)
        for k in range(16): pedal.add(t + k * .25, .2, KICK, 96 if k % 4 == 0 else 78)
        for k in (0, 1.5): brass.add(t + k, 1, root(c, 50), 100).add(t + k, 1, root(c, 50) + 7, 94)
        if i % 4 == 0: bells.add(t, 6, "D4", 96)
    return {"a": [left, right, bass, kit, organ], "b": [choir, high, lead, pedal, brass, bells]}, 172, 192


def severin_C():
    """Requiem: Chor, Glocken, tiefes Blech, langsam"""
    chords = ["Dm", "Bb", "Gm", "A", "Dm", "Eb", "Gm", "A", "F", "C", "Gm", "Dm", "Bb", "Gm", "Em7b5", "A", "Dm", "Bb", "Gm", "A", "Dm", "Eb", "A", "Dm"]
    mel = ("A4:3 G4:1|F4:2 D4:2|G4:3 Bb4:1|A4:4|D5:3 C5:1|Bb4:2 G4:2|Bb4:2 D5:2|C#5:4|C5:3 A4:1|G4:2 E4:2|Bb4:2 D5:2|A4:4|"
           "D5:2 F5:2|D5:2 Bb4:2|G4:2 Bb4:2|A4:4|D5:3 E5:1|F5:2 D5:2|G5:2 D5:2|E5:2 C#5:2|D5:2 F5:2|Eb5:2 Bb4:2|C#5:2 E5:2|D5:4")
    choir = Part(CHOIR, 2, 0, .7, 120, 6000, legato=1.03)
    bass = Part(CHOIR, -1, 0, .6, 60, 2500, legato=1.03)
    organ = Part(ORGAN, -4, 0, .6, None, 3000, legato=1.02)
    bells = Part(BELLS, -1, .25, .8, 80, 4500)
    timp = Part(TIMPANI, 1, 0, .5, 38, 4000)
    tuba = Part(TUBA, -3, -.2, .4, None, 2000, legato=1.0)
    bars(choir, 0, 4, mel, 92)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 53, 69))):
        t, r = i * 4, root(c, 36)
        for p in v: choir.add(t, 4, p, 72), organ.add(t, 4, p, 66)
        bass.add(t, 4, r + 12, 84)
        organ.add(t, 4, r, 80)
        tuba.add(t, 3.5, r, 88)
        for k, vel in ((0, 108), (1.5, 70), (2, 92), (3.5, 76)): timp.add(t + k, .5, r + 2 if r < 38 else r, vel)
        if i % 2 == 0: bells.add(t, 6, "D4" if c in ("Dm", "Bb", "Gm") else root(c, 57), 92)
    runs = Part(ENSEMBLE, 0, .25, .3, 220, 7000, legato=.7)
    drums = Part(TAIKO, 4, 0, .35, 36, 5000)
    horn = Part(HORN, 2, -.3, .5, 90, 4500, legato=1.0)
    trem = Part(TREMOLO, -2, -.3, .4, 200, 7000)
    anvil = Part(DRUMS, -5, .3, .4, 300)
    bars(horn, 0, 4, mel, 104)
    for i, (c, v) in enumerate(zip(chords, smooth(chords, 69, 86))):
        t, g = i * 4, voicing(c, 62, 6)
        for k in range(16): runs.add(t + k * .25, .25, g[[0, 1, 2, 3, 4, 3, 2, 1, 0, 2, 3, 4, 5, 4, 3, 2][k]], 92 if k % 4 == 0 else 66)
        for p in v: trem.add(t, 4, p, 78)
        for k, vel in ((0, 124), (.75, 80), (1, 96), (2, 112), (2.75, 84), (3, 100), (3.25, 72), (3.5, 84), (3.75, 92)): drums.add(t + k, 1, 38 if k in (0, 2) else 46, vel)
        for k in (1, 3): anvil.add(t + k, .5, 53, 84)
        if i % 4 == 0: anvil.add(t, 4, CRASH, 104)
    return {"a": [choir, bass, organ, bells, timp, tuba], "b": [runs, drums, horn, trem, anvil]}, 84, 96


# --- Kurze Signale --------------------------------------------------------
def stings(way):
    # Führung, Fläche, Glanz, Bass, Schlag je Richtung
    lead, pad, shine, low, hit = {
        "A": (PIANO, ENSEMBLE, HARP, CELLO, None),
        "B": (BRASS, STRINGS, DRIVEN, TUBA, TAIKO),
        "C": (BOX, CHOIR, GLASS, BASS, BELLS)}[way]
    slow = {"A": 1, "B": 1.15, "C": .8}[way]

    def one(name, bpm, beats, target, tune, chords, sparkle=(), hits=()):
        parts = [Part(lead, 1, 0, .4, 90), Part(pad, -3, 0, .6, 120, 5000, legato=1.02), Part(low, -4, 0, .3, None, 2500, legato=1.0)]
        parts[0].line(0, tune, 92, 12 if way == "C" else -12 if way == "B" else 0)
        for at, length, c in chords:
            for p in smooth([c], 55, 74)[0]: parts[1].add(at, length, p, 78)
            parts[2].add(at, length, root(c, 36), 82)
        if sparkle:
            parts.append(Part(shine, -4, .3, .6, 200))
            for k, p in enumerate(sparkle): parts[-1].add(k * .25 + .25, 2, p, 70)
        if hit and hits:
            parts.append(Part(hit, 0, 0, .5, 45, 5000))
            for k in hits: parts[-1].add(k, 3, 43 if hit == TAIKO else 62, 108)
        finish({name: mixdown(parts, bpm * slow, beats, name + way, False)}, target)

    one("sting_clear", 120, 4, -20, "A4:.5 D5:.5 F5:.5 A5:2.5", [(1.5, 2.5, "Dm")], ("D5", "A5", "D6"), (1.5,))
    one("sting_boon", 96, 4, -20, "D5:.5 F5:.5 A5:1 D6:2", [(0, 1, "Bb"), (1, 3, "Dm")], ("D5", "F5", "A5", "D6", "F6"), (1,))
    one("sting_victory", 88, 10, -18, "D5:1 F5:1 E5:1 G5:1 F#5:1 A5:1 D6:4", [(0, 2, "Bb"), (2, 2, "C"), (4, 6, "D")], ("Bb4", "D5", "F5", "Bb5", "D6"), (0, 2, 4, 6))
    one("sting_defeat", 72, 10, -19, "F5:1 E5:1 D5:1 A4:1 Bb4:2 A4:1 C#5:1 D5:2", [(0, 4, "Dm"), (4, 2, "Gm"), (6, 2, "A"), (8, 2, "Dm")], (), (4, 8))
    one("sting_boss", 84, 5, -18, "D4:1 Eb4:1 D4:1 A4:2", [(0, 1, "Dm"), (1, 1, "Eb"), (2, 3, "Dm")], (), (0, 2, 3))


# --- Umgebung -------------------------------------------------------------
def ambience(way, target):
    n, t = 34, fx.t_(34)
    both = lambda f: np.stack([f(), f()], 1)
    place = lambda x, at, y, g, pan=0: x.__setitem__(slice(int(at * fx.SR), int(at * fx.SR) + len(y)), x[int(at * fx.SR):int(at * fx.SR) + len(y)] + g * y[:, None] * [1 - max(0, pan), 1 + min(0, pan)])

    def crickets():
        x = np.zeros(n * fx.SR)
        for f, rate, g in ((4100, 2.1, 1), (4650, 1.6, .6)):
            chirp = np.clip(np.sin(fx.TAU * 28 * t), 0, 1) * (np.sin(fx.TAU * rate * t + f) > .35)
            x += g * np.sin(fx.TAU * f * t) * fx.filt(chirp, None, 200)
        return x

    def drips(x, count, g):
        for _ in range(count):
            f = fx.rng.uniform(700, 1900)
            place(x, fx.rng.uniform(.5, n - 3), fx.modal(.5, f, [(1, 1, .05), (1.6, .4, .03)]), g, fx.rng.uniform(-.8, .8))

    def drone(x, tones, g):
        for k, f in enumerate(tones):
            for c in (0, 1): x[:, c] += g * np.sin(fx.TAU * (f + .3 * (c - .5)) * t + k) * (1 + .7 * np.sin(fx.TAU * t / (9 + 2 * k)))

    for name in ("amb_night", "amb_court", "amb_cathedral"):
        fx.rng = np.random.default_rng(zlib.crc32((name + way).encode()))
        if name == "amb_night":
            if way == "A": x = fx.wind(n, 180, 420, .4) * .5 + both(crickets) * .05
            elif way == "B":
                # Regen auf Pflaster, ferner Donner
                x = both(lambda: fx.filt(fx.noise(n), 900, 9000)) * .16 + both(lambda: fx.crackle(n, 160, 1500, 7000)) * .35 + fx.wind(n, 200, 600, .8) * .4
                for at in (6, 21): place(x, at, fx.filt(fx.noise(6), 25, 130) * fx.env(6, .5, 1.6), 2.2)
            else:
                x = fx.wind(n, 420, 1500, 1.4) * .7
                drone(x, (55, 58.3, 82.4), .05)
        elif name == "amb_court":
            if way == "A": x = both(lambda: fx.crackle(n, 14)) * .7 + both(lambda: fx.filt(fx.noise(n), 120, 500)) * .16 + both(crickets) * .015
            elif way == "B":
                x = fx.wind(n, 260, 800, 1.1) * .6 + both(lambda: fx.crackle(n, 6)) * .3
                for k in range(17): place(x, k * 2, fx.modal(.12, 420 if k % 2 else 520, [(1, 1, .02), (3.1, .4, .01)]), .25)
            else:
                x = fx.wind(n, 150, 330, .4) * .5
                drone(x, (146.8, 220, 293.7, 311.1), .03)
                for at in (4, 15, 26): place(x, at, fx.bell(5, 293.7, .7), .1, fx.rng.uniform(-.6, .6))
        else:
            if way == "A":
                x = fx.wind(n, 110, 240, .3) * .6
                drips(x, 16, .22)
            elif way == "B":
                x = both(lambda: fx.filt(fx.noise(n), 30, 160)) * .6
                drone(x, (36.7, 73.4, 110, 146.8, 174.6), .09)
            else:
                # Flüstern aus den Wänden
                x = fx.wind(n, 120, 300, .4) * .5
                for c in (0, 1):
                    gate = np.clip(fx.filt(fx.noise(n), None, 4) * 60, 0, 1.4)
                    x[:, c] += .25 * fx.filt(fx.noise(n), 1400, 3600) * gate * np.clip(np.sin(fx.TAU * t / 8.5 + c * 2), 0, 1)
                drips(x, 6, .12)
        x = fx.loop(x)
        x = np.clip(x / np.sqrt(np.mean(x ** 2)) * fx.db(-26), -.95, .95)
        with sf.SoundFile(target / f"{name}.ogg", "w", fx.SR, 2, format="OGG", subtype="VORBIS") as f:
            for i in range(0, len(x), fx.SR): f.write(x[i:i + fx.SR])
        print(way, name, round(len(x) / fx.SR, 1))


LOUD = {"court": -19, "night": -17, "severin": -16}


def build(job):
    out, name = job
    piece, way = name.split("_")
    m.OUT = Path(out) / way
    m.OUT.mkdir(parents=True, exist_ok=True)
    if piece == "stings": stings(way)
    elif piece == "amb": ambience(way, m.OUT)
    else:
        stems, bpm, beats = globals()[name]()
        finish({f"{piece}_{k}": mixdown(parts, bpm, beats, f"{piece}_{k}{way}") for k, parts in stems.items()}, LOUD[piece])


if __name__ == "__main__":
    names = sys.argv[2:] or [f"{p}_{w}" for p in (*LOUD, "stings", "amb") for w in "ABC"]
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(build, [(sys.argv[1], n) for n in names]))
