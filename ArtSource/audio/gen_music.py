"""Slot Battler background music: three warm acoustic loops, synthesized with numpy only.

    python gen_music.py              writes music_home, music_slot, music_battle (16-bit mono, 22050 Hz)
    python gen_music.py music_slot   only this one
    python gen_music.py --out DIR    write somewhere else

Instruments are built from sine partials (plucked strings, marimba, ocarina, horn, tuba) plus filtered noise (shaker,
brush), so nothing is a raw square wave. Melodies stay below about 900 Hz and the mix is dark, which leaves the
bright range to the sound effects. Everything is added into a circular buffer and the room reverb is circular too,
so the loop point is seamless. The three loops are levelled to the same K-weighted loudness (LOUDNESS).
"""
import os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Audio")
SR = 22050
HR = SR * 2            # internal rate
LOUDNESS = -21.0       # K-weighted, dB; the in-game volume is set in Sfx.cs (MusicVolume)
PEAK = 0.70            # about -3 dBFS

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(n):
    """'A4' -> 69, 'F#5', 'Bb3'; numbers pass through."""
    if not isinstance(n, str):
        return n
    s, i = NOTE[n[0]], 1
    while n[i] in "#b":
        s += 1 if n[i] == "#" else -1
        i += 1
    return s + 12 * (int(n[i:]) + 1)


def hz(n):
    return 440.0 * 2 ** ((midi(n) - 69) / 12)


# ---------------------------------------------------------------------------------------------------------------
# Instruments: fn(freq, seconds) -> samples. Plucked ones ring on past their length, held ones stop.
# ---------------------------------------------------------------------------------------------------------------
def T(dur):
    return np.arange(int(dur * HR)) / HR


