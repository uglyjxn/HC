"""Erzeugt alle Geräusche und Umgebungsklänge von Falkenbrück rein rechnerisch.

Aufruf: python3 tools/sound/effects.py [Name ...]
Braucht numpy, scipy, soundfile. Ergebnis: assets/sound/*.wav, lange Stereoklänge als .ogg
"""
import sys
import zlib
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, stft, istft

SR = 44100
OUT = Path(__file__).resolve().parents[2] / "assets" / "sound"
rng = np.random.default_rng(13)


# --- Werkzeug -------------------------------------------------------------
def t_(sec): return np.arange(int(sec * SR)) / SR
def db(x): return 10 ** (x / 20)
def noise(sec): return rng.standard_normal(int(sec * SR))


def filt(x, lo=None, hi=None, order=2):
    if lo: x = sosfilt(butter(order, lo, "high", fs=SR, output="sos"), x)
    if hi: x = sosfilt(butter(order, hi, "low", fs=SR, output="sos"), x)
    return x


def env(sec, attack, decay, power=1.0):
    """Anstieg in attack Sekunden, danach exponentieller Abfall (Zeitkonstante decay)."""
    t = t_(sec)
    e = np.minimum(1, t / max(attack, 1e-4)) ** power * np.exp(-np.maximum(0, t - attack) / decay)
    fade = min(len(t), int(.012 * SR))
    e[-fade:] *= np.linspace(1, 0, fade)
    return e


def curve(sec, points):
    """Stützstellen (Zeit, Wert), logarithmisch verbunden."""
    x, y = zip(*points)
    return np.exp(np.interp(t_(sec), x, np.log(y)))


def swept(sec, points, width=.5):
    """Rauschen durch ein wanderndes Band. points: (Zeit, Mittenfrequenz), width in Oktaven."""
    n = int(sec * SR)
    f, tt, z = stft(noise(sec), SR, nperseg=1024, noverlap=768)
    x, y = zip(*points)
    mid = np.interp(tt, x, np.log2(y))
    z = z * np.exp(-.5 * ((np.log2(np.maximum(f, 1))[:, None] - mid) / width) ** 2)
    out = istft(z, SR, nperseg=1024, noverlap=768)[1]
    out = np.pad(out, (0, max(0, n - len(out))))[:n]
    return out / (np.std(out) + 1e-9) * .3


def modal(sec, base, partials):
    """Angeschlagener Körper: partials = (Verhältnis, Stärke, Abklingzeit)."""
    t = t_(sec)
    out = np.zeros_like(t)
    for ratio, amp, decay in partials:
        f = base * ratio * rng.uniform(.997, 1.003)
        if f < SR * .45:
            out += amp * np.sin(TAU * f * t + rng.uniform(0, TAU)) * np.exp(-t / decay)
    a = int(.001 * SR)
    out[:a] *= np.linspace(0, 1, a)
    return out


TAU = 2 * np.pi


def tone(sec, points, harmonics=(1,), detune=0.0):
    f = curve(sec, points)
    phase = np.cumsum(f) / SR * TAU
    out = sum(a * np.sin(phase * (i + 1) * (1 + detune * i)) for i, a in enumerate(harmonics))
    return out


def thump(sec, start, end, decay):
    x = tone(sec, [(0, start), (.05, end * 1.4), (sec, end)]) * env(sec, .002, decay)
    # Leicht übersteuert: Die Obertöne sind auch auf kleinen Lautsprechern zu hören.
    return np.tanh(2.2 * x + .35 * np.abs(x)) * .75


def mix(sec, *layers):
    """Schichten (Startzeit, Signal, Pegel) auf eine Spur legen."""
    out = np.zeros(int(sec * SR))
    for at, x, gain in layers:
        i = int(at * SR)
        x = x[:max(0, len(out) - i)]
        out[i:i + len(x)] += x * gain
    return out


def drive(x, k):
    x = x / (np.max(np.abs(x)) + 1e-9)
    return np.tanh(x * k) / np.tanh(k)


def room(x, seconds, wet, bright=5000, stereo=False, pre=.012):
    """Hall aus abklingendem Rauschen, Höhen klingen schneller ab."""
    n = int(seconds * SR)
    outs = []
    for _ in range(2 if stereo else 1):
        t = t_(seconds)
        ir = filt(noise(seconds), 150, bright) * np.exp(-t * 6.9 / seconds)
        ir += filt(noise(seconds), 150, bright * .35) * np.exp(-t * 4.6 / seconds) * .7
        ir = np.concatenate([np.zeros(int(pre * SR)), ir])
        ir /= np.sqrt(np.sum(ir ** 2))
        dry = x if x.ndim == 1 else x[:, len(outs)]
        tail = np.pad(dry, (0, len(ir) - 1))
        outs.append(tail + wet * fftconvolve(dry, ir))
    out = np.stack(outs, 1) if stereo else outs[0]
    k = int(.05 * SR)
    ramp = np.linspace(1, 0, k)
    out[-k:] *= ramp[:, None] if stereo else ramp
    return out


