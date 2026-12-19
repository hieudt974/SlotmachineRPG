"""Slot Battler audio: retro SFX and chiptune music loops, synthesized with numpy only.

    python gen_audio.py            writes every WAV to Assets/Resources/Audio (16-bit mono, 22050 Hz)
    python gen_audio.py coin heal  only these

Everything is rendered at 4x the output rate and band-limited with an FFT before decimating, so square and noise
voices do not alias harshly. SFX peak at about -3 dBFS (quieter when a sound is one sustained tone, see level())
with short fades at both ends (no clicks). Music loops are a whole number of bars; note tails and the echo wrap
round the end of the buffer, so the loop point is seamless. The three loops are levelled to the same RMS.
"""
import os, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "SlotBattlerUnity", "SlotBattler", "Assets", "Resources", "Audio")
SR = 22050
OS = 4
HR = SR * OS  # internal rate
PEAK = 10 ** (-3 / 20)
RMS_CAP_SFX = 10 ** (-12 / 20)    # sfx: peak -3 dBFS, RMS never above -12 dBFS
RMS_CAP_MUSIC = 10 ** (-19 / 20)  # music: the three loops sit at the same loudness (about -19 dBFS RMS)

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(n):
    """'A4' -> 440.0, 'F#5', 'Bb3'; numbers pass through."""
    if isinstance(n, (int, float)):
        return float(n)
    s = NOTE[n[0]]
    i = 1
    while n[i] in "#b":
        s += 1 if n[i] == "#" else -1
        i += 1
    return 440.0 * 2 ** ((s - 9 + (int(n[i:]) - 4) * 12) / 12)


def N(dur):
    """Seconds -> samples at the internal rate."""
    return int(round(dur * HR))


def tt(dur):
    return np.arange(N(dur)) / HR


def sweep(f0, f1, dur, curve=1.0):
    """Frequency per sample, f0 -> f1 (curve > 1 bends it: fast at first)."""
    n = N(dur)
    u = np.linspace(0, 1, n, endpoint=False) ** (1 / curve)
    return hz(f0) * (hz(f1) / hz(f0)) ** u


def osc(freq, dur=None, wave_="square", duty=0.5, phase=0.0):
    """freq: number/name (with dur) or a per-sample array."""
    f = np.full(N(dur), hz(freq)) if np.isscalar(freq) or isinstance(freq, str) else np.asarray(freq, float)
    ph = (phase + np.cumsum(f) / HR) % 1.0
    if wave_ == "square":
        return np.where(ph < duty, 1.0, -1.0)
    if wave_ == "tri":
        return 4 * np.abs(ph - 0.5) - 1
    if wave_ == "saw":
        return 2 * ph - 1
    if wave_ == "sine":
        return np.sin(2 * np.pi * ph)
    raise ValueError(wave_)


def noise(dur, rate=None, seed=1):
    """White noise; with rate (Hz, number or per-sample array) it is sample-and-hold noise, the console kind."""
    n = N(dur)
    rng = np.random.default_rng(seed)
    if rate is None:
        return rng.uniform(-1, 1, n)
    r = np.full(n, float(rate)) if np.isscalar(rate) else np.asarray(rate, float)
    idx = np.floor(np.cumsum(r) / HR).astype(int)
    return rng.uniform(-1, 1, idx[-1] + 2)[idx]


def env(n, a=0.002, d=0.05, s=0.6, r=0.03, hold=None):
    """ADSR over n samples (times in seconds). hold: time at which the release starts (default n - r)."""
    t = np.arange(n) / HR
    total = n / HR
    r = min(r, total * 0.5)
    hold = total - r if hold is None else min(hold, total - r)
    e = np.where(t < a, t / max(a, 1e-6), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-6) * 3))
    rel = np.clip(1 - (t - hold) / max(r, 1e-6), 0, 1)
    return e * rel


def decay(n, tau, a=0.001):
    t = np.arange(n) / HR
    return np.minimum(1, t / a) * np.exp(-t / tau)


