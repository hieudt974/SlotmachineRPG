"""Blows that travel down the screen, four frames each: contact, burst, spread, fade"""
from kit import L
def shards(i, y, cols, spread=1.):
    """Thin splinters thrown out along the ground, flat fan open towards the player; no black line, like the other effects"""
    if i > 3: return []
    a, b = ((0, 9), (2, 19), (10, 27), (20, 31))[i]; w = (2.2, 2.3, 1.7, .8)[i]; out = []
    for dx, dy, k in ((-1, -.1, 1), (-.9, .22, .8), (-.66, .5, .9), (-.3, .6, .6), (.3, .6, .6), (.66, .5, .9), (.9, .22, .8), (1, -.1, 1)):
        l = L(); l.line = False; s = 11 * dx * spread; l.tuft((s + dx * a * spread, y + dy * (a + 6)), (s + dx * b * k * spread, y + dy * (b * k + 6)), w, cols); out.append(l)
    return out
def bits(i, y, col, n=7):
    import random; r = random.Random(4); l = L()
    for k in range(n):
        s = r.choice((-1, 1)); x = s * (10 + r.random() * 6 + i * (3 + r.random() * 3)); h = y - 3 - (5 * i - 1.6 * i * i) * (.7 + r.random())
        for q in ((0, 0), (1, 0), (0, 1), (1, 1))[:4 if i < 2 else 1]: l[round(x) + q[0], round(h) + q[1]] = col[k % len(col)]
    return [l]
def boar(i): return shards(i, 14, 'Ooil') + bits(i, 12, 'mLE') if i < 4 else []
def gnash(i): return shards(i, 14, 'Tta', 1.1) + bits(i, 12, 'taw', 9) if i < 4 else []
def moonfang(i):
    if i > 3: return []
    a, b = ((8, 16), (9, 27), (15, 30), (23, 32))[i]; w = (1.2, 1.9, 1.5, .7)[i]; out = []
    for s in (-1, 1):
        for k in (-5, 0, 5): out.append(L().tuft((s * 13 + k, a), (s * 11 + k * .9, b + (k == 0) * 2), w, 'puUw', s * -1.5)); out[-1].line = False
    return out