# --- Bausteine ------------------------------------------------------------
STEEL = [(1, 1, .5), (2.76, .7, .35), (5.4, .5, .22), (8.93, .35, .12), (11.3, .2, .08)]
BELL = [(.5, .55, 6), (1, .8, 4), (1.19, .55, 3.2), (1.5, .35, 2.4), (2, .8, 2.6), (2.52, .3, 1.4),
        (3.01, .28, 1.1), (4.1, .22, .7), (5.4, .14, .45), (6.8, .1, .3)]
GLASS = [(1, 1, .5), (2.32, .5, .3), (4.25, .35, .18), (6.6, .2, .1)]


def bell(sec, base, long=1.0):
    clap = filt(noise(.03), 1500, 6000) * env(.03, .001, .008)
    return mix(sec, (0, modal(sec, base, [(r, a, d * long) for r, a, d in BELL]), 1), (0, clap, .25))


def whoosh(sec, lo, hi, peak=.4, width=.55):
    """Klinge oder Körper durch die Luft: Band steigt zum Höhepunkt und fällt."""
    p = sec * peak
    x = swept(sec, [(0, lo), (p, hi), (sec, lo * .8)], width)
    t = t_(sec)
    shape = np.where(t < p, (t / p) ** 2, np.exp(-(t - p) / (sec * .17)))
    shape[-400:] *= np.linspace(1, 0, 400)
    return x * shape


def crackle(sec, rate, lo=1200, hi=7000):
    out = np.zeros(int(sec * SR))
    for at in rng.uniform(0, sec, rng.poisson(rate * sec)):
        i = int(at * SR)
        d = rng.uniform(.002, .012)
        p = filt(noise(d * 3), lo * rng.uniform(.6, 1.5), hi) * env(d * 3, .0005, d)
        p = p[:len(out) - i]
        out[i:i + len(p)] += p * rng.lognormal(-1, .7)
    return out


def throat(sec, pitch, formants, rough=.4, breath=.3):
    """Tierische oder untote Stimme: raue Pulsfolge durch Formanten."""
    t = t_(sec)
    f = curve(sec, pitch)
    jitter = filt(noise(sec), None, 60) * rough * 12
    phase = np.cumsum(f * (1 + np.clip(jitter, -.5, .5))) / SR
    pulse = 1 - 2 * (phase % 1) ** .4
    pulse = pulse * (1 - rough * .5 * (np.sin(TAU * phase / 2) > 0))
    src = pulse + noise(sec) * breath
    out = np.zeros_like(t)
    for freq, q, gain in formants:
        out += gain * sosfilt(butter(2, [freq / q, freq * q], "band", fs=SR, output="sos"), src)
    return out / np.max(np.abs(out)) * .8


# --- Geräusche ------------------------------------------------------------
S = {}
def sound(name, count=1, peak=-1.5, **kw):
    def wrap(fn):
        S[name] = (fn, count, peak, kw)
        return fn
    return wrap


def r(a, b): return rng.uniform(a, b)


# Elias
@sound("sabre", 4)
def _(i): return mix(.42, (0, whoosh(.3, 500, 2600 + 250 * i), 1), (.05, modal(.3, r(2300, 2700), STEEL), .035))
@sound("sabre_spin")
def _(i): return mix(.75, (0, whoosh(.42, 300, 1700, .45, .7), 1), (.16, whoosh(.4, 500, 2900), .8), (.18, modal(.5, 2100, STEEL), .06), (.1, thump(.3, 150, 60, .08), .4))
@sound("spear", 3)
def _(i): return mix(.36, (0, whoosh(.22, 700, 3600 + 300 * i, .3, .4), 1), (.05, thump(.12, 240, 110, .03), .25))
@sound("spear_throw")
def _(i): return mix(.8, (0, whoosh(.3, 400, 3000, .25), 1), (.08, whoosh(.24, 900, 2200), .6), (.26, whoosh(.24, 900, 2000), .5), (.44, whoosh(.24, 900, 1800), .35), (.05, modal(.7, 1870, STEEL), .06))
@sound("heavy_swing", 2)
def _(i): return mix(.6, (0, whoosh(.45, 130, 700 + 120 * i, .42, .8), 1), (.12, thump(.35, 120, 48, .1), .7), (.1, filt(crackle(.3, 40, 300, 1500)), .3))
@sound("door_slam", 2)
def _(i): return room(mix(.6, (0, thump(.5, 170, 52, .13), 1), (0, modal(.5, r(150, 170), [(1, 1, .14), (1.7, .7, .1), (2.9, .5, .06), (4.3, .4, .04)]), .8), (0, filt(noise(.12), 200, 2500) * env(.12, .001, .025), .8), (.02, modal(.5, 720, STEEL), .1)), .5, .35)
@sound("door_guard", 3)
def _(i): return mix(.45, (0, modal(.4, r(210, 260), [(1, 1, .09), (1.8, .8, .06), (3.1, .5, .04), (5.2, .3, .02)]), 1), (0, filt(noise(.06), 500, 4000) * env(.06, .001, .012), .7), (0, modal(.4, r(900, 1100), STEEL), .2))
@sound("gun_shot", 3, -.5)
def _(i):
    x = mix(.7, (0, filt(noise(.5), 90, 7000) * env(.5, .0005, .05), 1.6), (0, thump(.5, 210, 46, .12), 1.5), (.004, filt(noise(.6), 60, 900) * env(.6, .004, .14), 1.1))
    return room(drive(x, 3.2), .9, .45, 3500)
