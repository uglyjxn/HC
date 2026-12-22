"""Drei Fassungen je Geräusch, zum Anhören und Auswählen.

A Echt: Aufnahmen, trocken und natürlich. B Wuchtig: mehrere Schichten, Druck und Hall.
C Unheimlich: verstimmt, rückwärts, gläsern, viel Raum.
Aufruf: python3 tools/sound/choices.py <Quellen> <Ziel> [Name ...]

Quellen (Ordner nebeneinander, alles frei verwendbar):
  kenney     Kenney Impact, RPG, Interface, Casino, UI Audio, CC0 (github.com/ETdoFresh/kenney.nl)
  vcsl       Versilian Community Sample Library, CC0 (github.com/sgossner/VCSL)
  _fastmotion_sfx  SFX Kit, CC0 (npm @fastmotion/sfx)
  doom       Klänge aus freedoom2.wad, BSD-3-Clause (Debian/Ubuntu: freedoom)
"""
import fnmatch
import sys
import zlib
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, sosfilt, butter
import effects as fx

SR = fx.SR
INDEX = {}
CACHE = {}


def index(base):
    for path in sorted(Path(base).rglob("*")):
        if path.suffix.lower() in (".wav", ".ogg", ".flac") and path.stat().st_size > 1000:
            name = ("D_" if "doom" in path.parts else "") + path.stem
            INDEX.setdefault(name, path)


def load(pattern, take):
    names = fnmatch.filter(INDEX, pattern)
    if not names:
        raise KeyError(pattern)
    name = sorted(names)[take % len(names)]
    if name not in CACHE:
        x, sr = sf.read(INDEX[name], always_2d=True)
        x = x.mean(1)[:sr * 9]
        if sr != SR:
            x = resample_poly(x, SR, sr)
        loud = np.nonzero(np.abs(x) > .02 * np.max(np.abs(x)))[0]
        x = x[max(0, loud[0] - 60):loud[-1] + 1]
        CACHE[name] = x / np.max(np.abs(x))
    return CACHE[name].copy()


def layer(text, take):
    """'quelle @0.1 g-6 p-5 h200 l4000 x0.5 o0.1 f0.2 r' oder '=thump(.4, 120, 40, .1) @0 g-3'"""
    if text.startswith("="):
        code, _, rest = text[1:].partition(" ;")
        x = eval(code, {**vars(fx), "i": take})
        x = x / (np.max(np.abs(x)) + 1e-9)
        words = rest.split()
    else:
        words = text.split()
        x = load(words.pop(0), take)
    at, gain, back = 0.0, 0.0, False
    for w in words:
        k, v = w[0], w[1:]
        if k == "@": at = float(v)
        elif k == "g": gain = float(v)
        elif k == "p":
            step = 2 ** (float(v) / 12)
            x = np.interp(np.arange(0, len(x) - 1, step), np.arange(len(x)), x)
        elif k == "o": x = x[int(float(v) * SR):]
        elif k == "x":
            x = x[:int(float(v) * SR)].copy()
            n = min(len(x), int(.35 * len(x)))
            x[-n:] *= np.linspace(1, 0, n) ** 1.5
        elif k == "h": x = fx.filt(x, float(v))
        elif k == "l": x = fx.filt(x, None, float(v))
        elif k == "f": x[:int(float(v) * SR)] *= np.linspace(0, 1, len(x[:int(float(v) * SR)])) ** 2
        elif k == "d": x = fx.drive(x, float(v))
        elif k == "r": x = x[::-1].copy()
    m = min(len(x), 60)
    x[:m] *= np.linspace(0, 1, m)
    x[-m:] *= np.linspace(1, 0, m)
    return at, x, fx.db(gain)


