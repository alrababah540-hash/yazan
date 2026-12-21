"""Original ambient score for the reel (no third-party audio). 37.5 s, 48 kHz stereo -> audio/music.wav
Soft pad (D major: Dmaj9 - Bm9 - Gmaj9 - Asus) + glassy bell accents on scene cuts + gentle swells."""
import numpy as np, wave
SR = 48000; DUR = 37.5; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
L = np.zeros(N); R = np.zeros(N)

def env(start, length, a, r):
    e = np.zeros(N); i0 = int(start * SR); n = int(length * SR)
    x = np.arange(n) / SR
    seg = np.minimum(1, x / a) * np.minimum(1, np.maximum(0, (length - x) / r))
    i1 = min(N, i0 + n); e[i0:i1] = seg[:i1 - i0]; return e

chords = [[50, 57, 61, 64, 66], [47, 54, 57, 61, 66], [43, 50, 54, 57, 62], [45, 52, 55, 57, 64]]
bar = 37.5 / 8
for k in range(8):
    ch = chords[k % 4]; st = k * bar - .6
    e = env(max(st, 0), bar + 1.8, 1.6, 1.8)
    for j, m in enumerate(ch):
        f = mid(m)
        for det, pan in ((-.0025, .3), (.0025, .7)):
            ph = rng.uniform(0, 6.28)
            v = (np.sin(2 * np.pi * f * (1 + det) * t + ph) + .25 * np.sin(4 * np.pi * f * (1 + det) * t + ph)) * e * (.05 if j else .08)
            L += v * (1 - pan); R += v * pan
# bass
for k in range(8):
    f = mid(chords[k % 4][0] - 12); e = env(max(k * bar - .3, 0), bar + .8, .8, 1.2)
    v = np.sin(2 * np.pi * f * t) * e * .09; L += v; R += v
# bells on cuts
cuts = [0.3, 2.4, 4.6, 7.9, 11.5, 13.4, 15.9, 18.4, 20.7, 22.9, 25.0, 29.0, 32.6, 34.9]
notes = [74, 78, 81, 76, 74, 81, 78, 83, 81, 78, 76, 74, 81, 86]
for c, m in zip(cuts, notes):
    i0 = int(c * SR); n = int(3.5 * SR); x = np.arange(n) / SR; f = mid(m)
    b = (np.sin(2 * np.pi * f * x) + .3 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 3)) * np.exp(-x * 1.6) * np.minimum(1, x / .004) * .07
    i1 = min(N, i0 + n); p = rng.uniform(.3, .7)
    L[i0:i1] += b[:i1 - i0] * (1 - p); R[i0:i1] += b[:i1 - i0] * p
# airy swells (filtered noise) at window open and logo
def swell(c, d, g):
    i0 = int((c - d) * SR); n = int((d + 1.2) * SR); x = np.arange(n) / SR
    w = rng.standard_normal(n); w = np.convolve(w, np.ones(60) / 60, 'same')
    e = np.where(x < d, (x / d) ** 2, np.exp(-(x - d) * 4)) * g
    i1 = min(N, i0 + n); L[i0:i1] += (w * e)[:i1 - i0]; R[i0:i1] += (np.roll(w, 300) * e)[:i1 - i0]
swell(3.3, 1.4, .25); swell(32.6, 1.2, .2)
# reverb: convolve with decaying noise
ir_n = int(2.4 * SR); xi = np.arange(ir_n) / SR
def rev(x, seed):
    ir = np.random.default_rng(seed).standard_normal(ir_n) * np.exp(-xi * 2.6); ir[0] = 0
    n = len(x) + ir_n; F = 1 << (n - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)]
    return y / np.abs(ir).sum() * 18
L, R = L * .7 + rev(L, 1) * .5, R * .7 + rev(R, 2) * .5
fade = np.minimum(1, t / 1.0) * np.minimum(1, np.maximum(0, (DUR - t) / 2.2))
L *= fade; R *= fade
pk = max(np.abs(L).max(), np.abs(R).max()); L *= .7 / pk; R *= .7 / pk
d = (np.stack([L, R], 1) * 32767).astype(np.int16)
with wave.open('audio/music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
print('ok', DUR)