@sound("gun_slug", 1, -.5)
def _(i):
    x = mix(1, (0, filt(noise(.6), 60, 6000) * env(.6, .0005, .07), 1.6), (0, thump(.8, 190, 34, .22), 2), (.004, filt(noise(.9), 40, 600) * env(.9, .004, .24), 1.6), (.01, modal(.7, 1300, STEEL), .07))
    return room(drive(x, 3.8), 1.6, .55, 3000)
def click(f): return mix(.12, (0, modal(.1, f, [(1, 1, .012), (2.4, .8, .009), (4.1, .5, .006)]), 1), (0, filt(noise(.02), 2000) * env(.02, .0005, .003), .6))
@sound("gun_reload")
def _(i): return mix(.8, (0, click(1300), .9), (.05, click(700), .7), (.24, click(2300), .5), (.33, click(2100), .5), (.42, whoosh(.14, 500, 1400), .2), (.6, click(520), 1.1), (.61, click(1500), 1), (.61, thump(.1, 200, 90, .03), .7))
@sound("gun_aim")
def _(i): return mix(.2, (0, click(1700), 1), (.055, click(1100), .8))
@sound("cast", 2)
def _(i): return mix(.7, (0, whoosh(.24, 900, 5200, .2, .4), 1), (0, modal(.65, 1174.7 * (1 + .12 * i), GLASS), .28), (.03, modal(.6, 1760, GLASS), .16))
@sound("pickup")
def _(i): return mix(.45, (0, modal(.4, 1174.7, GLASS), .7), (.06, modal(.38, 1760, GLASS), .7))
@sound("dash", 3)
def _(i): return mix(.4, (0, whoosh(.32, 260, 1500 + 200 * i, .22, .7), 1), (0, thump(.15, 130, 60, .04), .5), (.02, filt(whoosh(.3, 200, 500), None, 800), .5))
@sound("hurt", 3)
def _(i): return mix(.5, (0, thump(.3, 190, 65, .07), 1), (0, filt(noise(.1), 250, 2200) * env(.1, .001, .02), .9), (.02, throat(.24, [(0, 165 + 12 * i), (.08, 150), (.24, 95)], [(620, 1.3, 1), (1150, 1.25, .6), (2500, 1.2, .2)], .25, .2) * env(.24, .015, .08), .9))
@sound("death", 1, stereo=True)
def _(i): return mix(2.4, (0, thump(1.2, 140, 32, .5), 1), (.05, throat(.8, [(0, 150), (.2, 135), (.8, 62)], [(520, 1.3, 1), (1000, 1.3, .5)], .3, .35) * env(.8, .03, .3), .6), (.3, swept(1.9, [(0, 1600), (1.9, 160)], .6) * env(1.9, .3, .6), .6))
@sound("second_breath", 1, stereo=True)
def _(i): return mix(2, (0, swept(1, [(0, 200), (.9, 3000)], .5) * env(1, .8, .1, 2), .9), (.8, modal(1.2, 587.3, GLASS), .5), (.86, modal(1.1, 880, GLASS), .4), (.92, modal(1, 1174.7, GLASS), .4), (.8, thump(.6, 120, 45, .2), .8))
@sound("heal", 1, stereo=True)
def _(i): return mix(1.3, *[(k * .07, modal(1, f, GLASS), .5) for k, f in enumerate([587.3, 740, 880, 1174.7])], (0, swept(.9, [(0, 700), (.9, 2600)], .4) * env(.9, .3, .2), .25))
@sound("ultimate", 1, -.5, stereo=True)
def _(i): return mix(2.2, (0, thump(1.6, 160, 30, .5), 1.6), (0, filt(noise(1), 60, 3500) * env(1, .003, .16), .8), (0, bell(2.2, 146.8, .5), .6), (.02, whoosh(.9, 300, 3000, .2, .8), .8))
@sound("heartbeat")
def _(i): return mix(.6, (0, thump(.2, 75, 44, .06), 1), (.2, thump(.25, 66, 40, .07), .7))
@sound("step", 6, -4)
def _(i): return mix(.16, (0, filt(noise(.1), 300, 2600) * env(.1, .002, .014), .7), (0, thump(.1, r(150, 190), 80, .018), 1), (r(.02, .035), filt(noise(.08), 1400, 6000) * env(.08, .004, .014), .3))