# name: (Zahl der Aufnahmen, A, B, C). Jede Fassung ist eine Liste von Schichten.
# "~sek,anteil,höhen" am Ende ist Hall.
R = {
 # --- Elias
 "sabre": (3, ["swish-medium", "knifeSlice* g-6 p2"],
              ["whoosh-fast-hard p-2", "knifeSlice* g-3 p-3", "=whoosh(.3,300,1800+200*i) ; g-3", "impactPlate_light_00* g-16 @.05 h1500"],
              ["whoosh-fast-soft p3", "drawKnife* p5 g-6 x.35", "Triangle1_Hit_v1* g-20 @.05 x.4", "~.8,.35,6000"]),
 "sabre_spin": (1, ["whoosh-medium-medium", "knifeSlice2 g-4 @.08", "swish-hard g-4 @.16"],
              ["whoosh-medium-hard p-3", "swish-hard @.12 p-4", "knifeSlice g-2 p-5 @.1", "=thump(.4,150,50,.1) ; g-3 @.1", "~.5,.25,4000"],
              ["reverse-whoosh-short-strong x.5", "drawKnife2 p3 g-4 @.15", "susCymb1_scrape_1 g-10 x.8 @.1", "~1.2,.4,6000"]),
 "spear": (3, ["swish-soft p3", "clothBelt* g-8 p2"],
              ["whoosh-fast-medium p1", "knifeSlice* p-1 g-5 @.03", "=thump(.15,220,90,.04) ; g-5"],
              ["swish-medium p6", "impactGlass_light_00* g-14 @.05", "~.7,.4,7000"]),
 "spear_throw": (1, ["swish-hard", "whoosh-medium-soft g-4 @.05"],
              ["whoosh-fast-hard p-4", "whoosh-medium-hard g-2 @.08", "drawKnife1 g-6 p-2", "=thump(.3,170,55,.08) ; g-3"],
              ["reverse-whoosh-short-soft x.4", "whoosh-slow-soft @.2 p5", "Triangle3_Roll* g-16 x.8 @.1", "~1,.4,7000"]),
 "heavy_swing": (2, ["whoosh-slow-medium x.6 p2", "cloth* g-6"],
              ["whoosh-medium-hard p-7 x.7", "=whoosh(.45,120,600,.4,.8) ; g-1", "creak* g-14 p-4 x.4"],
              ["whoosh-slow-hard p-5 x.8 r", "doorOpen_* p-8 g-8 x.5", "~1,.35,2500"]),
 "door_slam": (2, ["doorClose_*", "impactWood_heavy_00* g-3"],
              ["impactWood_heavy_00* p-5", "D_DORCLS p-3 g-6 x.6", "BDrumNew_hit_v7_rr* g-1 x.6", "impactMetal_heavy_00* g-12 p-4", "~.7,.35,3500"],
              ["impactPlank_medium_00* p-9", "gong_2_mp g-10 x1.2 p-5", "doorClose_* p-10 g-3", "~1.8,.5,2500"]),
 "door_guard": (3, ["impactPlank_medium_00*", "impactWood_medium_00* g-6"],
              ["impactWood_heavy_00* p-2", "impactMetal_medium_00* g-7", "=thump(.2,180,70,.05) ; g-3"],
              ["BrakeDrum1_YarnM_v* x.6 g-3", "impactWood_medium_00* p-6", "~.9,.4,4000"]),
 "gun_shot": (3, ["D_SHOTGN x.8"],
              ["D_SHOTGN p-3", "D_DSHTGN g-2", "BDrumNew_hit_v7* g0 x.5", "cinematic-slam-big g-8 x.7", "~1,.4,4000"],
              ["D_RLAUNC p-2 x.7 g-3", "D_DSHTGN p-5", "impactGlass_heavy_00* g-10 @.05", "~2,.55,3000"]),
 "gun_slug": (1, ["D_DSHTGN p-2", "D_PISTOL p-7 g-3"],
              ["D_DSHTGN p-5 d3", "D_BAREXP p-2 g-3", "cinematic-slam-massive g-4 x1.3", "=thump(.8,190,34,.22) ; g0", "~1.6,.45,3500"],
              ["D_RXPLOD p2 x1.4 g-2", "D_DSHTGN p-7", "gong_mf g-12 x2", "~2.4,.6,2500"]),
 "gun_reload": (1, ["metalLatch", "metalClick @.3", "mechanical-latch-heavy @.55"],
              ["D_DBOPN", "D_DBLOAD @.33", "metalClick @.45 p-2", "D_DBCLS @.55 p-1", "mechanical-lock-heavy g-6 @.55"],
              ["Ratchet1_Slow_rr1_Mid g-8 x.45", "mechanical-latch-light @.3 p-4", "mechanical-lock-heavy @.55 p-5", "~.8,.4,4000"]),
 "gun_aim": (1, ["metalClick p2"], ["mechanical-latch-heavy p2", "D_SGCOCK g-6 x.25"], ["mechanical-ratchet-light x.2", "~.5,.3,5000"]),
 "cast": (2, ["swish-soft p2" , "impactGlass_light_00* g-9"],
              ["D_FIRSHT p5 x.5 g-4", "whoosh-fast-hard p4", "impactGlass_medium_00* g-7", "~.6,.3,7000"],
              ["reverse-whoosh-short-soft p7 x.3", "sus_D5_r01_main g-3 x.9 @.1", "~1.6,.5,7000"]),
 "pickup": (1, ["metalClick p7", "impactGlass_light_001 g-4 p4"], ["money-coin-drop x.4", "shimmer-short-sparkle g-6"], ["HB_1 x1 p5", "~1,.4,8000"]),
 "dash": (3, ["cloth*", "swish-soft g-4"],
              ["whoosh-fast-medium p-3", "=whoosh(.32,240,1300,.2,.7) ; g-3", "clothBelt* g-6", "=thump(.15,130,55,.04) ; g-5"],
              ["whoosh-fast-soft p-2 r", "appear-dissolve g-6 x.4", "~.8,.4,4500"]),
 "hurt": (3, ["D_OOF", "impactPunch_medium_00* g-4"],
              ["D_PLPAIN p-1 x.55", "impactPunch_heavy_00* g0", "=thump(.25,180,60,.07) ; g-3"],
              ["D_OUCH p-4", "impactSoft_heavy_00* p-3", "susCymb1_bow_7 g-16 x.7", "~1.2,.45,3000"]),
 "death": (1, ["D_PLDETH p-1", "impactSoft_heavy_001 @.55", "clothBelt2 @.5 g-6"],
              ["D_PDIEHI p-3", "cinematic-slam-massive g-3", "gong_f g-9 p-5", "~2,.4,3000"],
              ["D_PLDETH p-6 g-3", "chimes_D4_ff* p-5 g-4", "faller-2s-soft g-6", "~3,.6,2200"]),
 "second_breath": (1, ["D_GETPOW p-3 g-4", "HB_2 @.1"],
              ["riser-1s-strong g-3", "cinematic-drum-big @.95", "BellTree_Stroke_4_Mid @.9 g-6 x1.4", "~1.6,.4,5000"],
              ["gong_p r x1.4", "chimes_D4_ff* p7 @1 g-3", "sus_D4_r01_main @1 g-3", "~3,.6,5000"]),
 "heal": (1, ["props-drip p-3", "sus_D5_r01_main @.12 x1.2 g-3", "sus_A4_r01_main @.02 x1.2 g-5"],
              ["shimmer-medium-soft", "sus_D4_r01_main g-2", "sus_F#4_r01_main @.1 g-3", "sus_A4_r01_main @.2 g-3", "~1.4,.4,6000"],
              ["windchimes_asc1 x1.6 g-5", "HB_3 g-2", "~2.4,.5,6000"]),
 "ultimate": (1, ["gong_f x2.4", "BDrumNew_hit_v7_rr1_Sum"],
              ["cinematic-thunder-massive g-1 x2.4", "cinematic-metal-massive g-3", "gong_fff g-2 x3", "=thump(1.4,160,30,.5) ; g0", "~2,.4,4500"],
              ["riser-1s-soft x.9 g-4", "chimes_D4_ff* @.5 p-12", "cinematic-metal-big p-5 @.5 g-2", "D_BSPACT p-10 g-10 @.4", "~3.5,.6,3000"]),
 "heartbeat": (1, ["BDrumNew_hit_v3_rr1_Sum l200 x.22", "BDrumNew_hit_v2_rr1_Sum l200 x.3 @.24 g-3"],
              ["cinematic-drum-big l160 x.25", "BDrumNew_hit_v5_rr1_Sum l160 @.22 x.35 g-2"],
              ["HDrumL_HitMuted_v2_rr1_Sum p-7 x.4", "HDrumL_HitMuted_v2_rr2_Sum p-8 @.28 g-3 x.5", "~.8,.3,900"]),
 "step": (5, ["footstep_concrete_00* x.25"], ["footstep0* x.3", "footstep_concrete_00* g-6 p-3 x.2"], ["footstep_concrete_00* p-5 x.3", "~.7,.35,2500"]),
 # --- Treffer
 "hit": (4, ["impactPunch_medium_00*", "chop g-8"],
              ["impactPunch_heavy_00*", "chop g-3 p-2", "=thump(.2,230,70,.045) ; g-2", "knifeSlice* g-10"],
              ["impactSoft_heavy_00* p-2", "impactPlank_medium_00* p7 g-8", "impactGeneric_light_00* g-8 p-5", "~.5,.3,4000"]),
 "hit_heavy": (3, ["impactPunch_heavy_00* p-2", "impactWood_heavy_00* g-7"],
              ["impactPunch_heavy_00* p-4 d2", "boom-hit-strong g-3 x.6", "impactMining_00* g-6", "=thump(.4,210,42,.11) ; g0", "~.5,.3,4000"],
              ["BDrumNew_hit_v7* x.5", "impactPlank_medium_00* p-3 g-3", "D_CLAW p-5 g-6", "~1.1,.45,3000"]),
 "hit_armor": (4, ["impactPlate_medium_00*"],
              ["impactPlate_heavy_00*", "impactMetal_heavy_00* g-3", "impactPunch_medium_00* g-3"],
              ["Anvil_Hit?_v2* g-3 x.8", "impactTin_medium_00* p-5", "~.8,.35,6000"]),
 "armor_break": (1, ["impactPlate_heavy_002", "metalPot1 @.06", "metalPot3 @.2 g-4"],
              ["cinematic-metal-big g-2 x1.2", "impactPlate_heavy_001 p-3", "impactGlass_heavy_000 g-5 @.03", "metalPot2 @.15 g-4", "~.8,.35,5000"],
              ["Anvil_Hit1_v3* x1.6", "impactGlass_heavy_002 p-4", "BrakeDrum2_Hammer1_v2* @.1 g-4 x1", "~1.8,.5,5000"]),
 "crit": (1, ["impactGlass_medium_002 p2"], ["Anvil_Hit3_v3* p5 x.5", "impactGlass_heavy_003 g-4"], ["Fing_Cymb x1", "~1,.4,9000"]),
 "wall_slam": (2, ["impactMining_00*", "impactSoft_heavy_00* p-3 g-2"],
              ["cinematic-slam-big x.9", "impactMining_00* p-5", "=thump(.5,150,36,.14) ; g0", "~.8,.35,3000"],
              ["impactMining_00* p-9", "gong_2_mp x1 p-7 g-8", "BDrumNew_hit_v5* g-2 x.6", "~1.6,.5,2000"]),
 # --- Gegner
 "enemy_die": (3, ["D_PODTH*"],
              ["D_BGDTH* p-3", "impactSoft_heavy_00* g-3", "=thump(.3,170,50,.08) ; g-4", "appear-dissolve g-8 @.2", "~.7,.3,4000"],
              ["D_PODTH* p-7 g-2", "faller-1s-soft p3 g-8", "D_SKLDTH p-5 g-4 @.1", "~2,.55,3500"]),
 "enemy_die_big": (2, ["D_BRSDTH p-2"],
              ["D_KNTDTH p-4", "cinematic-slam-big g-4", "D_BSPDTH p-2 g-5", "~1.2,.4,3500"],
              ["D_CYBDTH p-4 g-2 x3", "gong_mf p-7 g-6 x3", "~3,.6,2200"]),
 "enemy_fall": (1, ["D_PDIEHI l3500", "impactSoft_heavy_002 @1.2 g-10 l900"],
              ["D_PODTH1 p-4", "faller-1s-strong g-5", "boom-hit-soft @1.4 g-5", "~1.8,.6,2000"],
              ["D_PEDTH p-2 l2500", "faller-2s-soft g-4 p-3", "~3.2,.8,1800"]),
 "spawn": (2, ["D_BGACT p-2", "impactMining_00* g-9"],
              ["reverse-whoosh-short-strong", "D_BGSIT* p-4 @.45", "cinematic-drum-big @.45 g-4 x.7", "~.8,.3,3500"],
              ["reverse-whoosh-medium-soft x.9", "D_SKEACT p-3 x1 @.4 g-4", "susCymb1_bow_13 g-14 x1.2", "~2,.5,3500"]),
 "warn": (2, ["creak* p3 x.35", "drawKnife* g-2 x.4"],
              ["reverse-whoosh-short-soft", "drawKnife* p-3 g-5 x.4", "D_CLAW g-9 r"],
              ["susCymb1_bow_17 x.6 p3 f.1", "HB_1 r x.5 g-6", "~.8,.35,6000"]),
 "warn_heavy": (1, ["D_SGTSIT p-3 x.8", "creak3 g-8 p-4"],
              ["reverse-whoosh-medium-strong x.9", "D_BRSSIT p-4 x.9 g-2", "Timpani1_Roll_v5* x.9 g-5 f.3"],
              ["gong_scrape_mf x1 f.3", "D_BSPSIT p-8 g-3", "~1.6,.45,3000"]),
 "enemy_swing": (3, ["swish-hard p-3", "D_SKESWG g-6"],
              ["whoosh-fast-hard p-5", "D_CLAW g-4 p-2", "=whoosh(.32,240,1100+150*i) ; g-3"],
              ["whoosh-medium-soft p-5 x.45", "D_CLAW p-7 g-3", "~.8,.4,3000"]),
 "bite": (2, ["D_SGTATK x.5", "chop @.12"],
              ["D_SGTATK p-4 x.6", "D_CLAW @.08", "impactPlank_medium_00* p4 g-5 @.12"],
              ["D_VILATK p-3 x.6 g-3", "slapstick_quiet_rr* @.12 p-3", "~.7,.35,3500"]),
 "howl": (1, ["=throat(1.6,[(0,190),(.35,390),(1,375),(1.6,230)],[(520,1.3,1),(980,1.25,.6),(2300,1.2,.15)],.06,.12)*env(1.6,.25,.55) ;", "D_DMACT p2 g-10", "~1.2,.3,4000"],
              ["D_VILSIT p-2", "=throat(1.7,[(0,140),(.4,290),(1.1,270),(1.7,150)],[(480,1.3,1),(950,1.25,.6)],.2,.2)*env(1.7,.2,.5) ; g-3", "boom-hit-medium g-6", "~1.4,.4,3500"],
              ["susCymb1_bow_20 x1.8 p-3 f.3", "=throat(1.8,[(0,230),(.5,420),(1.8,260)],[(600,1.2,1),(1250,1.2,.5)],.05,.3)*env(1.8,.5,.5) ; g-2", "~3.2,.7,3500"]),
 "charge": (1, ["D_HOOF p-3", "D_HOOF p-4 @.28 g-2", "D_BGACT g-6"],
              ["whoosh-slow-hard x.8 p-4", "D_HOOF p-6", "D_HOOF p-7 @.22", "D_HOOF p-6 @.44", "D_BRSSIT p-3 g-6 x.8"],
              ["riser-1s-soft p-5 x.8", "HDrumL_Hit_v3_rr1_Sum x.4", "HDrumL_Hit_v3_rr2_Sum @.2 x.4", "HDrumL_Hit_v3_rr1_Sum @.38 x.4", "~1.2,.4,2500"]),
 "shot": (3, ["D_FIRSHT p2 x.6"],
              ["D_FIRSHT p-1 x.7", "whoosh-fast-hard p-2 g-3", "=thump(.2,200,70,.05) ; g-5"],
              ["D_PLASMA p-5 x.6 g-3", "whoosh-fast-soft p-5", "sus_G#5_r01_main g-12 x.5", "~1.2,.45,4500"]),
 "summon": (1, ["D_VILATK x1.4"],
              ["D_MANATK p-3", "riser-1s-soft g-5", "impactMining_001 p-5 @.9", "~1.2,.4,3500"],
              ["chimes_C4_ff* p-9 r x1.2 g-3", "D_VILACT p-7", "susCymb1_bow_7 g-10 x1.4", "~2.6,.6,2800"]),
 "blink": (1, ["D_TELEPT p3 x.6"], ["reverse-whoosh-short-strong x.35", "appear-burst @.2", "=thump(.3,110,45,.08) ; g-3 @.2"], ["gong_p r x.5", "appear-dissolve @.25", "HB_3 @.25 g-9", "~1.4,.5,4500"]),
 "blast": (3, ["D_BAREXP"],
              ["D_BAREXP p-4", "cinematic-slam-big g-2 x.9", "impactMining_00* g-5", "~.9,.35,3500"],
              ["D_FIRXPL p-6", "BDrumNew_hit_v7* g-1", "impactGlass_heavy_00* p-7 g-8 @.05", "~1.8,.5,2500"]),
 "toll": (2, ["impactBell_heavy_00*", "impactMining_00* g-8"],
              ["impactBell_heavy_00* p-7", "chimes_D4_ff* p-12 g-2 x2.2", "cinematic-slam-big g-4", "~1.2,.35,4000"],
              ["chimes_C4_ff* p-17 x2.6", "gong_2_f p-4 g-7 x2", "~2.8,.55,2500"]),
 "hands": (1, ["time-clock x3.4", "whoosh-slow-medium g-4 @.2", "whoosh-slow-medium g-4 @1.4", "whoosh-slow-medium g-4 @2.5"],
              ["whoosh-slow-hard p-5", "whoosh-slow-hard p-4 @.9", "whoosh-slow-hard p-3 @1.8", "whoosh-slow-hard p-2 @2.6", "mechanical-ratchet-heavy g-6", "mechanical-ratchet-heavy g-6 @1.2", "mechanical-ratchet-heavy g-6 @2.4", "~.8,.3,3500"],
              ["gong_scrape_mf x3.4 p-3", "Ratchet1_Slow_rr1_Mid g-12 x3", "~2,.5,3000"]),
 "bark": (3, ["=throat(.7,[(0,95+7*i),(.15,118+9*i),(.7,72)],[(520,1.3,1),(1100+130*i,1.25,.6),(2400,1.2,.25)],.12,.12)*env(.7,.05,.2) ;"],
              ["D_MNPAIN p-5 x.8", "D_POSIT* p-6 g-5 x.7", "~.9,.35,3000"],
              ["D_VILSIT p-6 x.9 g-2", "D_KEENPN p-5 g-6", "~2,.6,2500"]),
 "boss_phase": (1, ["D_BRSSIT", "gong_f g-5 x3"],
              ["D_CYBSIT p-3 x2.8 g-1", "cinematic-metal-massive g-2", "chimes_D4_ff* p-12 g-3 x3", "=thump(1.6,130,28,.6) ; g0", "~2,.4,3500"],
              ["gong_fff p-5 x3.4", "D_VILSIT p-8 @.2", "chimes_C4_ff* p-12 g-3 @.3 x3", "~4,.65,2500"]),
 # --- Segen
 "lightning": (3, ["cinematic-thunder-big x1", "slapstick_rr* g-3 h800"],
              ["cinematic-thunder-massive x1", "slapstick_rr* g-1", "D_BAREXP g-5 p3", "=crackle(.25,260,1500,9000)*np.linspace(1,0,int(.25*SR)) ; g-6"],
              ["D_PLASMA p7 x.4", "impactGlass_heavy_00* p5 g-4", "cinematic-thunder-big g-6 x1.2 p-4", "~1.6,.45,7000"]),
 "wave": (2, ["boom-hit-soft x.6", "whoosh-medium-soft g-4 x.5"],
              ["boom-hit-strong x.8", "whoosh-medium-hard p-3 x.7 g-2", "HDrumL_Hit_v3* g-3 x.5"],
              ["gong_2_mp x1.4 f.03", "whoosh-slow-soft g-5 x.8", "~1.8,.45,3500"]),
 "freeze": (2, ["impactGlass_heavy_00*", "glass_00* g-5 @.08"],
              ["impactGlass_heavy_00* p-4", "impactGlass_medium_00* @.06", "impactMining_00* g-6", "shimmer-short-bright g-10", "~.8,.35,7000"],
              ["windchimes_fastAsc1 x1.2 g-4", "impactGlass_medium_00* p7", "susCymb1_bow_13 p5 g-12 x1", "~2.2,.5,8000"]),
 "frost": (2, ["impactGlass_light_00*"], ["impactGlass_medium_00* p2", "swish-soft p6 g-6"], ["Triangle?_HitM_v1* x.6 g-3", "impactGlass_light_00* p7 g-5", "~1.2,.45,9000"]),
 "burn": (2, ["D_FLAMST"], ["D_FLAME x.8 p-2", "D_FLAMST g-3", "whoosh-fast-soft p-5 g-4"], ["D_FLAMST r x.6", "D_FLAME p-5 g-3", "~1,.4,3500"]),
 "poison": (2, ["D_SLOP x.5", "props-drip g-6"], ["D_SLOP p-4 x.7", "pop-medium-bubble g-5 @.05", "pop-small-bubble g-5 @.18"], ["pop-large-bubble p-7", "D_SKEACT p2 g-9 x.6", "~1.2,.45,3000"]),
 "curse": (2, ["D_BSPACT p-3 x.6"], ["reverse-whoosh-short-soft p-3", "D_PEPAIN p-5 g-4 x.7"], ["susCymb1_bow_7 x.8 p2 f.1", "D_SKEACT p4 g-6 x.7 o.6", "~1.6,.5,4000"]),
 "riders": (1, ["D_HOOF", "D_HOOF @.2 p1", "D_HOOF @.42 p-1", "whoosh-slow-medium g-3"],
              ["D_HOOF p-3", "D_HOOF @.17 p-2", "D_HOOF @.33 p-4", "D_HOOF @.5 p-3", "whoosh-slow-hard g-1", "D_MANSIT p2 g-8", "~.8,.3,3500"],
              ["HDrumL_Hit_v3* x.3", "HDrumL_Hit_v2* @.15 x.3", "HDrumL_Hit_v3* @.3 x.3", "HDrumL_Hit_v3* @.45 x.3", "D_PESIT p-3 g-3", "riser-1s-soft g-8", "~2,.55,3500"]),
 "stasis": (1, ["time-clock x1.2", "HB_2 @.9"], ["cinematic-metal-big x1.6", "time-clock p-7 g-3 x1.4", "faller-1s-strong g-6", "~1.4,.4,4000"], ["gong_mf r x1.2 p-3", "chimes_E4_ff* @1.2 p-2 g-3 x1.8", "~3,.6,3500"]),
 # --- Raum
 "gate": (1, ["creak2", "doorClose_2 @.7"],
              ["D_DOROPN p-3 x1.3", "creak1 p-5 g-4", "impactMetal_heavy_001 @1.1 p-4", "BDrumNew_hit_v5_rr1_Sum @1.1 x.5", "~1.2,.4,3000"],
              ["creak3 p-10", "Ratchet2_Slow_rr1_Mid p-5 g-8 x1.2", "doorClose_4 @1.2 p-8", "~2.4,.6,2200"]),
 "enter": (1, ["doorOpen_1", "footstep03 @.4 g-6"], ["D_DORCLS p-2 x1", "impactWood_heavy_002 p-4 @.6 g-2", "~1.2,.4,2500"], ["doorOpen_2 p-7", "whoosh-slow-soft g-5 p-4", "~2.2,.6,2000"]),
 "gas_warn": (1, ["=swept(1.1,[(0,3000),(1.1,5500)],.4)*env(1.1,.9,.05,1.5) ;", "metalClick g-8"], ["riser-1s-soft h900 x1", "D_FLAME g-6 h1500"], ["susCymb1_cresc_1.5s x1.1 g-3", "~.8,.3,8000"]),
 "gas_burst": (1, ["D_FLAMST p-2", "whoosh-fast-medium g-4"], ["D_FIRXPL", "D_FLAME p-3 g-3", "=thump(.4,140,45,.1) ; g-2"], ["D_FIRXPL p-7", "impactGlass_heavy_004 g-6", "~1.4,.45,3000"]),
 "coins": (2, ["handleCoins*"], ["money-coins-pour x.8", "handleCoins2 g-4"], ["chipsHandle* p-3", "HB_1 g-9 p3 x.8", "~1,.35,6000"]),
 "pay": (1, ["money-coin-drop"], ["handleCoins", "money-coin-stack g-2 @.1", "bookPlace1 g-6"], ["money-coin-spin x.9 p-3", "~1.2,.4,6000"]),
 "bell_low": (1, ["chimes_D4_ff* x5"], ["impactBell_heavy_002 p-9", "chimes_D4_ff* p-12 x6 g-1", "gong_mf g-9 x4", "~2.4,.4,3500"], ["chimes_C4_ff* p-15 x7", "susCymb1_bow_7 p-9 g-14 x3 f.5", "~4,.65,2000"]),
 "bell_small": (1, ["HB_2 x2.4"], ["chimes_D4_ff* p12 x2.6", "impactBell_heavy_004 p5 g-6"], ["HB_3 p-4 x2.8", "~2.6,.55,5000"]),
 "tick": (2, ["tick_00*"], ["mechanical-switch-light p-3", "impactWood_light_00* g-4", "~.4,.25,4000"], ["Ratchet1_Slow_rr1_Mid x.08 p-3", "~.9,.4,3500"]),
 # --- Menü
 "ui_move": (2, ["cardSlide* x.12"], ["click-hover-medium"], ["rollover* p-3", "~.4,.25,6000"]),
 "ui_press": (1, ["bookPlace2 x.3", "metalClick g-6"], ["mechanical-latch-heavy p-2", "impactWood_medium_001 g-3"], ["HB_1 x.8 g-4", "click-latch-medium p-4", "~1,.4,6000"]),
 "ui_back": (1, ["bookClose x.35"], ["mechanical-latch-light p-3", "impactWood_light_002"], ["click-latch-soft p-7", "HB_3 g-9 p-3 x.5", "~.8,.4,4000"]),
 "paper": (2, ["bookFlip*"], ["foley-paper-slide", "bookOpen g-3"], ["bookFlip* p-6", "~1,.4,3500"]),
 "chalk": (3, ["writing-chalk-tick"], ["writing-chalk-draw x.35"], ["writing-chalk-draw p-5 x.4", "~.6,.35,5000"]),
 # --- Ferne
 "far_bell": (1, ["chimes_D4_ff* x5 l1800", "~3,.9,1600"], ["impactBell_heavy_002 p-12 l900", "chimes_G#3_ff* p-11 l1200 x6", "~3.5,1.2,1200"], ["chimes_C4_ff* p-19 l900 x7", "HB_2 l1500 g-14 @2.5 p-7", "~5,1.6,1200"]),
 "far_owl": (2, ["=S['far_owl'][0](i) ;", "~1.6,.5,2500"], ["=S['far_owl'][0](i) ; p-4", "~3,1.2,1600"], ["=S['far_owl'][0](i) ; p4 r", "~4,1.5,2000"]),
 "far_dog": (2, ["=S['far_dog'][0](i) ;", "~1.4,.6,2000"], ["D_DMACT p1 l1200 x.8", "D_DMACT p2 l1200 x.6 @1", "~2.6,1.2,1300"],
              ["=throat(2.6,[(0,240),(.7,470),(1.7,450),(2.6,250)],[(560,1.25,1),(1050,1.2,.4)],.03,.1)*env(2.6,.5,.9) ; l1500", "~4,1.4,1400"]),
 "far_creak": (2, ["creak* l2500", "~1.2,.5,2000"], ["D_DOROPN p-5 l1500", "~2.4,1,1500"], ["creak* p-11 l1800", "susCymb1_bow_7 g-14 p-7 x2 l1500 f.5", "~3.5,1.2,1500"]),
}
ORDER = "ABC"


