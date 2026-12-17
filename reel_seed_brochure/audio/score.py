"""Original cinematic score + SFX for the Seed Residences brochure reel, synthesised in NumPy.
Cue-locked to the scene cuts; ducked under the VO; writes build/mix.wav (48 kHz stereo)."""
import json, os, wave
import numpy as np
from scipy.signal import butter, sosfilt

R = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 35.0; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def env(a, d, s, r, n):
    e = np.ones(n) * s; A, D, Rl = int(a*SR), int(d*SR), int(r*SR)
    e[:A] = np.linspace(0, 1, A); e[A:A+D] = np.linspace(1, s, D); e[-Rl:] *= np.linspace(1, 0, Rl); return e
def nf(m): return 440 * 2 ** ((m - 69) / 12)

L = np.zeros(N); Rr = np.zeros(N)
def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR); j = min(N, i + len(sig)); s = sig[:j-i] * gain
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4); Rr[i:j] += s * np.sin((pan + 1) * np.pi / 4)

# --- pad: chord per section, slow swell, detuned partials ---
chords = [(0, 9, [40, 52, 59, 62, 66]),      # Em(add9)
          (9, 16, [36, 48, 55, 59, 64]),     # Cmaj7
          (16, 23.4, [43, 55, 62, 66, 71]),  # Gmaj7
          (23.4, 28.6, [38, 50, 57, 61, 66]),# D(add9)/C#
          (28.6, 31.6, [35, 47, 54, 57, 63]),# B7sus
          (31.6, 35, [40, 52, 59, 64, 67, 71])]# Em9 resolve
for a, b, notes in chords:
    n = int((b - a + 1.2) * SR); tt = np.arange(n) / SR; sig = np.zeros(n)
    for k, m in enumerate(notes):
        for det in (-0.07, 0.0, 0.06):
            f = nf(m + det); ph = rng.uniform(0, 6.28)
            sig += (np.sin(2*np.pi*f*tt + ph) + 0.35*np.sin(4*np.pi*f*tt + ph) + 0.12*np.sin(6*np.pi*f*tt)) / (1 + 0.25*k)
    sig *= (1 + 0.15 * np.sin(2*np.pi*0.23*tt)); sig = lp(sig, 1800 if a < 31 else 2600)
    sig *= env(1.2, 0.5, 1.0, 1.4, n); sig /= np.max(np.abs(sig)) + 1e-9
    add(sig, max(0, a - 0.4), 0.16, 0.0)

# --- sub drone ---
sub = np.sin(2*np.pi*nf(28)*t) * 0.5 + np.sin(2*np.pi*nf(40)*t) * 0.2
sub *= np.clip(t / 2.5, 0, 1) * np.clip((DUR - t) / 2.0, 0, 1)
add(sub, 0, 0.18)

# --- heartbeat pulse (soft kick) from 4 s to 29 s, 84 bpm ---
def kick():
    n = int(0.5*SR); tt = np.arange(n)/SR; f = 48 + 70*np.exp(-tt*28)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-tt*7)
beat = 60 / 90
for k in np.arange(4.0, 31.5, beat):
    g = 0.5 if 9 <= k < 28.6 else 0.32
    add(kick(), k, g)
# ticking shaker 9-24 s on 8ths
for k in np.arange(9.0, 28.5, beat/2):
    n = int(0.08*SR); s = hp(rng.standard_normal(n), 6000) * np.exp(-np.arange(n)/SR*60)
    add(s, k, 0.035 if int(round((k-9)/(beat/2))) % 2 else 0.055, rng.uniform(-0.4, 0.4))

# --- piano-ish motif (bell tones) on key moments ---
def bell(m, dur=2.5):
    n = int(dur*SR); tt = np.arange(n)/SR; f = nf(m)
    return (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*2.01*f*tt)*np.exp(-tt*3) + 0.15*np.sin(2*np.pi*3.98*f*tt)*np.exp(-tt*6)) * np.exp(-tt*1.6)
for st, m, p in [(0.6, 76, -0.3), (1.6, 74, 0.3), (2.6, 71, -0.1), (4.05, 64, 0), (4.05, 71, 0), (9.0, 72, 0.2), (12.3, 76, -0.2), (16.0, 74, -0.2),
                 (20.0, 78, 0.2), (23.4, 73, 0), (28.6, 71, 0.2), (31.6, 64, 0), (31.6, 71, 0), (31.6, 76, 0), (33.5, 79, 0.2)]:
    add(bell(m), st, 0.07, p)

# --- risers + impacts + whooshes at cuts ---
def riser(d):
    n = int(d*SR); tt = np.arange(n)/SR; x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = 300 + 5000 * (i/n) ** 2; out[i:i+seg] = bp(x[max(0,i-512):i+seg], fc, fc*1.6)[-len(out[i:i+seg]):]
    return out * (tt/d) ** 2
def impact():
    n = int(2.5*SR); tt = np.arange(n)/SR; f = 32 + 60*np.exp(-tt*9)
    b = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-tt*2.2)
    return b + lp(rng.standard_normal(n), 900) * np.exp(-tt*5) * 0.5
def whoosh(d=0.7):
    n = int(d*SR); tt = np.arange(n)/SR; x = bp(rng.standard_normal(n), 400, 3500)
    return x * np.sin(np.pi * tt / d) ** 2
add(riser(1.6), 4.0 - 1.6, 0.12); add(impact(), 4.0, 0.55)
add(riser(2.2), 31.6 - 2.2, 0.14); add(impact(), 31.6, 0.6)
for c in [9.0, 16.0, 23.4, 28.6]: add(riser(0.9), c - 0.9, 0.06); add(whoosh(), c - 0.35, 0.10, rng.uniform(-.5, .5))
for c in [12.3, 18.2, 20.0, 21.6, 25.6, 33.5]: add(whoosh(0.5), c - 0.25, 0.05, rng.uniform(-.6, .6))
# ambient air bed
air = lp(hp(rng.standard_normal(N), 200), 3000) * 0.02; L += air; Rr += lp(hp(rng.standard_normal(N), 200), 3000) * 0.02

music = np.stack([L, Rr], 1); music /= np.max(np.abs(music)) + 1e-9; music *= 0.5

# --- VO track + ducking ---
NA = json.load(open(f'{R}/narration.json')); vo = np.zeros(N)
for ln in NA['lines']:
    with wave.open(f'{R}/vo/{ln["id"]}.wav') as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
    a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)  # resample to 48 k
    i = int(ln['t'] * SR); vo[i:i+len(a)] += a[:N-i]
# gentle VO polish: high-pass + presence
vo = hp(vo, 90); vo = vo + 0.25 * bp(vo, 2500, 6000); vo /= np.max(np.abs(vo)) + 1e-9; vo *= 0.8
venv = np.convolve(np.abs(vo), np.ones(int(.12*SR)) / int(.12*SR), 'same'); duck = 1 - 0.55 * np.clip(venv / 0.08, 0, 1)
duck = np.convolve(duck, np.ones(int(.08*SR)) / int(.08*SR), 'same')
mix = music * duck[:, None] + vo[:, None] * np.array([1.0, 1.0])
mix *= np.clip((DUR - t) / 0.8, 0, 1)[:, None]  # tail fade
mix /= np.max(np.abs(mix)) + 1e-9; mix *= 0.9
os.makedirs(f'{R}/../build', exist_ok=True)
for name, x in [('mix', mix), ('music', music), ('vo', np.stack([vo, vo], 1))]:
    with wave.open(f'{R}/../build/{name}.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
print('ok')