# Treffer
@sound("hit", 5)
def _(i): return mix(.3, (0, thump(.22, r(210, 260), 70, .045), 1), (0, filt(noise(.1), 350, 3800) * env(.1, .0007, .018), 1), (.008, filt(crackle(.08, 90, 700, 3500)), .5))
@sound("hit_heavy", 3, -.5)
def _(i): return room(drive(mix(.5, (0, thump(.45, 230, 42, .12), 1.4), (0, filt(noise(.18), 200, 4500) * env(.18, .0007, .035), 1.1), (.01, crackle(.14, 110, 500, 3500), .6)), 1.8), .35, .25)
@sound("hit_armor", 4)
def _(i): return mix(.55, (0, modal(.5, r(780, 1050), STEEL), .8), (0, thump(.15, 260, 110, .03), .7), (0, filt(noise(.05), 1500, 9000) * env(.05, .0005, .008), .8))
@sound("armor_break")
def _(i): return room(mix(1, (0, modal(.8, 620, STEEL), .8), (.02, modal(.7, 910, STEEL), .6), (0, thump(.35, 220, 50, .1), 1.1), *[(r(.03, .4), modal(.4, r(1500, 3800), GLASS), r(.1, .3)) for _ in range(12)]), .5, .3)
@sound("crit")
def _(i): return mix(.5, (0, modal(.45, 2349, GLASS), .7), (.015, modal(.4, 3520, GLASS), .4), (0, filt(noise(.03), 3000) * env(.03, .0005, .006), .6))
@sound("wall_slam", 2, -.5)
def _(i): return room(mix(.7, (0, thump(.5, 150, 36, .14), 1.4), (0, filt(noise(.25), 90, 1600) * env(.25, .001, .05), 1), (.04, crackle(.5, 60, 400, 2500), .7)), .4, .25)

