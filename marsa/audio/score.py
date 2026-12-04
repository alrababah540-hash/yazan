"""Original score + SFX + VO mix for MARSA VIEWS (all synthesized here: no third-party music)."""
import numpy as np, soundfile as sf, os, subprocess
SR = 48000; DUR = 35.0; N = int(SR * DUR)
D = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(3)
t = np.arange(N) / SR
def note(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a, r):
    e = np.ones(n); ka = int(a * SR); kr = int(r * SR)
    if ka: e[:ka] = np.linspace(0, 1, ka) ** 2
    if kr: e[-kr:] *= np.linspace(1, 0, kr) ** 2
    return e
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.
    # one-pole, vectorised via lfilter-free recursion in chunks
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)
from scipy.signal import lfilter, butter
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x)

L = np.zeros(N); Rr = np.zeros(N)
def add(sig, at, g=1., pan=0.):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); s = sig[:j - i] * g
    L[i:j] += s * np.sqrt(0.5 * (1 - pan)) * 1.414 / 1.414; Rr[i:j] += s * np.sqrt(0.5 * (1 + pan))

# ---------- pad (warm detuned additive), chord progression
CH = [(0.0, 4.4, [50, 57, 62, 64, 65]),      # Dm(add9)
      (4.4, 9.0, [46, 53, 57, 62, 65]),      # Bbmaj7
      (9.0, 12.0, [43, 50, 55, 58, 62, 69]), # Gm9
      (12.0, 16.8, [45, 53, 57, 60, 64]),    # F/A
      (16.8, 19.0, [46, 53, 58, 62, 65]),    # Bb
      (19.0, 21.2, [48, 55, 60, 64, 67]),    # C
      (21.2, 23.4, [41, 53, 57, 60, 67]),    # F(add9)
      (23.4, 25.6, [48, 55, 60, 64, 67]),    # C
      (25.6, 27.4, [50, 57, 62, 65, 69]),    # Dm
      (27.4, 29.3, [46, 53, 58, 62, 65]),    # Bb
      (29.3, 35.0, [41, 48, 53, 57, 60, 67, 69])]  # F add9 resolution
for a, b, ns in CH:
    n = int((b - a + 1.2) * SR); tt = np.arange(n) / SR; s = np.zeros(n)
    for m in ns:
        f = note(m)
        for det in (-0.12, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            s += (np.sin(2 * np.pi * ff * tt) + 0.3 * np.sin(4 * np.pi * ff * tt) + 0.1 * np.sin(6 * np.pi * ff * tt)) / len(ns)
    s = lp(s, 1800 if a < 21 else 2600) * env(n, 0.9, 1.2)
    lvl = 0.10 if a < 16.8 else 0.13 if a < 29.3 else 0.15
    add(s, a - 0.3, lvl, -0.2); add(np.roll(s, 300), a - 0.3, lvl, 0.2)

# ---------- piano-like plucks (arpeggio), sparse and reflective
def pluck(f, d=2.2):
    n = int(d * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (2.2 + 1.4 * k)) / k ** 1.3 for k in range(1, 7))
    return s * env(n, 0.004, 0.3)
arp = []
for a, b, ns in CH:
    step = 0.55 if a < 12 else 0.42 if a < 21.2 else 0.36
    if a >= 29.3: step = 0.6
    x = a; i = 0
    pat = [ns[1], ns[2], ns[3], ns[-1], ns[3], ns[2]]
    while x < b - 0.05:
        if not (16.6 < x < 17.2):
            add(pluck(note(pat[i % len(pat)] + 12)), x, 0.09 if a < 21 else 0.11, 0.35 * np.sin(i))
        x += step; i += 1

# ---------- low pulse building through the transformation
for x in np.arange(12.0, 21.2, 0.84):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 6) * env(n, 0.005, 0.1), x, 0.14 * min(1, (x - 11) / 6))
for x in np.arange(21.4, 29.3, 0.72):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * 49 * tt) * np.exp(-tt * 6) * env(n, 0.005, 0.1), x, 0.12)