def band(x, lo=None, hi=None, order=2):
    """Band-limit by FFT (circular: use on noise or on a whole loop)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / HR)
    if hi:
        X = X / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        X = X * (f / lo) ** order / np.sqrt(1 + (f / lo) ** (2 * order))
    return np.fft.irfft(X, len(x))


_noise = np.random.default_rng(7).uniform(-1, 1, HR * 4)
_noise_cache = {}


def hiss(n, lo, hi, seed=0):
    if (lo, hi) not in _noise_cache:
        y = band(_noise, lo, hi)
        _noise_cache[(lo, hi)] = y / np.sqrt(np.mean(y ** 2))
    y = _noise_cache[(lo, hi)]
    i = (seed * 7919) % (len(y) - n)
    return y[i:i + n]


def pluck(f, tau, pos=0.27, bright=1.2, damp=0.35, nmax=14, body=0.0):
    """Plucked string: harmonics shaped by the pluck position, the high ones die first."""
    t = T(tau * 5)
    y = np.zeros(len(t))
    for k in range(1, nmax + 1):
        fk = f * k * np.sqrt(1 + 0.00012 * k * k)
        if fk > 9000:
            break
        y += np.sin(np.pi * k * pos) / k ** bright * np.sin(2 * np.pi * fk * t) * np.exp(-t / tau * (1 + damp * (k - 1)))
    if body:
        y += body * np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.03)
    return y * np.minimum(1, t / 0.003) * np.clip((t[-1] - t) / 0.03, 0, 1)


def ukulele(f, dur):
    return pluck(f, 0.42, pos=0.21, bright=1.0, damp=0.3, body=0.12)


def pizz(f, dur):
    return pluck(f, 0.15, pos=0.3, bright=1.05, damp=0.22, body=0.25)


def bass(f, dur):
    y = pluck(f, min(0.55, 0.25 + dur * 0.3), pos=0.22, bright=1.15, damp=0.4, nmax=10)
    t = np.arange(len(y)) / HR
    end = np.clip(1 - (t - dur) / 0.08, 0, 1)   # the finger stops the string
    return y * end


def marimba(f, dur):
    tau = 0.34 * (440 / f) ** 0.45
    t = T(tau * 5)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / tau)
    y += 0.3 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / (tau * 0.25))
    if f * 9.4 < 9000:
        y += 0.06 * np.sin(2 * np.pi * f * 9.4 * t) * np.exp(-t / (tau * 0.09))
    y += 0.05 * hiss(len(t), 500, 2200, int(f)) * np.exp(-t / 0.006)
    return y * np.minimum(1, t / 0.002) * np.clip((t[-1] - t) / 0.03, 0, 1)


def glock(f, dur):
    t = T(1.3)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.3) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.08)
    return y * np.minimum(1, t / 0.003) * np.clip((t[-1] - t) / 0.05, 0, 1)


def held(f, dur, partials, attack, release, vib=0.004, rate=5.0, scoop=0.0, bloom=0.0):
    """A blown note. bloom: the higher partials open after the attack, like brass."""
    t = T(dur + release)
    e = np.minimum(1, t / attack) ** 1.3 * np.clip(1 - (t - dur) / release, 0, 1) ** 1.5
    late = np.clip((t - 0.18) / 0.25, 0, 1)
    fr = f * (1 + vib * late * np.sin(2 * np.pi * rate * t) - scoop * np.exp(-t / 0.03))
    ph = 2 * np.pi * np.cumsum(fr) / HR
    y = np.zeros(len(t))
    for k, a in enumerate(partials, 1):
        if a and f * k < 9000:
            y += a * np.sin(k * ph) * (e ** (bloom * (k - 1)) if bloom else 1)
    return y * e * (0.88 + 0.12 * np.exp(-t / 0.2))


def ocarina(f, dur):
    y = held(f, dur, (1, 0.16, 0.13, 0.03), 0.045, 0.09, vib=0.005, scoop=0.012)
    n = len(y)
    return y + 0.02 * hiss(n, 900, 3000, int(f)) * np.minimum(1, np.arange(n) / HR / 0.03) * np.clip((n - np.arange(n)) / HR / 0.1, 0, 1)


def clarinet(f, dur):
    return held(f, dur, (1, 0.04, 0.42, 0.03, 0.18, 0.02, 0.07), 0.03, 0.06, vib=0.003, scoop=0.008, bloom=0.25)


def horn(f, dur):
    return held(f, dur, (1, 0.62, 0.36, 0.2, 0.1, 0.05), 0.04, 0.09, vib=0.003, scoop=0.01, bloom=0.5)


def tuba(f, dur):
    return held(f, dur, (1, 0.7, 0.42, 0.22, 0.1, 0.05), 0.022, 0.07, vib=0.0, scoop=0.02, bloom=0.4)


def drum(f0, f1, tau, click=0.0):
    t = T(tau * 6)
    fr = f1 + (f0 - f1) * np.exp(-t / 0.025)
    y = np.sin(2 * np.pi * np.cumsum(fr) / HR) * np.exp(-t / tau)
    if click:
        y += click * hiss(len(t), 700, 3000, int(f0)) * np.exp(-t / 0.008)
    return y * np.minimum(1, t / 0.002)


def shaker(seed, long=False):
    t = T(0.12)
    e = np.minimum(1, t / 0.018) * np.exp(-np.maximum(0, t - 0.018) / (0.032 if long else 0.018))
    return hiss(len(t), 3800, 7500, seed) * e


def brush(seed):
    t = T(0.22)
    return hiss(len(t), 1100, 4500, seed) * np.minimum(1, t / 0.004) * np.exp(-t / 0.045)


def woodblock(f):
    t = T(0.12)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t / 0.018) * np.minimum(1, t / 0.001)


# ---------------------------------------------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------------------------------------------
CHORDS = {   # tones from the root up
    "C": ("C", "E", "G"), "G": ("G", "B", "D"), "D": ("D", "F#", "A"), "F": ("F", "A", "C"), "Am": ("A", "C", "E"),
    "Em": ("E", "G", "B"), "Bm": ("B", "D", "F#"), "Dm": ("D", "F", "A"),
    "C6": ("C", "E", "G", "A"), "A7": ("A", "C#", "E", "G"), "D7": ("D", "F#", "A", "C"), "G7": ("G", "B", "D", "F"),
    "E7": ("E", "G#", "B", "D"), "Dm7": ("D", "F", "A", "C"), "Am7": ("A", "C", "E", "G"), "F#o": ("F#", "A", "C", "Eb"),
}


def voicing(ch, low, high):
    """All chord tones between two notes, as MIDI numbers: keeps the accompaniment in one register."""
    pcs = {midi(p + "0") % 12 for p in CHORDS[ch]}
    return [m for m in range(midi(low), midi(high) + 1) if m % 12 in pcs]


def tone(ch, i, low):
    """Chord tone i (0 root, 1 third, 2 fifth) at or above `low`."""
    pc, m = midi(CHORDS[ch][i] + "0") % 12, midi(low)
    return m + (pc - m) % 12


class Loop:
    def __init__(self, bpm, bars, swing=0.0, seed=1):
        self.spb, self.beats, self.swing = 60.0 / bpm, bars * 4, swing
        self.n = int(round(self.beats * self.spb * SR)) * 2   # a whole number of output samples
        self.dry, self.wet = np.zeros(self.n), np.zeros(self.n)
        self.rng = np.random.default_rng(seed)

    def add(self, x, beat, vol=1.0, room=0.25, human=True):
        """room: how much of it goes to the reverb. human: small random timing and force, like a player."""
        frac = beat % 1.0
        b = beat + (self.swing if abs(frac - 0.5) < 1e-6 else self.swing * 0.5 if frac in (0.25, 0.75) else 0)
        sec = b * self.spb
        if human:
            sec += self.rng.normal(0, 0.004)
            vol *= 1 + self.rng.uniform(-0.1, 0.1)
        at = int(round(sec * HR))
        at, x = at % self.n, x * vol
        while len(x):                             # wraps round the end of the loop
            k = min(len(x), self.n - at)
            self.dry[at:at + k] += x[:k]
            self.wet[at:at + k] += x[:k] * room
            x, at = x[k:], 0

    def play(self, inst, p, beat, beats, vol, room=0.25, gate=0.92):
        self.add(inst(hz(p), beats * self.spb * gate), beat, vol, room)

    def tune(self, inst, bars, start, vol, room=0.3, gate=0.92, shift=0):
        """bars: strings of 'note:beats', '-' is a rest. Every bar must hold 4 beats."""
        for i, bar in enumerate(bars):
            b = 0.0
            for item in bar.split():
                p, d = item.split(":")
                d = float(d)
                if p != "-":
                    # lean on the first beat of the bar a little
                    self.play(inst, midi(p) + shift, start + i * 4 + b, d, vol * (1.08 if b == 0 else 0.96), room, gate)
                b += d
            assert abs(b - 4) < 1e-6, "bar %d holds %.2f beats: %s" % (i + 1, b, bar)

    def render(self, room_time=0.9, dark=5200):
        # room: decaying noise, a short pre-delay, convolved round the loop
        n = int(room_time * 1.6 * HR)
        t = np.arange(n) / HR
        ir = np.random.default_rng(3).normal(0, 1, n) * np.exp(-t / (room_time / 4.5)) * np.minimum(1, t / 0.006)
        ir = np.concatenate([np.zeros(int(0.014 * HR)), ir / np.sqrt(np.sum(ir ** 2))])
        full = np.zeros(self.n)
        full[:len(ir)] = ir
        wet = np.fft.irfft(np.fft.rfft(band(self.wet, 220, 3600)) * np.fft.rfft(full), self.n)
        return finish(band(self.dry + wet, 38, dark))


def loudness(y, sr):
    """K-weighted level in dB (BS.1770 curve, no gating; the loops never go quiet)."""
    X = np.fft.rfft(y)
    w = 2 * np.pi * np.fft.rfftfreq(len(y), 1 / sr)
    s = 1j * w
    w1, w2 = 2 * np.pi * 1681.97, 2 * np.pi * 38.1355
    vh, q1, q2 = 10 ** (3.99984 / 20), 0.70718, 0.50033
    H = (vh * s ** 2 + vh ** 0.49967 * w1 / q1 * s + w1 ** 2) / (s ** 2 + w1 / q1 * s + w1 ** 2)
    H = H * s ** 2 / (s ** 2 + w2 / q2 * s + w2 ** 2)
    z = np.fft.irfft(X * H, len(y))
    return -0.691 + 10 * np.log10(np.mean(z ** 2))


def finish(x):
    """Halve the rate, set the loudness, round off the few highest peaks."""
    X = np.fft.rfft(x)[: len(x) // 4 + 1]
    X[-1] = 0
    y = np.fft.irfft(X, len(x) // 2) / 2
    y -= np.mean(y)
    for _ in range(4):
        y *= 10 ** ((LOUDNESS - loudness(y, SR)) / 20)
        over = np.abs(y) > PEAK * 0.7
        k = PEAK * 0.3
        y = np.where(over, np.sign(y) * (PEAK * 0.7 + k * np.tanh((np.abs(y) - PEAK * 0.7) / k)), y)
    return y


# ---------------------------------------------------------------------------------------------------------------
# The three tunes
# ---------------------------------------------------------------------------------------------------------------
def music_home():
    """Lazy afternoon at the camp: ukulele, upright bass, an ocarina tune, marimba in the middle. G major, 96 bpm."""
    s = Loop(96, 24, swing=0.1, seed=11)
    prog = ["G", "Em", "C", "D", "G", "Em", "Am7", "D7",
            "G", "Em", "C", "D", "G", "Em", ("Am7", "D7"), "G",
            "C", "G", "Am7", "G", "C", "Bm", "Am7", "D7"]
    a = ["B4:.5 D5:.5 G5:1 E5:.5 D5:.5 B4:1", "G4:.5 A4:.5 B4:2 -:1", "C5:.5 E5:.5 G5:1 E5:.5 D5:.5 C5:1", "A4:.5 B4:.5 A4:2 -:1",
         "B4:.5 D5:.5 G5:1 E5:.5 D5:.5 B4:1", "G4:.5 A4:.5 B4:1 D5:1 B4:1"]
    end1 = ["C5:.5 B4:.5 A4:1 C5:.5 E5:.5 C5:1", "D5:1 A4:1 F#4:1 -:1"]
    end2 = ["C5:.5 B4:.5 A4:.5 B4:.5 C5:1 A4:1", "G4:3 -:1"]
    b = ["E5:1 G5:.5 E5:.5 C5:2", "D5:1 G5:.5 D5:.5 B4:2", "C5:1 E5:.5 C5:.5 A4:2", "B4:.5 A4:.5 G4:1 B4:1 D5:1",
         "E5:1 G5:.5 E5:.5 C5:2", "D5:1 F#5:.5 D5:.5 B4:2", "A4:.5 B4:.5 C5:1 E5:1 C5:1", "D5:3 -:1"]
    s.tune(ocarina, a + end1, 0, 0.30, room=0.5)
    s.tune(ocarina, a + end2, 32, 0.30, room=0.5)
    s.tune(marimba, a + end2, 32, 0.13, shift=-12)            # second time: the marimba joins below
    s.tune(marimba, b, 64, 0.36, room=0.4)
    s.tune(ocarina, ["-:4"] * 3 + ["-:2 G4:1 B4:1", "C5:4", "B4:4", "A4:4", "F#4:3 -:1"], 64, 0.15, room=0.6)
    # little marimba answers where the ocarina breathes
    for bar, notes in ((1, "D5 E5"), (3, "F#5 A5"), (9, "E5 G5"), (11, "A5 F#5"), (15, "B4 D5")):
        for i, p in enumerate(notes.split()):
            s.play(marimba, p, bar * 4 + 3 + i * 0.5, 0.5, 0.2, 0.4)
    for bar, ch in enumerate(prog):
        two = ch if isinstance(ch, tuple) else (ch, ch)
        b0 = bar * 4
        s.play(bass, tone(two[0], 0, "E2"), b0, 1.6, 0.62, 0.06)
        s.play(bass, tone(two[1], 0 if two[0] != two[1] else 2, "E2"), b0 + 2, 1.5, 0.52, 0.06)
        if bar % 4 == 3:
            s.play(bass, tone(two[1], 1, "E2"), b0 + 3.5, 0.5, 0.36, 0.06)
        for half in (0, 1):
            v = voicing(two[half], "G3", "C5")[:4]
            # island strum: down, (down) up, up
            for off, vol, up in ((0.0, 0.13, False), (1.0, 0.16, False), (1.5, 0.095, True)):
                for i, p in enumerate(reversed(v) if up else v):
                    s.play(ukulele, p, b0 + half * 2 + off + i * 0.018 / s.spb, 0.5, vol, 0.25)
        for k in range(8):
            s.add(shaker(bar * 8 + k, k % 4 == 2), b0 + k * 0.5, 0.016 if k % 2 else 0.026, 0.2)
        s.add(drum(105, 62, 0.09), b0, 0.26, 0.1)
        if bar >= 8:
            s.add(woodblock(820), b0 + 3, 0.05, 0.4)
    return s.render()


def music_slot():
    """Sneaky, jazzy and light, for thinking: pizzicato tune, walking bass, clarinet in the bridge. C major, 112 bpm."""
    s = Loop(112, 32, swing=0.14, seed=22)
    A = ["C6", "A7", "Dm7", "G7", "C6", "A7", "D7", "G7"]
    A2 = ["C6", "A7", "Dm7", "G7", "C6", "A7", ("Dm7", "G7"), "C6"]
    B = ["F", "F#o", "C6", "A7", "D7", "D7", "G7", "G7"]
    prog = A + A2 + B + A2
    a = ["G4:.5 C5:.5 E5:.5 C5:.5 G5:1 -:1", "E5:.5 C#5:.5 A4:.5 C#5:.5 E5:1 -:1", "F5:.5 D5:.5 A4:.5 D5:.5 F5:.5 A5:.5 F5:1",
         "D5:.5 B4:.5 G4:.5 B4:.5 D5:1 -:1", "G4:.5 C5:.5 E5:.5 C5:.5 G5:1 -:1", "E5:.5 C#5:.5 A4:.5 C#5:.5 G5:1 E5:1"]
    end1 = ["F#5:.5 E5:.5 D5:.5 A4:.5 C5:.5 D5:.5 F#5:1", "G5:.5 F5:.5 D5:.5 B4:.5 G4:1 -:1"]
    end2 = ["D5:.5 F5:.5 A5:.5 F5:.5 B4:.5 D5:.5 F5:.5 D5:.5", "C5:1 G4:.5 E4:.5 C4:1 -:1"]
    b = ["A4:1 C5:.5 A4:.5 F5:1.5 C5:.5", "A4:1 C5:.5 A4:.5 Eb5:1.5 C5:.5", "G4:1 C5:.5 G4:.5 E5:1.5 C5:.5", "A4:.5 C#5:.5 E5:.5 G5:.5 E5:1 -:1",
         "F#5:.5 E5:.5 D5:1 F#5:.5 A5:.5 F#5:1", "E5:.5 D5:.5 C5:1 A4:1 -:1", "G4:.5 A4:.5 B4:.5 D5:.5 F5:1 D5:1", "B4:.5 D5:.5 G5:1 -:2"]
    s.tune(pizz, a + end1, 0, 0.42, room=0.45)
    s.tune(pizz, a + end2, 32, 0.40, room=0.45)
    s.tune(marimba, a + end2, 32, 0.17, room=0.35)
    s.tune(clarinet, b, 64, 0.17, room=0.5)
    s.tune(marimba, a + end2, 96, 0.30, room=0.4)
    s.tune(pizz, a + end2, 96, 0.24, room=0.4, shift=-12)
    # clarinet: a two-note chuckle in the gaps of the tune
    for bar, p, q in ((1, "G4", "E4"), (3, "F4", "D4"), (9, "G4", "E4"), (11, "F4", "D4"), (25, "G4", "E4"), (27, "F4", "D4")):
        s.play(clarinet, p, bar * 4 + 3, 0.4, 0.12, 0.5)
        s.play(clarinet, q, bar * 4 + 3.5, 0.4, 0.10, 0.5)
    for i, p in enumerate(("G5", "B5", "D6", "F6")):         # sparkle that leads back to the tune
        s.play(glock, p, 31 * 4 - 32 + 2 + i * 0.5, 0.5, 0.055, 0.6)
    for bar, ch in enumerate(prog):
        two = ch if isinstance(ch, tuple) else (ch, ch)
        nxt = prog[(bar + 1) % len(prog)]
        nxt = nxt[0] if isinstance(nxt, tuple) else nxt
        b0 = bar * 4
        # walking bass: root, third, fifth, then a half step into the next root
        lead = tone(nxt, 0, "E2")
        walk = [tone(two[0], 0, "E2"), tone(two[0], 1, "E2"), tone(two[1], 2 if two[0] == two[1] else 0, "E2"), lead + (1 if bar % 2 else -1)]
        for k, p in enumerate(walk):
            s.play(bass, p, b0 + k, 0.85, (0.6, 0.44, 0.52, 0.4)[k], 0.06)
        # soft off-beat ukulele chops
        for k in (1, 3):
            v = voicing(two[k // 2], "G3", "B4")[-4:]
            for i, p in enumerate(v):
                s.play(ukulele if bar // 8 != 0 else pizz, p, b0 + k + i * 0.008 / s.spb, 0.25, 0.13, 0.25)
        for k in range(4):
            s.add(shaker(bar * 9 + k), b0 + k, 0.016 if k % 2 == 0 else 0.03, 0.2)
            if k % 2:
                s.add(shaker(bar * 9 + k + 5), b0 + k + 0.5, 0.015, 0.2)
                s.add(brush(bar * 5 + k), b0 + k, 0.028, 0.3)
        s.add(drum(110, 58, 0.08), b0, 0.26, 0.08)
        s.add(drum(110, 58, 0.08), b0 + 2, 0.18, 0.08)
        if bar % 4 == 3:
            s.add(woodblock(690), b0 + 2.5, 0.05, 0.4)
            s.add(woodblock(920), b0 + 3, 0.055, 0.4)
    return s.render()


def music_battle():
    """A cheeky march with drive, not a panic: tuba, hand drums, horn and marimba tune. A minor, 132 bpm."""
    s = Loop(132, 32, seed=33)
    A = ["Am", "Am", "Dm", "E7", "Am", "F", "Dm", "E7"]
    A2 = ["Am", "Am", "Dm", "E7", "Am", "F", "E7", "Am"]
    B = ["C", "G", "Am", "Em", "F", "C", "Dm", "E7"]
    C = ["Am", "Am", "F", "F", "Dm", "Dm", "E7", "E7"]
    prog = A + A2 + B + C
    a = ["A4:1 C5:.5 A4:.5 E5:1 C5:1", "B4:.5 C5:.5 B4:.5 A4:.5 E4:1 -:1", "D5:1 F5:.5 D5:.5 A4:1 D5:1", "B4:.5 C5:.5 B4:.5 G#4:.5 E4:1 -:1",
         "A4:1 C5:.5 A4:.5 E5:1 C5:1", "C5:.5 D5:.5 C5:.5 A4:.5 F4:1 A4:1"]
    end1 = ["D5:.5 E5:.5 F5:1 D5:.5 C5:.5 A4:1", "B4:1 G#4:1 E4:1 -:1"]
    end2 = ["B4:.5 C5:.5 D5:1 B4:.5 G#4:.5 B4:1", "A4:2 -:2"]
    b = ["E5:1.5 D5:.5 C5:1 G4:1", "D5:1.5 C5:.5 B4:2", "C5:1.5 B4:.5 A4:1 E4:1", "B4:3 -:1",
         "A4:1 C5:1 F5:1.5 E5:.5", "E5:1 C5:1 G4:2", "F5:1 E5:.5 D5:.5 A4:1 D5:1", "E5:2 G#4:1 B4:1"]
    s.tune(marimba, a + end1, 0, 0.30, room=0.35)
    s.tune(pizz, a + end1, 0, 0.26, room=0.35)
    s.tune(horn, a + end2, 32, 0.135, room=0.5, gate=0.75)
    s.tune(marimba, a + end2, 32, 0.20, room=0.35)
    s.tune(horn, b, 64, 0.15, room=0.55, gate=0.97)
    s.tune(horn, b, 64, 0.055, room=0.55, gate=0.97, shift=-12)
    # last part: the tune rests, a call and answer riff on the chord
    for i, ch in enumerate(C):
        b0 = 96 + i * 4
        r, th, fi = tone(ch, 0, "E4"), tone(ch, 1, "E4"), tone(ch, 2, "E4")
        for off, p in ((0, r), (1, r), (1.5, th), (2.5, fi), (3, th)):
            s.play(pizz, p, b0 + off, 0.5, 0.36, 0.4)
            s.play(marimba, p, b0 + off, 0.5, 0.18, 0.4)
        if i % 2:
            for off, p in ((2, fi), (3, r)):
                s.play(horn, p, b0 + off, 0.6, 0.10, 0.55)
    for bar, ch in enumerate(prog):
        b0, part = bar * 4, bar // 8
        # tuba and bass: root, fifth, with a push into the next bar
        for off, i, d, v in ((0, 0, 0.7, 1.0), (1.5, 0, 0.4, 0.6), (2, 2, 0.7, 0.85), (3.5, 0, 0.4, 0.55)):
            p = tone(ch, i, "E2")
            s.play(tuba, p, b0 + off, d, 0.17 * v, 0.12)
            s.play(bass, p, b0 + off, d, 0.40 * v, 0.06)
        # strings: quiet eighths that keep it moving
        v = voicing(ch, "A3", "A4")
        cyc = [v[0], v[2], v[1], v[2]]
        for k in range(8):
            s.play(pizz, cyc[k % 4], b0 + k * 0.5, 0.5, 0.13 if k % 2 == 0 else 0.10, 0.3)
        # hand drums: low on 1 and 2-and, high answers
        for off, vol in ((0, 0.42), (1.5, 0.26), (2, 0.36)):
            s.add(drum(125, 58, 0.11, 0.05), b0 + off, vol, 0.12)
        for off, vol in ((1, 0.17), (2.5, 0.10), (3, 0.17), (3.5, 0.10)):
            s.add(drum(290, 205, 0.06, 0.12), b0 + off, vol, 0.3)
        for k in (1, 3):
            s.add(brush(bar * 3 + k), b0 + k, 0.034, 0.3)
        for k in range(8):
            s.add(shaker(bar * 8 + k), b0 + k * 0.5, 0.014 if k % 2 == 0 else 0.024, 0.2)
        if bar % 8 == 7:                                    # tom roll into the next part
            for k, (off, f) in enumerate(((2, 240), (2.5, 210), (3, 180), (3.25, 180), (3.5, 150), (3.75, 135))):
                s.add(drum(f * 1.4, f, 0.09, 0.08), b0 + off, 0.16 + k * 0.02, 0.3)
    return s.render(room_time=0.8)


MUSIC = {"music_home": music_home, "music_slot": music_slot, "music_battle": music_battle}


def main(args):
    out = OUT
    if "--out" in args:
        i = args.index("--out")
        out = args[i + 1]
        args = args[:i] + args[i + 2:]
    for name, fn in MUSIC.items():
        if args and name not in args:
            continue
        y = fn()
        with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(np.round(np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
        print("%-14s %.2f s (loop)  loudness %.1f dB  peak %.2f" % (name, len(y) / SR, loudness(y, SR), np.abs(y).max()))
    print("->", out)


if __name__ == "__main__":
    main(sys.argv[1:])