# Gegner
@sound("enemy_die", 4)
def _(i): return mix(1.1, (0, thump(.3, 170, 50, .08), .7), (0, throat(.6, [(0, r(150, 210)), (.6, r(55, 75))], [(480, 1.35, 1), (900, 1.3, .6), (2100, 1.3, .25)], .6, .6) * env(.6, .02, .2), .8), (.1, swept(1, [(0, 900), (1, 3800)], .5) * env(1, .15, .25), .5))
@sound("enemy_die_big", 2, stereo=True)
def _(i): return mix(2.2, (0, thump(1, 150, 32, .3), 1), (0, throat(1.4, [(0, 120), (.3, 135), (1.4, 38)], [(380, 1.4, 1), (800, 1.3, .7), (1900, 1.3, .3)], .7, .5) * env(1.4, .04, .5), 1), (.4, swept(1.7, [(0, 500), (1.7, 3500)], .6) * env(1.7, .4, .4), .5))
@sound("enemy_fall")
def _(i): return room(mix(1.5, (0, throat(1.2, [(0, 260), (1.2, 70)], [(600, 1.3, 1), (1300, 1.3, .6)], .4, .4) * env(1.2, .03, .4), .8), (.2, swept(1.1, [(0, 1500), (1.1, 200)], .5) * env(1.1, .2, .3), .5), (1.1, thump(.35, 90, 38, .1), .6)), 1.2, .6, 2000)
@sound("spawn", 2)
def _(i): return mix(1, (0, swept(.7, [(0, 250), (.6, 2200)], .5) * env(.7, .5, .06, 2), .9), (.52, thump(.4, 130, 42, .12), 1), (.5, throat(.45, [(0, 85), (.45, 60 + 10 * i)], [(420, 1.35, 1), (980, 1.3, .5)], .7, .4) * env(.45, .05, .15), .5))
# Die Siele
@sound("flood", 1, -1, stereo=True)
def _(i): return mix(3.6, (0, thump(1.2, 110, 34, .4), 1), (0, swept(3.4, [(0, 260), (.5, 1500), (3.4, 420)], .9) * env(3.4, .25, 1.1), 1.2), (.1, filt(crackle(3, 60, 500, 3200)) * env(3, .2, 1), .5))
@sound("flood_warn", 1, -2, stereo=True)
def _(i): return mix(1.9, (0, tone(1.8, [(0, 44), (1.6, 78), (1.8, 74)], (1, .6, .4, .25), .003) * env(1.8, 1.3, .15, 1.3), .9), (0, swept(1.8, [(0, 140), (1.7, 900)], .6) * env(1.8, 1.4, .1, 2), .8), (.2, modal(1.2, 196, STEEL), .1), (.9, modal(.9, 174, STEEL), .12))
@sound("splash", 3)
def _(i): return mix(.9, (0, thump(.3, 170, 55, .07), .8), (0, filt(noise(.5), 350, 4200) * env(.5, .004, .1), 1), (.06, filt(crackle(.6, 70, 900, 5000)), .5), (.12, tone(.12, [(0, 420 + 60 * i), (.12, 900 + 90 * i)]) * env(.12, .01, .04), .25))
@sound("croak", 3)
def _(i): return mix(.7, (0, throat(.24, [(0, 78 + 6 * i), (.1, 104), (.24, 70)], [(340, 1.4, 1), (900, 1.3, .7)], .85, .2) * env(.24, .02, .08), 1), (.27, throat(.36, [(0, 92), (.12, 128 + 8 * i), (.36, 74)], [(420, 1.4, 1), (1050, 1.3, .8)], .85, .2) * env(.36, .03, .12), 1))
@sound("siren", 1, -4, stereo=True)
def _(i): return mix(2.4, *[(k * .32, tone(1.3, [(0, f * .97), (.2, f), (1.3, f * 1.01)], (1, .3, .12), .004) * env(1.3, .25, .4), .4) for k, f in enumerate([440, 587.3, 523.3, 698.5])], (0, swept(2.2, [(0, 900), (2.2, 2400)], .3) * env(2.2, .8, .5), .12))
@sound("porcelain", 3)
def _(i): return mix(.8, *[(r(0, .16), modal(.6, r(1300, 3400), GLASS), r(.2, .6)) for _ in range(7)], (0, filt(noise(.05), 2200) * env(.05, .0005, .01), .5))
@sound("warn", 2, -4)
def _(i): return mix(.5, (0, tone(.4, [(0, 330 + 40 * i), (.4, 440 + 40 * i)], (1, .5, .33, .2), .004) * env(.4, .2, .07, 1.5), .25), (0, swept(.4, [(0, 700), (.35, 2600)], .35) * env(.4, .3, .04, 2), .8))
@sound("warn_heavy", 1, -3)
def _(i): return mix(.9, (0, throat(.75, [(0, 62), (.6, 92), (.75, 84)], [(300, 1.5, 1), (720, 1.3, .5)], .7, .3) * env(.75, .45, .1, 1.3), 1), (0, swept(.8, [(0, 180), (.75, 900)], .5) * env(.8, .65, .05, 2), .7))
@sound("enemy_swing", 3)
def _(i): return mix(.4, (0, whoosh(.32, 260, 1300 + 200 * i, .35, .6), 1), (.03, throat(.25, [(0, 130), (.25, 85)], [(520, 1.35, 1), (1200, 1.3, .5)], .6, .5) * env(.25, .03, .07), .4))
@sound("bite", 2)
def _(i): return mix(.4, (0, throat(.3, [(0, 115), (.1, 150), (.3, 80)], [(450, 1.4, 1), (1100, 1.3, .8), (2400, 1.3, .4)], .75, .5) * env(.3, .03, .08), 1), (.1, click(620 + 90 * i), .7), (.11, click(900), .6))
@sound("howl", 1, stereo=True)
def _(i): return mix(1.7, (0, throat(1.6, [(0, 190), (.35, 390), (1, 375), (1.6, 230)], [(520, 1.3, 1), (980, 1.25, .6), (2300, 1.2, .15)], .12, .22) * env(1.6, .25, .55), 1), (.06, throat(1.5, [(0, 150), (.4, 262), (1.5, 160)], [(430, 1.3, 1), (900, 1.25, .5)], .2, .2) * env(1.5, .3, .5), .5))
@sound("charge")
def _(i): return mix(.8, (0, whoosh(.65, 120, 900, .5, .8), 1), *[(.04 + k * .11, thump(.12, 130, 55, .035), .7) for k in range(5)])
@sound("shot", 3)
def _(i): return mix(.45, (0, tone(.35, [(0, 900 + 90 * i), (.35, 240)], (1, .4, .2)) * env(.35, .004, .09), .45), (0, whoosh(.3, 500, 2600, .2, .5), 1))
@sound("summon", 1, stereo=True)
def _(i): return mix(1.3, (0, throat(1.1, [(0, 98), (1.1, 73)], [(320, 1.3, 1), (640, 1.2, .8), (1500, 1.2, .2)], .15, .5) * env(1.1, .3, .3), .9), (0, modal(1.2, 311, BELL), .2), (.2, swept(1, [(0, 300), (1, 1500)], .4) * env(1, .5, .2), .5))
@sound("blink")
def _(i): return mix(.6, (0, swept(.5, [(0, 3500), (.18, 500), (.5, 2400)], .4) * env(.5, .03, .14), 1), (.12, thump(.3, 110, 50, .08), .8))
@sound("blast", 3, -.5)
def _(i): return room(mix(.7, (0, thump(.55, 170, 38, .16), 1.3), (0, filt(noise(.5), 80, 2600) * env(.5, .002, .09), 1), (.05, crackle(.4, 50, 600, 4000), .4)), .5, .3)
@sound("boss_phase", 1, -.5, stereo=True)
def _(i): return mix(3, (0, thump(2, 130, 28, .7), 1.4), (0, bell(3, 73.4, .7), .8), (.05, throat(1.8, [(0, 80), (.4, 118), (1.8, 44)], [(350, 1.45, 1), (760, 1.3, .8), (1900, 1.3, .35)], .75, .5) * env(1.8, .12, .6), 1.3), (0, swept(1.6, [(0, 3000), (1.6, 200)], .7) * env(1.6, .01, .5), .5))