def lp(x, fc, order=1):
    """Low-pass by FFT (circular). order 1 or 2."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / HR)
    H = 1 / np.sqrt(1 + (f / fc) ** (2 * order))
    return np.fft.irfft(X * H, len(x))


def hp(x, fc, order=1):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / HR)
    H = (f / fc) ** order / np.sqrt(1 + (f / fc) ** (2 * order))
    return np.fft.irfft(X * H, len(x))


def padded(fn, x, *a, pad=0.05):
    """Apply a circular filter to a one-shot without its tail wrapping to the start."""
    p = int(pad * HR)
    return fn(np.concatenate([x, np.zeros(p)]), *a)[: len(x)]


def mix(*parts):
    """parts: arrays or (array, start seconds). Returns their sum."""
    items = [(p, 0.0) if isinstance(p, np.ndarray) else p for p in parts]
    n = max(len(a) + int(round(s * HR)) for a, s in items)
    out = np.zeros(n)
    for a, s in items:
        i = int(round(s * HR))
        out[i:i + len(a)] += a
    return out


def seq(notes, wave_="square", duty=0.5, gap=0.0, a=0.002, d=0.08, s=0.55, r=0.02, vib=0.0, vol=1.0):
    """notes: [(pitch or None, seconds)]. One voice, notes back to back."""
    parts, t = [], 0.0
    for p, dur in notes:
        if p is not None:
            n = N((dur - gap))
            f = np.full(n, hz(p))
            if vib:
                f = f * (1 + vib * np.sin(2 * np.pi * 6.0 * np.arange(n) / HR))
            parts.append((osc(f, wave_=wave_, duty=duty) * env(n, a, d, s, r) * vol, t))
        t += dur
    out = mix(*parts)
    return np.concatenate([out, np.zeros(max(0, int(round(t * HR)) - len(out)))])


def down(x):
    """Band-limit and decimate HR -> SR (FFT; the buffer is treated as periodic)."""
    n = len(x) - len(x) % OS
    X = np.fft.rfft(x[:n])
    m = n // OS
    Y = X[: m // 2 + 1].copy()
    # a soft roll-off just under Nyquist keeps the top end from ringing
    k = np.arange(len(Y)) / (m / 2)
    Y *= np.clip((1.0 - k) / 0.08, 0, 1)
    return np.fft.irfft(Y, m) / OS


def finish_sfx(x, fade_in=0.002, fade_out=0.012):
    x = np.concatenate([x, np.zeros(N(0.01))])
    y = down(x)
    y = y[: len(y) - int(0.006 * SR)]
    y = y - np.mean(y)
    i, o = int(fade_in * SR), int(fade_out * SR)
    y[:i] *= np.linspace(0, 1, i)
    y[-o:] *= np.linspace(1, 0, o)
    return level(y, RMS_CAP_SFX)


def level(y, rms_cap):
    """Peak at -3 dBFS, unless that would leave the RMS above rms_cap (sustained tones would then sound much louder
    than percussive ones peaking at the same level)."""
    peak, rms = max(1e-9, np.max(np.abs(y))), max(1e-9, float(np.sqrt(np.mean(y ** 2))))
    return y * min(PEAK / peak, rms_cap / rms)


def write_wav(name, y):
    os.makedirs(OUT, exist_ok=True)
    pcm = np.clip(np.rint(y * 32767), -32768, 32767).astype("<i2")
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return len(pcm) / SR


# ---------------------------------------------------------------------------------------------------------------
# SFX
# ---------------------------------------------------------------------------------------------------------------
def bell(p, dur, vol=1.0, tau=None):
    """A chime: sine + a quiet octave and fifth above, exponential decay."""
    n = N(dur)
    f = hz(p)
    e = decay(n, tau or dur / 3.5)
    return (osc(f, dur, "sine") + 0.35 * osc(f * 2, dur, "sine") + 0.18 * osc(f * 3, dur, "tri")) * e * vol


def thump(f0, f1, dur, tau=None):
    n = N(dur)
    return osc(sweep(f0, f1, dur, 2.0), wave_="sine") * decay(n, tau or dur / 3)


def click(dur=0.012, rate=9000, seed=3, tau=0.004):
    n = N(dur)
    return noise(dur, rate, seed) * decay(n, tau, 0.0005)


def arp(notes, step, wave_="square", duty=0.25, tail=0.08, vol=1.0, s=0.5, d=0.06):
    """Notes one after another every `step` seconds, each ringing step + tail."""
    return mix(*[(seq([(p, step + tail)], wave_, duty, d=d, s=s, r=min(0.06, tail + 0.01), vol=vol), i * step) for i, p in enumerate(notes) if p])


def sfx_ui_click():
    return mix(osc(sweep(1250, 900, 0.05), wave_="square", duty=0.25) * decay(N(0.05), 0.014), 0.4 * click(0.01, 12000, 1))


def sfx_ui_back():
    return mix(osc(sweep(760, 700, 0.045), wave_="square", duty=0.25) * decay(N(0.045), 0.02),
               (osc(sweep(520, 430, 0.07), wave_="square", duty=0.25) * decay(N(0.07), 0.025), 0.04))


def sfx_error():
    b = lambda f, d: padded(lp, osc(f, d, "square", 0.5) * env(N(d), 0.003, 0.05, 0.8, 0.02), 2500)
    return mix(b(175, 0.1), (b(131, 0.16), 0.12))


def sfx_spin_start():
    dur = 0.5
    n = N(dur)
    # a whirr that winds up
    f = sweep(70, 330, dur, 0.7)
    whirr = padded(lp, osc(f, wave_="saw") * (0.75 + 0.25 * osc(sweep(18, 46, dur), wave_="sine")), 1800)
    whirr *= env(n, 0.03, 0.2, 0.9, 0.08) * np.linspace(0.5, 1, n)
    # the ratchet: clicks that speed up
    parts, t, gap = [], 0.0, 0.07
    while t < dur - 0.03:
        parts.append((0.8 * click(0.014, 7000, int(t * 1000) + 5, 0.004) + 0.5 * osc(2100, 0.014, "square", 0.3) * decay(N(0.014), 0.003), t))
        t += gap
        gap = max(0.022, gap * 0.86)
    return mix(0.6 * whirr, *parts)


def sfx_reel_tick():
    return mix(0.9 * click(0.03, 8000, 7, 0.005), 0.6 * osc(1750, 0.035, "square", 0.3) * decay(N(0.035), 0.006), 0.4 * thump(400, 250, 0.04, 0.01))


def sfx_reel_stop():
    return mix(thump(170, 55, 0.16, 0.045), 0.6 * padded(lp, click(0.05, 5000, 11, 0.012), 3000), (0.25 * osc(520, 0.05, "square", 0.5) * decay(N(0.05), 0.012), 0.004))


def sfx_line_win():
    return mix(arp(["C5", "E5", "G5", "C6"], 0.075, duty=0.25, tail=0.05), (seq([("E6", 0.2)], "square", 0.25, d=0.1, s=0.3, r=0.08, vol=0.9), 0.3),
               (0.5 * seq([("C6", 0.2)], "square", 0.125, d=0.1, s=0.3, r=0.08), 0.3))


def sfx_jackpot():
    up = arp(["C5", "E5", "G5", "C6", "E6", "G6"], 0.065, duty=0.25, tail=0.05)
    chord_n = N(0.62)
    trem = 0.75 + 0.25 * osc(14, 0.62, "sine")
    chord = (osc("C6", 0.62, "square", 0.25) + 0.7 * osc("E6", 0.62, "square", 0.25) + 0.7 * osc("G6", 0.62, "square", 0.125) + 0.6 * osc("C5", 0.62, "tri")) * env(chord_n, 0.004, 0.25, 0.6, 0.25) * trem
    spark = mix(*[(0.35 * bell(p, 0.18), 0.42 + i * 0.07) for i, p in enumerate(["G7", "E7", "C7", "G7", "E7", "C8", "G7"])])
    return mix(up, (0.55 * chord, 0.39), spark)


def sfx_hero_spawn():
    whoosh = padded(lp, noise(0.22, None, 4), 2500) * np.sin(np.linspace(0, np.pi, N(0.22))) ** 2
    rise = osc(sweep(280, 880, 0.2, 0.8), wave_="tri") * env(N(0.2), 0.01, 0.1, 0.8, 0.05)
    return mix(0.45 * whoosh, 0.8 * rise, (0.8 * bell("A5", 0.22), 0.17), (0.6 * bell("E6", 0.22), 0.2))


def sfx_merge():
    rise = osc(sweep("E5", "E6", 0.16, 0.8), wave_="tri") * env(N(0.16), 0.005, 0.1, 0.8, 0.04)
    return mix(0.7 * rise, (bell("E6", 0.3), 0.13), (0.8 * bell("B6", 0.32), 0.2), (0.5 * bell("E7", 0.3), 0.26),
               (0.25 * arp(["B6", "E7", "G#7", "B7"], 0.04, duty=0.125, tail=0.03), 0.22))


def sfx_nudge():
    return mix(osc(sweep(300, 390, 0.07), wave_="square", duty=0.5) * env(N(0.07), 0.002, 0.03, 0.7, 0.02), (0.7 * click(0.02, 6000, 9, 0.005), 0.0),
               (0.5 * thump(220, 120, 0.06, 0.02), 0.05))


def sfx_hold_lock():
    ping = (osc(1180, 0.11, "square", 0.25) + 0.6 * osc(1770, 0.11, "square", 0.125)) * decay(N(0.11), 0.03)
    return mix(0.9 * click(0.02, 9000, 13, 0.004), (0.7 * click(0.02, 7000, 14, 0.004), 0.045), (0.7 * ping, 0.05), 0.5 * thump(300, 160, 0.05, 0.015))


def sfx_sell():
    return mix(0.9 * bell(2093, 0.12, tau=0.03), (bell(2637, 0.2, tau=0.05), 0.06), (0.5 * bell(3136, 0.16, tau=0.04), 0.12), 0.3 * click(0.01, 12000, 2))


def sfx_coin():
    return mix(seq([("B5", 0.06)], "square", 0.25, d=0.05, s=0.6, r=0.01), (seq([("E6", 0.16)], "square", 0.25, d=0.08, s=0.3, r=0.08), 0.055))


def sfx_battle_start():
    drum = lambda v, s: mix(v * thump(140, 48, 0.2, 0.06), 0.35 * v * padded(lp, noise(0.12, None, s), 1800) * decay(N(0.12), 0.03))
    horn = lambda p, d: padded(lp, (osc(p, d, "saw") + 0.6 * osc(hz(p) * 1.003, d, "square", 0.4)) * env(N(d), 0.03, 0.15, 0.85, 0.08), 1700, 2)
    return mix(drum(1.0, 1), (drum(0.8, 2), 0.16), (drum(1.0, 3), 0.32),
               (0.55 * horn("G3", 0.18), 0.02), (0.55 * horn("G3", 0.14), 0.2), (0.7 * mix(horn("D4", 0.44), 0.6 * horn("G3", 0.44)), 0.34))


def sfx_hit_melee():
    return mix(padded(lp, noise(0.1, 6500, 21), 4500) * decay(N(0.1), 0.025), 0.9 * thump(230, 70, 0.12, 0.035))


def sfx_hit_arrow():
    fl = padded(hp, noise(0.06, None, 22), 2500) * decay(N(0.06), 0.012)
    return mix(0.8 * fl, 0.8 * osc(sweep(1500, 420, 0.07, 2), wave_="tri") * decay(N(0.07), 0.02), (0.6 * thump(260, 140, 0.06, 0.02), 0.012))


def sfx_hit_heavy():
    n = N(0.3)
    crunch = noise(0.3, sweep(5000, 700, 0.3, 2), 23) * decay(n, 0.07)
    return mix(thump(150, 36, 0.3, 0.09), 0.7 * padded(lp, crunch, 3500), 0.4 * osc(sweep(90, 45, 0.2), wave_="square", duty=0.5) * decay(N(0.2), 0.06))


def sfx_skill_cast():
    n = N(0.42)
    f = sweep(380, 1500, 0.42, 0.8) * (1 + 0.02 * np.sin(2 * np.pi * 9 * np.arange(n) / HR))
    rise = (osc(f, wave_="tri") + 0.35 * osc(f * 1.5, wave_="square", duty=0.125)) * env(n, 0.02, 0.2, 0.8, 0.1) * np.linspace(0.5, 1, n)
    air = padded(hp, noise(0.42, None, 5), 3000) * np.linspace(0, 1, n) ** 2 * env(n, 0.01, 0.2, 1, 0.08)
    return mix(0.8 * rise, 0.25 * air, (0.8 * bell("E6", 0.16), 0.36), (0.6 * bell("B6", 0.16), 0.39))


def sfx_explosion():
    dur = 0.7
    n = N(dur)
    body = noise(dur, sweep(9000, 350, dur, 2.5), 31) * decay(n, 0.2, 0.002)
    return mix(padded(lp, body, 5000), 0.9 * thump(110, 28, 0.55, 0.16), 0.5 * click(0.02, 12000, 32, 0.006))


def sfx_heal():
    return mix(*[(0.8 * bell(p, 0.3, tau=0.1), i * 0.09) for i, p in enumerate(["C5", "E5", "G5", "C6"])],
               (0.5 * osc(sweep("C5", "C6", 0.4, 0.9), wave_="sine") * env(N(0.4), 0.05, 0.2, 0.6, 0.15), 0.0), (0.5 * bell("E6", 0.3), 0.36))


def sfx_shield():
    n = N(0.4)
    f = sweep(260, 620, 0.4, 0.6)
    body = (osc(f, wave_="square", duty=0.5) + 0.7 * osc(f * 1.505, wave_="square", duty=0.25)) * (0.7 + 0.3 * osc(22, 0.4, "sine")) * env(n, 0.01, 0.15, 0.7, 0.15)
    return mix(0.7 * padded(lp, body, 3200), (0.7 * bell("A5", 0.25), 0.1), (0.5 * bell("E6", 0.25), 0.16))


def sfx_lightning():
    dur = 0.5
    n = N(dur)
    crack = padded(hp, noise(0.09, None, 41), 1500) * decay(N(0.09), 0.02, 0.0005)
    rng = np.random.default_rng(42)
    steps = np.repeat(rng.uniform(250, 2400, 40) * np.linspace(1.2, 0.3, 40), n // 40 + 1)[:n]
    zap = osc(steps, wave_="square", duty=0.3) * decay(n, 0.13, 0.002) * (0.6 + 0.4 * (rng.uniform(0, 1, 40) > 0.3).repeat(n // 40 + 1)[:n])
    rumble = padded(lp, noise(dur, None, 43), 400) * decay(n, 0.2, 0.01)
    return mix(1.0 * crack, 0.55 * zap, 1.2 * rumble)


def sfx_ice():
    rng = np.random.default_rng(51)
    pings = [(0.6 * bell(float(rng.uniform(1900, 3900)), 0.12, tau=0.03), float(t)) for t in np.sort(rng.uniform(0, 0.26, 9))]
    crack = padded(hp, noise(0.07, None, 52), 3500) * decay(N(0.07), 0.015, 0.0005)
    return mix(0.9 * crack, 0.6 * osc(sweep(2600, 1200, 0.12, 2), wave_="tri") * decay(N(0.12), 0.03), *pings)


def sfx_enemy_die():
    n = N(0.3)
    return mix(osc(sweep(620, 90, 0.3, 1.6), wave_="square", duty=0.25) * env(n, 0.002, 0.1, 0.6, 0.08), 0.5 * noise(0.3, sweep(6000, 500, 0.3, 2), 61) * decay(n, 0.08))


def sfx_hero_die():
    return mix(seq([("A4", 0.18), ("F4", 0.18), ("D4", 0.34)], "tri", vib=0.012, d=0.2, s=0.8, r=0.06),
               0.4 * seq([("A3", 0.18), ("F3", 0.18), ("D3", 0.34)], "square", 0.25, d=0.2, s=0.6, r=0.06),
               (0.5 * thump(160, 50, 0.25, 0.08), 0.36))


def sfx_wall_hit():
    n = N(0.25)
    crumble = padded(lp, noise(0.25, sweep(3500, 500, 0.25, 2), 71), 2500) * decay(n, 0.07)
    return mix(thump(130, 42, 0.22, 0.06), 0.8 * crumble, 0.4 * click(0.02, 5000, 72, 0.006))


def sfx_wave_clear():
    return mix(arp(["G5", "C6", "E6"], 0.08, duty=0.25, tail=0.04), (seq([("G6", 0.34)], "square", 0.25, d=0.15, s=0.4, r=0.15), 0.24),
               (0.6 * seq([("E6", 0.34)], "square", 0.125, d=0.15, s=0.4, r=0.15), 0.24), (0.5 * seq([("C5", 0.34)], "tri", d=0.2, s=0.6, r=0.15), 0.24))


def sfx_card_show():
    n = N(0.22)
    sw = padded(lp, padded(hp, noise(0.22, None, 81), 900), 5000) * np.sin(np.linspace(0, np.pi, n)) ** 1.5
    return mix(0.8 * sw, (0.6 * seq([("A5", 0.07)], "square", 0.25, d=0.04, s=0.3, r=0.03), 0.16))


def sfx_card_pick():
    return mix(seq([("E5", 0.06), ("B5", 0.14)], "square", 0.25, d=0.06, s=0.5, r=0.04), 0.4 * seq([(None, 0.06), ("E6", 0.14)], "square", 0.125, d=0.06, s=0.4, r=0.05), 0.4 * click(0.01, 10000, 82))


def sfx_victory():
    b = 0.11
    lead = seq([("G4", b), ("C5", b), ("E5", b), ("G5", b), ("C6", b * 2), ("G5", b), ("C6", 0.72)], "square", 0.25, d=0.12, s=0.6, r=0.05, vib=0.006)
    harm = seq([("E4", b), ("G4", b), ("C5", b), ("E5", b), ("G5", b * 2), ("E5", b), ("E5", 0.72)], "square", 0.125, d=0.12, s=0.5, r=0.05)
    bass = seq([("C3", b * 4), ("G3", b * 2), ("G3", b), ("C3", 0.72)], "tri", d=0.3, s=0.8, r=0.06)
    spark = mix(*[(0.25 * bell(p, 0.2), 0.8 + i * 0.07) for i, p in enumerate(["C7", "E7", "G7", "C8", "G7", "E7"])])
    drum = mix(*[(0.5 * thump(140, 50, 0.12, 0.04), t) for t in (0, b * 4, b * 7)])
    y = mix(lead, 0.6 * harm, 0.8 * bass, spark, drum)
    n = len(y)
    y[N(1.2):] *= np.linspace(1, 0, n - N(1.2)) ** 1.2
    return y


def sfx_defeat():
    lead = seq([("E4", 0.2), ("Eb4", 0.2), ("D4", 0.2), ("Db4", 0.2), ("C4", 0.7)], "tri", vib=0.014, d=0.3, s=0.85, r=0.08)
    low = seq([("A3", 0.2), ("Ab3", 0.2), ("G3", 0.2), ("Gb3", 0.2), ("F3", 0.7)], "square", 0.25, d=0.3, s=0.6, r=0.08)
    bass = seq([("C3", 0.4), ("B2", 0.4), ("C2", 0.7)], "tri", d=0.4, s=0.9, r=0.1)
    y = mix(lead, 0.35 * padded(lp, low, 2000), 0.7 * bass, (0.4 * thump(120, 38, 0.4, 0.12), 0.8))
    n = len(y)
    y[N(1.05):] *= np.linspace(1, 0, n - N(1.05)) ** 1.3
    return y


def sfx_level_up():
    up = arp(["C5", "E5", "G5", "C6", "E6", "G6"], 0.055, duty=0.25, tail=0.04)
    top = seq([("C7", 0.3)], "square", 0.25, d=0.12, s=0.35, r=0.15)
    return mix(up, (0.8 * top, 0.33), (0.5 * seq([("G6", 0.3)], "square", 0.125, d=0.12, s=0.35, r=0.15), 0.33), (0.4 * bell("C6", 0.3), 0.33),
               (0.3 * arp(["E7", "G7", "C8"], 0.05, duty=0.125, tail=0.03), 0.42))


def sfx_reward():
    return mix(*[(0.8 * bell(p, 0.35, tau=0.11), i * 0.07) for i, p in enumerate(["G5", "B5", "D6", "G6"])], (0.6 * bell("B6", 0.3), 0.3),
               0.35 * arp(["G4", "D5", "G5", "B5"], 0.07, wave_="tri", tail=0.1), (0.4 * thump(200, 90, 0.08, 0.03), 0))


def sfx_unlock():
    return mix(0.8 * click(0.02, 8000, 91, 0.005), 0.6 * thump(320, 180, 0.05, 0.015), (0.7 * click(0.02, 6000, 92, 0.005), 0.07),
               (seq([("D5", 0.07), ("A5", 0.07), ("D6", 0.22)], "square", 0.25, d=0.08, s=0.5, r=0.08), 0.1), (0.5 * bell("A6", 0.22), 0.26), (0.4 * bell("D7", 0.2), 0.3))


SFX = ["ui_click", "ui_back", "error", "spin_start", "reel_tick", "reel_stop", "line_win", "jackpot", "hero_spawn", "merge", "nudge", "hold_lock",
       "sell", "battle_start", "hit_melee", "hit_arrow", "hit_heavy", "skill_cast", "explosion", "heal", "shield", "lightning", "ice", "enemy_die",
       "hero_die", "wall_hit", "wave_clear", "card_show", "card_pick", "victory", "defeat", "coin", "level_up", "reward", "unlock"]

# ---------------------------------------------------------------------------------------------------------------
# Music
# ---------------------------------------------------------------------------------------------------------------
CHORDS = {
    "C": ("C", "E", "G"), "G": ("G", "B", "D"), "D": ("D", "F#", "A"), "F": ("F", "A", "C"), "Am": ("A", "C", "E"), "Em": ("E", "G", "B"),
    "Dm": ("D", "F", "A"), "E": ("E", "G#", "B"), "E7": ("E", "G#", "B"), "D7": ("D", "F#", "A"),
}


class Song:
    """A loop: `bars` bars of `beats` beats at `bpm`. Voices are added into a circular buffer (tails wrap)."""

    def __init__(self, bpm, bars, beats=4, swing=0.0):
        self.spb = 60.0 / bpm
        self.beats = bars * beats
        self.n = int(round(self.beats * self.spb * SR)) * OS  # a whole number of output samples
        self.buf = np.zeros(self.n)
        self.swing = swing

    def at(self, beat):
        """Beat -> seconds, with swing on the off-beat eighths."""
        b = beat % self.beats
        frac = b % 1.0
        if self.swing and abs(frac - 0.5) < 1e-6:
            b += self.swing
        return b * self.spb

    def add(self, x, beat, vol=1.0):
        i = int(round(self.at(beat) * HR)) % self.n
        x = x * vol
        while len(x):  # wrap round the end of the loop
            k = min(len(x), self.n - i)
            self.buf[i:i + k] += x[:k]
            x, i = x[k:], 0

    def note(self, p, beat, dur, wave_="square", duty=0.5, vol=1.0, a=0.004, d=0.12, s=0.6, r=0.04, vib=0.0, gate=0.9, det=0.0):
        sec = dur * self.spb * gate
        n = max(N(sec), N(0.03))
        f = np.full(n, hz(p))
        if vib:
            tt_ = np.arange(n) / HR
            f = f * (1 + vib * np.sin(2 * np.pi * 5.5 * tt_) * np.clip((tt_ - 0.12) / 0.15, 0, 1))
        x = osc(f, wave_=wave_, duty=duty) * env(n, a, d, s, r)
        if det:
            x = 0.6 * x + 0.4 * osc(f * (1 + det), wave_=wave_, duty=duty) * env(n, a, d, s, r)
        self.add(x, beat, vol)

    def line(self, notes, start=0.0, **kw):
        """notes: [(pitch or None, beats)] back to back from beat `start`. Returns the beat after the last."""
        b = start
        for p, dur in notes:
            if p is not None:
                self.note(p, b, dur, **kw)
            b += dur
        return b

    def kick(self, beat, vol=1.0):
        self.add(thump(150, 45, 0.13, 0.04), beat, vol)

    def snare(self, beat, vol=1.0, seed=1):
        n = N(0.11)
        self.add(mix(padded(hp, noise(0.11, None, seed), 1200) * decay(n, 0.03), 0.4 * thump(220, 150, 0.06, 0.02)), beat, vol)

    def hat(self, beat, vol=1.0, seed=2, dur=0.035):
        n = N(dur)
        self.add(padded(hp, noise(dur, None, seed), 5000) * decay(n, dur / 3.5), beat, vol)

    def render(self, echo=(0.0, 0.0), lowpass=6500):
        x = self.buf
        if echo[1] > 0:
            d = int(round(echo[0] * self.spb * HR))
            x = x + echo[1] * np.roll(x, d) + echo[1] ** 2 * 0.6 * np.roll(x, 2 * d)
        x = lp(x, lowpass, 2)  # circular, so the seam stays clean
        y = down(x)
        y = y - np.mean(y)
        return level(y, RMS_CAP_MUSIC)


def chord_notes(name, octave):
    """Chord tones as ascending note names starting in the given octave."""
    out, prev, o = [], -1, octave
    for nn in CHORDS[name]:
        v = NOTE[nn[0]] + (1 if "#" in nn else 0)
        if v <= prev:
            o += 1
        prev = v
        out.append("%s%d" % (nn, o))
    return out


def music_home():
    """Calm tavern tune in G major, 100 bpm, 16 bars (38.4 s)."""
    s = Song(100, 16)
    prog = ["G", "D", "Em", "C", "G", "D", "C", "D", "Em", "C", "G", "D", "Em", "C", "D", "G"]
    mel = [
        [("D5", 1), ("G5", 1), ("B5", 1), ("A5", .5), ("G5", .5)],
        [("A5", 1.5), ("F#5", .5), ("D5", 2)],
        [("E5", 1), ("G5", 1), ("B5", 1), ("A5", .5), ("G5", .5)],
        [("E5", 1.5), ("G5", .5), ("E5", 2)],
        [("D5", 1), ("G5", 1), ("B5", 1), ("D6", 1)],
        [("C6", .5), ("B5", .5), ("A5", 1), ("F#5", 1), ("A5", 1)],
        [("G5", 1), ("E5", 1), ("C5", 1), ("E5", 1)],
        [("D5", 1.5), ("E5", .5), ("F#5", 1), ("A5", 1)],
        [("B5", 1.5), ("A5", .5), ("G5", 1), ("E5", 1)],
        [("G5", 1.5), ("E5", .5), ("C5", 2)],
        [("D5", 1), ("G5", 1), ("B5", 1.5), ("G5", .5)],
        [("A5", 3), (None, 1)],
        [("B5", 1.5), ("A5", .5), ("G5", 1), ("B5", 1)],
        [("C6", 1), ("B5", 1), ("A5", 1), ("G5", 1)],
        [("A5", 1), ("F#5", 1), ("E5", 1), ("D5", 1)],
        [("G5", 3), (None, 1)],
    ]
    for bar, (ch, m) in enumerate(zip(prog, mel)):
        b0 = bar * 4
        s.line(m, b0, wave_="square", duty=0.5, vol=0.34, a=0.012, d=0.25, s=0.7, r=0.08, vib=0.006, gate=0.92)
        # a soft flute an octave down doubles the tune every other phrase
        if (bar // 4) % 2 == 1:
            s.line([(p[:-1] + str(int(p[-1]) - 1) if p else None, d) for p, d in m], b0, wave_="tri", vol=0.22, a=0.02, d=0.3, s=0.8, r=0.08, gate=0.95)
        root, third, fifth = chord_notes(ch, 3)
        # bass: root, then fifth
        low = root[:-1] + "2" if root[0] in "GAB" else root
        s.note(low, b0, 2, wave_="tri", vol=0.5, a=0.01, d=0.4, s=0.75, r=0.08, gate=0.9)
        s.note(fifth if fifth[-1] == "3" else fifth[:-1] + "3", b0 + 2, 2, wave_="tri", vol=0.42, a=0.01, d=0.4, s=0.75, r=0.08, gate=0.9)
        # lute: plucked broken chord in eighths
        up = chord_notes(ch, 4)
        pat = [up[0], up[2], up[1], up[2], up[0], up[2], up[1], up[2]]
        for i, p in enumerate(pat):
            s.note(p, b0 + i * 0.5, 0.5, wave_="square", duty=0.125, vol=0.11 if i % 2 else 0.14, a=0.002, d=0.07, s=0.12, r=0.05, gate=1.0)
        # a tambourine tap on 2 and 4
        s.hat(b0 + 1, 0.07, seed=bar + 3, dur=0.05)
        s.hat(b0 + 3, 0.09, seed=bar + 50, dur=0.05)
    return s.render(echo=(0.75, 0.2), lowpass=4800)


def music_slot():
    """Light, bouncy casino-meets-fantasy tune in C major, 124 bpm with a little swing, 16 bars (31.0 s)."""
    s = Song(124, 16, swing=0.08)
    prog = [["C"], ["C"], ["F"], ["F"], ["C"], ["Am"], ["Dm"], ["G"], ["C"], ["E7"], ["Am"], ["F"], ["C"], ["G"], ["F", "G"], ["C"]]
    mel = [
        [("E5", .5), ("G5", .5), ("C6", .5), ("G5", .5), ("E5", .5), ("G5", .5), ("C6", 1)],
        [("D6", .5), ("C6", .5), ("A5", .5), ("G5", .5), ("E5", 1), ("G5", 1)],
        [("F5", .5), ("A5", .5), ("C6", .5), ("A5", .5), ("F5", .5), ("A5", .5), ("C6", 1)],
        [("D6", .5), ("C6", .5), ("A5", .5), ("F5", .5), ("A5", 1), ("C6", 1)],
        [("E6", 1), ("D6", .5), ("C6", .5), ("G5", 1), ("E5", 1)],
        [("A5", .5), ("C6", .5), ("E6", 1), ("C6", .5), ("A5", .5), ("E5", 1)],
        [("F5", .5), ("A5", .5), ("D6", 1), ("C6", .5), ("A5", .5), ("F5", 1)],
        [("G5", .5), ("B5", .5), ("D6", 1), ("G6", 1), (None, 1)],
        [("E5", .5), ("G5", .5), ("C6", .5), ("G5", .5), ("E5", .5), ("G5", .5), ("C6", 1)],
        [("D6", .5), ("B5", .5), ("G#5", .5), ("E5", .5), ("G#5", 1), ("B5", 1)],
        [("C6", 1), ("A5", .5), ("C6", .5), ("E6", 1), ("C6", 1)],
        [("A5", .5), ("C6", .5), ("F6", 1), ("E6", .5), ("C6", .5), ("A5", 1)],
        [("G5", .5), ("C6", .5), ("E6", 1), ("D6", .5), ("C6", .5), ("G5", 1)],
        [("B5", .5), ("D6", .5), ("G6", 1), ("F6", .5), ("D6", .5), ("B5", 1)],
        [("A5", .5), ("C6", .5), ("F6", .5), ("C6", .5), ("B5", .5), ("D6", .5), ("G6", .5), ("D6", .5)],
        [("C6", 1), ("G5", .5), ("E5", .5), ("C5", 1), (None, 1)],
    ]
    for bar, (chs, m) in enumerate(zip(prog, mel)):
        b0 = bar * 4
        s.line(m, b0, wave_="square", duty=0.25, vol=0.3, a=0.003, d=0.1, s=0.5, r=0.04, gate=0.8)
        for half in range(2):
            ch = chs[half % len(chs)]
            hb = b0 + half * 2
            root, third, fifth = chord_notes(ch, 3)
            lowroot = root[:-1] + "2" if root[0] in "FGAB" else root
            # oom-pah bass: root, chord stab, fifth, chord stab
            s.note(lowroot, hb, 0.5, wave_="tri", vol=0.55, a=0.004, d=0.15, s=0.5, r=0.04, gate=0.9)
            s.note(fifth[:-1] + ("2" if fifth[0] in "AB" else "3"), hb + 1, 0.5, wave_="tri", vol=0.48, a=0.004, d=0.15, s=0.5, r=0.04, gate=0.9)
            up = chord_notes(ch, 4)
            for off in (0.5, 1.5):
                for p in up:
                    s.note(p, hb + off, 0.5, wave_="square", duty=0.125, vol=0.07, a=0.002, d=0.05, s=0.2, r=0.03, gate=0.55)
            s.kick(hb, 0.5)
            s.snare(hb + 1, 0.16, seed=bar * 2 + half)
            for k in range(4):
                s.hat(hb + k * 0.5, 0.06 if k % 2 == 0 else 0.1, seed=bar * 8 + half * 4 + k)
        # a slot-machine "ting" on the last beat of every fourth bar
        if bar % 4 == 3:
            for i, p in enumerate(["G6", "C7", "E7"]):
                s.add(bell(p, 0.18, tau=0.05), b0 + 3 + i * 0.25, 0.1)
    return s.render(echo=(0.75, 0.14), lowpass=5600)


def music_battle():
    """Driving battle loop in A minor, 150 bpm, 24 bars (38.4 s)."""
    s = Song(150, 24)
    prog = [["Am"], ["Am"], ["F"], ["G"], ["Am"], ["Am"], ["F"], ["E"],
            ["Dm"], ["Dm"], ["Am"], ["Am"], ["F"], ["G"], ["E"], ["E"],
            ["Am"], ["Am"], ["F"], ["G"], ["Am"], ["F"], ["Dm"], ["E"]]
    A = [
        [("A4", .5), ("C5", .5), ("E5", 1), ("D5", .5), ("C5", .5), ("B4", .5), ("C5", .5)],
        [("A4", 1.5), ("E5", .5), ("A5", 2)],
        [("A5", .5), ("G5", .5), ("F5", 1), ("E5", .5), ("F5", .5), ("G5", 1)],
        [("G5", .5), ("F5", .5), ("D5", 1), ("B4", 1), ("D5", 1)],
    ]
    mel = A + [
        [("A4", .5), ("C5", .5), ("E5", 1), ("D5", .5), ("C5", .5), ("B4", .5), ("C5", .5)],
        [("E5", 1.5), ("A5", .5), ("C6", 2)],
        [("C6", .5), ("A5", .5), ("F5", 1), ("A5", .5), ("C6", .5), ("A5", 1)],
        [("B5", 1), ("G#5", 1), ("E5", 1), ("G#5", .5), ("B5", .5)],
        [("D5", .5), ("F5", .5), ("A5", 1), ("G5", .5), ("F5", .5), ("E5", .5), ("F5", .5)],
        [("D5", 1.5), ("A5", .5), ("D6", 2)],
        [("C6", .5), ("B5", .5), ("A5", 1), ("E5", 1), ("A5", 1)],
        [("A5", .5), ("G5", .5), ("E5", 1), ("C5", 2)],
        [("F5", 1), ("A5", 1), ("C6", 1), ("A5", 1)],
        [("G5", 1), ("B5", 1), ("D6", 1), ("B5", 1)],
        [("E6", 1.5), ("D6", .5), ("B5", 1), ("G#5", 1)],
        [("E5", .5), ("G#5", .5), ("B5", .5), ("E6", .5), ("G#5", .5), ("B5", .5), ("E6", 1)],
    ] + A + [
        [("A5", 1), ("E5", .5), ("A5", .5), ("C6", 1), ("E6", 1)],
        [("F6", .5), ("E6", .5), ("C6", 1), ("A5", 1), ("C6", 1)],
        [("D6", 1), ("A5", .5), ("F5", .5), ("D5", 1), ("F5", 1)],
        [("E5", 1), ("G#5", 1), ("B5", 1.5), ("E5", .5)],
    ]
    for bar, (chs, m) in enumerate(zip(prog, mel)):
        b0 = bar * 4
        ch = chs[0]
        s.line(m, b0, wave_="square", duty=0.25, vol=0.3, a=0.003, d=0.14, s=0.6, r=0.04, vib=0.005, gate=0.88, det=0.004)
        # harmony a third/sixth below in the last section
        if bar >= 16:
            s.line([(p[:-1] + str(int(p[-1]) - 1) if p else None, d) for p, d in m], b0, wave_="square", duty=0.5, vol=0.1, a=0.004, d=0.14, s=0.5, r=0.04, gate=0.85)
        root, third, fifth = chord_notes(ch, 3 if ch[0] in "CDE" else 2)
        # driving bass: eighths on the root with an octave pop
        for k in range(8):
            p = root if k not in (3, 7) else root[:-1] + str(int(root[-1]) + 1)
            if k == 6:
                p = fifth
            s.note(p, b0 + k * 0.5, 0.5, wave_="tri", vol=0.62, a=0.003, d=0.1, s=0.6, r=0.03, gate=0.8)
        # sixteenth arpeggio, quiet
        up = chord_notes(ch, 4)
        cyc = [up[0], up[1], up[2], up[1]]
        for k in range(16):
            s.note(cyc[k % 4], b0 + k * 0.25, 0.25, wave_="square", duty=0.125, vol=0.075, a=0.002, d=0.04, s=0.25, r=0.02, gate=0.8)
        # drums
        for k, v in ((0, 0.75), (1.5, 0.5), (2, 0.7), (3.5, 0.45 if bar % 2 else 0)):
            if v:
                s.kick(b0 + k, v)
        s.snare(b0 + 1, 0.3, seed=bar)
        s.snare(b0 + 3, 0.32, seed=bar + 99)
        for k in range(8):
            s.hat(b0 + k * 0.5, 0.07 if k % 2 == 0 else 0.11, seed=bar * 8 + k)
        if bar % 8 == 7:  # a fill into the next section
            for k, v in ((2.5, 0.2), (3, 0.26), (3.25, 0.22), (3.5, 0.3), (3.75, 0.3)):
                s.snare(b0 + k, v, seed=bar * 13 + int(k * 4))
    return s.render(echo=(0.75, 0.12), lowpass=5600)


MUSIC = {"music_home": music_home, "music_slot": music_slot, "music_battle": music_battle}


def main():
    only = set(sys.argv[1:])
    for name in SFX:
        if only and name not in only:
            continue
        y = finish_sfx(np.asarray(globals()["sfx_" + name](), float))
        print("%-14s %.2f s" % (name, write_wav(name, y)))
    for name, fn in MUSIC.items():
        if only and name not in only:
            continue
        print("%-14s %.2f s (loop)" % (name, write_wav(name, fn())))
    print("->", OUT)


if __name__ == "__main__":
    main()