def make(name, option, take):
    fx.rng = np.random.default_rng(zlib.crc32(f"{name}{option}{take}".encode()))
    layers = R[name][1 + ORDER.index(option)]
    hall = [l for l in layers if l.startswith("~")]
    parts = [layer(l, take) for l in layers if not l.startswith("~")]
    n = max(int(at * SR) + len(x) for at, x, _ in parts)
    out = np.zeros(n + 1)
    for at, x, gain in parts:
        a = int(at * SR)
        out[a:a + len(x)] += x * gain
    if hall:
        seconds, wet, bright = (float(v) for v in hall[0][1:].split(","))
        out = fx.room(out, seconds, wet, bright, stereo=seconds > 1.5)
    out = sosfilt(butter(2, 32, "high", fs=SR, output="sos"), out, axis=0)
    return level(out)


def level(x, target=-15.0):
    """Gleiche Lautheit der lautesten 80 ms, Spitzen weich begrenzt. So entscheidet der Klang, nicht der Pegel."""
    m = x if x.ndim == 1 else x.mean(1)
    k = int(.08 * SR)
    weighted = fx.filt(np.pad(m, (0, k)), 120)
    power = np.convolve(weighted ** 2, np.ones(k) / k, "valid").max()
    x = x * fx.db(target) / np.sqrt(power + 1e-12)
    x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .3 * np.tanh((np.abs(x) - .6) / .3)), x)
    loud = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    end = min(len(x), np.nonzero(loud > fx.db(-55))[0][-1] + 400)
    x = x[:end].copy()
    fade = np.linspace(1, 0, min(400, end))
    x[-len(fade):] *= fade if x.ndim == 1 else fade[:, None]
    return x


def main():
    source, target, *want = sys.argv[1:]
    index(source)
    target = Path(target)
    target.mkdir(parents=True, exist_ok=True)
    missing = []
    for name in want or R:
        for option in ORDER:
            for take in range(R[name][0]):
                try:
                    x = make(name, option, take)
                except KeyError as e:
                    missing.append((name, option, str(e)))
                    break
                sf.write(target / f"{name}.{option}.{take + 1}.wav", x, SR, subtype="PCM_16")
    print("fehlt:", missing)


if __name__ == "__main__":
    main()