@sound("toll", 2, -1)
def _(i): return room(mix(2.2, (0, bell(2.2, 116.5 if i else 130.8, .4), .8), (0, thump(.6, 160, 38, .16), 1.2), (.01, crackle(.4, 60, 500, 3000), .5)), .6, .3)
@sound("hands")
def _(i): return mix(3.9, *[(k * .6, whoosh(.75, 160, 800 + 60 * k, .5, .7), .75) for k in range(6)], *[(k * .3, click(1150 if k % 2 else 850), .3) for k in range(12)])
@sound("bark", 3, -4)
def _(i): return mix(.7, (0, throat(.6, [(0, 88 + 6 * i), (.15, 112 + 8 * i), (.6, 66)], [(430, 1.35, 1), (1050 + 120 * i, 1.25, .7), (2300, 1.2, .3)], .35, .25) * env(.6, .05, .18), 1))

# Segen und Zustände
@sound("lightning", 3)
def _(i): return room(mix(.7, (0, filt(noise(.08), 1500, 12000) * env(.08, .0004, .012), 1.3), (.01, crackle(.25, 260, 1500, 9000) * np.linspace(1, 0, int(.25 * SR)), .8), (.02, filt(noise(.6), 50, 700) * env(.6, .01, .13), 1.1), (0, thump(.4, 200, 45, .1), .6)), .7, .35, 3500)
@sound("wave", 2)
def _(i): return mix(.7, (0, thump(.5, 140, 48, .13), 1), (0, whoosh(.55, 200, 1500, .2, .8), .9), (0, modal(.6, 293.7, GLASS), .25))
@sound("freeze", 2)
def _(i): return mix(.9, *[(r(0, .22), modal(.5, r(1800, 5200), GLASS), r(.12, .4)) for _ in range(14)], (0, swept(.5, [(0, 6000), (.5, 1800)], .4) * env(.5, .01, .12), .7))
@sound("frost", 2, -4)
def _(i): return mix(.5, *[(r(0, .12), modal(.35, r(2500, 5600), GLASS), r(.1, .3)) for _ in range(6)], (0, swept(.35, [(0, 5000), (.35, 7000)], .3) * env(.35, .02, .07), .5))
@sound("burn", 2, -3)
def _(i): return mix(.7, (0, swept(.6, [(0, 400), (.12, 1100), (.6, 350)], .7) * env(.6, .05, .15), 1), (0, crackle(.6, 45), .5))
@sound("poison", 2, -4)
def _(i): return mix(.6, *[(r(0, .35), tone(.09, [(0, r(220, 420)), (.09, r(600, 1000))]) * env(.09, .01, .025), r(.3, .7)) for _ in range(7)], (0, swept(.5, [(0, 900), (.5, 500)], .5) * env(.5, .05, .12), .35))
@sound("curse", 2, -4)
def _(i): return mix(.8, (0, tone(.7, [(0, 466), (.7, 233)], (1, .5, .3), .01) * env(.7, .05, .2), .35), (0, swept(.7, [(0, 1600), (.7, 500)], .3) * env(.7, .06, .18), .7))
@sound("riders", 1, stereo=True)
def _(i): return mix(1, (0, whoosh(.9, 200, 1400, .4, .8), 1), *[(.05 + k * .085 + (k % 3 == 2) * .02, thump(.1, 150, 70, .03), .6) for k in range(9)], (.1, throat(.7, [(0, 420), (.3, 560), (.7, 380)], [(900, 1.2, 1), (1900, 1.2, .5)], .3, .5) * env(.7, .15, .2), .3))
@sound("stasis", 1, stereo=True)
def _(i): return mix(1.8, (0, bell(1.8, 196, .5), .7), (0, swept(1.4, [(0, 2500), (1.4, 150)], .5) * env(1.4, .02, .5), .7), (.5, click(1400), .6), (1, click(1200), .4))