# ---------- SFX
def noise(d): return rng.normal(0, 1, int(d * SR))
amb = lp(noise(DUR), 700) * 0.6 + bp(noise(DUR), 1500, 5000) * 0.06
swell = 0.6 + 0.4 * np.sin(2 * np.pi * t / 5.3) ** 2
ambg = np.interp(t, [0, 4.4, 5.0, 9.0, 10.8, 29, 35], [0.9, 0.9, 0.45, 0.45, 0.15, 0.15, 0.0])
add(amb * swell * ambg, 0, 0.05)
# soft gull-like distant chirps (synth), opening only
for x, f0 in [(1.1, 2300), (2.9, 2600)]:
    n = int(0.35 * SR); tt = np.arange(n) / SR
    add(np.sin(2 * np.pi * (f0 - 900 * tt / 0.35) * tt) * env(n, 0.02, 0.2) * np.exp(-tt * 4), x, 0.012, 0.6)
# keyboard taps while typing
for x in np.arange(5.25, 6.6, 0.13) + rng.uniform(-0.03, 0.03, 11):
    add(hp(noise(0.018), 2500) * env(int(0.018 * SR), 0.001, 0.012), x, 0.05, 0.1)
# message sent pop
n = int(0.12 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * (900 + 600 * tt / 0.12) * tt) * np.exp(-tt * 30), 6.7, 0.12)
# phone rise whoosh, tap, zoom whoosh, sweep shimmer, impact, dip whoosh, final shimmer
def whoosh(d, lo, hi):
    n = int(d * SR); x = noise(d); tt = np.linspace(0, 1, n)
    y = bp(x, lo, hi) * np.sin(np.pi * tt) ** 2; return y
add(whoosh(0.7, 300, 2500), 4.35, 0.10)
add(hp(noise(0.03), 1800) * env(int(0.03 * SR), 0.001, 0.02), 9.2, 0.18)
add(whoosh(1.2, 200, 4000), 9.7, 0.14)
n = int(1.0 * SR); tt = np.arange(n) / SR
shim = sum(np.sin(2 * np.pi * note(m) * tt) for m in (86, 90, 93, 98)) * env(n, 0.4, 0.5)
add(shim, 16.1, 0.03, 0.3)
add(np.sin(2 * np.pi * 42 * tt) * np.exp(-tt * 3.5) + lp(noise(1.0), 200) * np.exp(-tt * 5) * 0.4, 16.95, 0.25)
add(whoosh(0.8, 150, 1800), 20.8, 0.10)
add(shim, 29.4, 0.035, -0.3)
n = int(5.5 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 43.65 * tt) * env(n, 0.05, 3.0) * np.exp(-tt * 0.5), 29.3, 0.18)

music = np.stack([L, Rr], 1)

# ---------- VO
VO = np.zeros(N)
for vid, at in [('m1', 0.5), ('m2', 5.0), ('m3', 10.9), ('m4', 21.4), ('m5', 29.3)]:
    v, sr = sf.read(os.path.join(D, 'vo', vid + '_t.wav')); assert sr == SR
    v = hp(v, 90); i = int(at * SR); VO[i:i + len(v)] += v[:N - i]
# subtle room: short multi-tap reverb tail
rev = np.zeros(N)
for d, g in [(0.023, 0.18), (0.037, 0.14), (0.051, 0.11), (0.071, 0.08), (0.097, 0.05)]:
    rev[int(d * SR):] += VO[:N - int(d * SR)] * g
VO = VO + lp(rev, 3500) * 0.6
VO /= np.abs(VO).max() + 1e-9

# ducking (sidechain from VO envelope)
e = lp(np.abs(VO), 8); e = e / (e.max() + 1e-9)
duck = 1 - 0.68 * np.clip(e * 5, 0, 1)
duck = lp(duck, 3)
mix = music * duck[:, None] * 0.9 + VO[:, None] * 0.8
fo = np.ones(N); k = int(0.8 * SR); fo[-k:] = np.linspace(1, 0, k) ** 1.5
mix *= fo[:, None]
mix /= np.abs(mix).max() / 0.8
os.makedirs(os.path.join(D, 'build'), exist_ok=True)
sf.write(os.path.join(D, 'build', 'mix.wav'), mix.astype(np.float32), SR, subtype='FLOAT')
sf.write(os.path.join(D, 'build', 'stem_music.wav'), (music * duck[:, None]).astype(np.float32), SR, subtype='FLOAT')
sf.write(os.path.join(D, 'build', 'stem_vo.wav'), VO.astype(np.float32), SR, subtype='FLOAT')
print('mix written')