# Raum und Lauf
@sound("gate")
def _(i): return room(mix(1.3, (0, throat(.8, [(0, 48), (.4, 70), (.8, 52)], [(700, 1.4, 1), (1600, 1.3, .6)], .5, .1) * env(.8, .2, .3), .5), (0, crackle(.7, 60, 700, 3000), .3), (.75, thump(.4, 110, 45, .12), 1), (.75, modal(.5, 420, STEEL), .3)), .9, .4)
@sound("enter", 1, stereo=True)
def _(i): return mix(1.1, (0, whoosh(.9, 150, 800, .35, .8), 1), (.08, thump(.4, 100, 42, .12), .8), (.42, thump(.3, 90, 42, .08), .5))
@sound("gas_warn", 1, -5)
def _(i): return swept(1.1, [(0, 3000), (1.1, 5500)], .4) * env(1.1, .9, .05, 1.5)
@sound("gas_burst")
def _(i): return mix(.9, (0, swept(.8, [(0, 1200), (.8, 250)], .8) * env(.8, .006, .16), 1.2), (0, thump(.5, 140, 45, .12), 1), (.02, modal(.5, 1600, GLASS), .15))
@sound("coins", 2)
def _(i): return mix(.7, *[(k * .055 + r(0, .03), modal(.3, r(2600, 4300), GLASS), r(.3, .7)) for k in range(6)])
@sound("pay")
def _(i): return mix(.6, (0, thump(.12, 170, 90, .03), .6), *[(.03 + k * .07, modal(.35, r(2100, 3300), GLASS), .5) for k in range(3)])
@sound("bell_low", 1, stereo=True)
def _(i): return bell(7, 110)
@sound("bell_small", 1, stereo=True)
def _(i): return bell(2.6, 587.3, .45)
@sound("tick", 2, -6)
def _(i): return room(mix(.15, (0, click(1500 if i else 1150), 1), (.004, thump(.06, 320, 200, .012), .5)), .3, .25)

# Menü
@sound("ui_move", 2, -8)
def _(i): return mix(.09, (0, modal(.08, 880 + 60 * i, [(1, 1, .012), (2.7, .5, .007)]), 1))
@sound("ui_press", 1, -4)
def _(i): return mix(.3, (0, click(620), 1), (0, thump(.08, 180, 100, .02), .6), (.012, modal(.28, 1174.7, GLASS), .16))
@sound("ui_back", 1, -5)
def _(i): return mix(.22, (0, click(480), 1), (.05, click(360), .7))
@sound("paper", 2, -4)
def _(i): return mix(.5, (0, swept(.42, [(0, 2200), (.2, 4600), (.42, 2600)], .6) * env(.42, .1, .1), 1), (.05, crackle(.3, 70, 2000, 9000), .4))
@sound("chalk", 3, -6)
def _(i): return mix(.22, (0, swept(.18, [(0, 3200), (.18, 4300)], .25) * env(.18, .02, .05), 1), (0, crackle(.18, 120, 2500, 9000), .4))

# Ferne Laute der Stadt
@sound("far_bell", 1, -6, stereo=True, hall=(3, 1.2, 1500))
def _(i): return filt(bell(5, 146.8, .8), None, 1300)
@sound("far_owl", 2, -8, stereo=True, hall=(2.2, .8, 1800))
def _(i):
    hoot = lambda s, f: tone(s, [(0, f * .94), (s * .4, f), (s, f * .92)], (1, .12, .05)) * env(s, .05, s * .4)
    return mix(1.8, (0, hoot(.3, 390), .7), (.55, hoot(.14, 380), .5), (.75, hoot(.7, 400 - 15 * i), 1))
@sound("far_dog", 2, -9, stereo=True, hall=(2, 1, 1400))
def _(i):
    bark = lambda: throat(.2, [(0, 260), (.05, 420), (.2, 230)], [(700, 1.4, 1), (1500, 1.3, .7)], .35, .4) * env(.2, .012, .05)
    return mix(1.5, *[(k * r(.32, .42), bark(), 1) for k in range(2 + i)])
@sound("far_creak", 2, -9, stereo=True, hall=(1.6, .7, 2200))
def _(i): return throat(1.3, [(0, 28), (.5, 60 + 12 * i), (1.3, 33)], [(850, 1.2, 1), (1700, 1.2, .5)], .25, .02) * env(1.3, .4, .4)


# --- Umgebung: nahtlose Schleifen -----------------------------------------
def loop(x, fade=2.0):
    """Das Ende blendet in den Anfang über, die Schleife hat keinen Sprung."""
    k = int(fade * SR)
    a = np.sqrt(np.linspace(0, 1, k))[:, None]
    head = x[:k] * a + x[-k:] * a[::-1]
    return np.concatenate([head, x[k:-k]])


def wind(sec, low, high, gust):
    sides = []
    slow = np.convolve(rng.standard_normal(int(sec) + 9), np.hanning(5), "same")
    base = np.interp(np.arange(0, sec, .1), np.arange(len(slow)), slow)
    for _ in range(2):
        g = np.clip(base + .25 * np.interp(np.arange(0, sec, .1), np.arange(len(slow)), rng.permutation(slow)), -2, 2) / 2
        times = np.arange(0, sec, .1)
        x = swept(sec, list(zip(times, low * (high / low) ** (.5 + .5 * g))), .55)
        body = filt(noise(sec), 60, 260) * .5
        level = np.interp(t_(sec), times, .45 + gust * (.5 + .5 * g) ** 1.6)
        sides.append((x + body * .4) * level)
    return np.stack(sides, 1)


def night():
    x = wind(34, 260, 750, 1.0)
    # Pfeifen in den Gassen
    for c in range(2):
        x[:, c] += swept(34, [(0, 900), (9, 1250), (17, 850), (26, 1350), (34, 900)], .07) * .12 * (1 + np.sin(TAU * t_(34) / 11 + c)) / 2
    return loop(x)


def court():
    x = wind(34, 200, 480, .6) * .55
    fire = np.stack([crackle(34, 9), crackle(34, 9)], 1) * .5
    roar = np.stack([filt(noise(34), 90, 420) for _ in range(2)], 1) * .22
    flicker = 1 + .4 * filt(noise(34), None, 5)[:, None] * 40
    return loop(x + fire + roar * np.clip(flicker, .4, 1.8))


def hall():
    # Vor dem Domtor: tiefer Raumton mit schwebendem Orgelhauch
    x = wind(34, 140, 340, .5) * .8
    t = t_(34)
    for f in (73.4, 110, 146.8):
        for c in range(2):
            x[:, c] += .035 * np.sin(TAU * (f + .13 * (c - .5)) * t) * (1 + .5 * np.sin(TAU * t / (13 + f / 40)))
    return loop(x)


AMBIENCE = {"amb_night": night, "amb_court": court, "amb_cathedral": hall}


def save(name, x, peak):
    # Gleichanteil raus und Bass etwas zurück, sonst dröhnt es im Getümmel.
    x = sosfilt(butter(2, 32, "high", fs=SR, output="sos"), x, axis=0)
    if name != "heartbeat":
        x = x - .5 * sosfilt(butter(1, 130, "low", fs=SR, output="sos"), x, axis=0)
    x = x / np.max(np.abs(x)) * db(peak)
    # Stille am Ende abschneiden (unter -58 dB)
    loud = np.abs(x) if x.ndim == 1 else np.max(np.abs(x), axis=1)
    end = min(len(x), np.nonzero(loud > db(-58))[0][-1] + 400)
    x = x[:end].copy()
    fade = np.linspace(1, 0, 400)
    x[-400:] *= fade if x.ndim == 1 else fade[:, None]
    if x.ndim == 1:
        sf.write(OUT / f"{name}.wav", x, SR, subtype="PCM_16")
    else:
        sf.write(OUT / f"{name}.ogg", x, SR, format="OGG", subtype="VORBIS")


def main():
    want = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    global rng
    for name, (fn, count, peak, kw) in S.items():
        if want and name not in want: continue
        for i in range(count):
            # Eigene Saat je Klang: Einzelne Klänge lassen sich ändern, ohne die anderen anzufassen.
            rng = np.random.default_rng(zlib.crc32(f"{name}{i}".encode()))
            x = fn(i)
            if kw.get("hall"): x = room(x, kw["hall"][0], kw["hall"][1], kw["hall"][2], True)
            elif kw.get("stereo"): x = room(x, 1.4, .4, 4500, True)
            save(name if count == 1 else f"{name}_{i + 1}", x, peak)
    for name, fn in AMBIENCE.items():
        if want and name not in want: continue
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        x = fn()
        x = x / np.sqrt(np.mean(x ** 2)) * db(-26)
        x = np.clip(x, -.95, .95)
        sf.write(OUT / f"{name}.ogg", x, SR, format="OGG", subtype="VORBIS")


if __name__ == "__main__":
    main()
