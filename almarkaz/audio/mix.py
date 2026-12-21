"""Reel mix: ElevenLabs score + ElevenLabs VO (placed on TL.vo) + synthesized SFX on picture cuts.
Outputs build/vo.wav, build/sfx.wav, build/music.wav, build/mix.wav (pre-master)."""
import numpy as np, subprocess, json, os
R = 48000; DUR = 51.0; N = int(R * DUR)
D = os.path.dirname(os.path.abspath(__file__)); B = f'{D}/build'; os.makedirs(B, exist_ok=True)
VO = {'A1': 0.30, 'A2': 6.90, 'A3': 14.20, 'A4': 21.65, 'A5': 30.40, 'A6': 40.90}   # Arabic VO; mirrors render/timeline.js

def load(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'])
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
def place(buf, x, t, g=1.0):
    i = int(t * R); n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g
def save(x, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', p], input=x.astype(np.float32).tobytes(), check=True)

rng = np.random.default_rng(7)
def boom(dur=2.6, f0=62, f1=31, g=1.0):
    t = np.arange(int(dur * R)) / R; f = f1 + (f0 - f1) * np.exp(-t * 3.2)
    ph = 2 * np.pi * np.cumsum(f) / R; env = (1 - np.exp(-t * 180)) * np.exp(-t * 1.7)
    s = np.sin(ph) * env + 0.25 * np.sin(2 * ph) * env * np.exp(-t * 4)
    click = rng.standard_normal(len(t)) * np.exp(-t * 90) * 0.18
    x = (s + click) * g; return np.stack([x, x], 1)
def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def whoosh(dur=1.1, peak=0.8, g=0.5):
    n = int(dur * R); t = np.arange(n) / R
    env = np.where(t < peak, (t / peak) ** 2.2, np.exp(-(t - peak) * 9))
    nz = rng.standard_normal((n, 2)); out = np.zeros_like(nz)
    for c in range(2):  # sweep the cutoff upward with the swell
        seg = 2400; y = []; acc = 0.0
        for k in range(0, n, seg):
            a = 0.02 + 0.25 * env[k]; chunk = nz[k:k + seg, c]
            yy = np.empty_like(chunk)
            for i, v in enumerate(chunk): acc += a * (v - acc); yy[i] = acc
            y.append(yy)
        out[:, c] = np.concatenate(y)[:n]
    out *= env[:, None]; out /= np.abs(out).max() + 1e-9; return out * g
def tick(g=0.25):
    t = np.arange(int(0.08 * R)) / R; x = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 70) * g; return np.stack([x, x], 1)
def shimmer(dur=2.5, g=0.12):
    t = np.arange(int(dur * R)) / R; env = (1 - np.exp(-t * 6)) * np.exp(-t * 1.2); x = np.zeros_like(t)
    for f in (1318.5, 1760, 2093, 2637): x += np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t + f))
    x = x / 4 * env * g; return np.stack([x, np.roll(x, 240)], 1)

# --- VO
vo = np.zeros((N, 2), np.float32)
for k, t in VO.items(): place(vo, load(f'{D}/vo_ar/{k}.wav'), t, 1.0)
# --- SFX on cuts (seconds mirror timeline.js)
sfx = np.zeros((N, 2), np.float32)
place(sfx, boom(3.2, 58, 28, 0.95), 0.16)          # AED 1 BILLION
place(sfx, boom(1.8, 75, 40, 0.55), 1.05)          # first picture
place(sfx, whoosh(0.7, 0.55, 0.32), 4.35 - 0.55)    # sold out
place(sfx, boom(1.6, 70, 38, 0.45), 4.35)
place(sfx, whoosh(1.0, 0.8, 0.3), 6.8 - 0.8)
place(sfx, whoosh(1.0, 0.8, 0.26), 10.4 - 0.8)
place(sfx, whoosh(1.3, 1.0, 0.42), 14.1 - 1.0)      # into map
place(sfx, boom(1.4, 80, 45, 0.35), 14.1)
for tt in (16.2, 16.55): place(sfx, tick(0.12), tt)  # map highlights
place(sfx, whoosh(1.0, 0.8, 0.3), 17.3 - 0.8)
for tt in (17.45, 17.65, 17.85): place(sfx, tick(0.10), tt)
C = 21.55                                           # chart
place(sfx, whoosh(1.2, 0.9, 0.38), C - 0.9)
for dt in (0.55, 2.7, 3.4, 4.5): place(sfx, tick(0.13), C + dt)
place(sfx, boom(1.6, 72, 40, 0.42), C + 4.55)       # +104%
place(sfx, whoosh(0.9, 0.7, 0.3), 28.55 - 0.7)      # connected
place(sfx, shimmer(2.6, 0.10), 28.6)
place(sfx, whoosh(1.2, 0.9, 0.34), 30.2 - 0.9)      # Seed Residences
place(sfx, boom(1.8, 66, 36, 0.4), 30.2)
place(sfx, whoosh(0.8, 0.6, 0.24), 33.6 - 0.6)      # Seed 1
place(sfx, tick(0.12), 33.8)
place(sfx, whoosh(0.8, 0.6, 0.24), 36.6 - 0.6)      # Seed 2
place(sfx, tick(0.12), 36.8)
place(sfx, whoosh(1.3, 1.0, 0.36), 39.6 - 1.0)      # three projects
place(sfx, boom(2.2, 60, 30, 0.55), 39.6)
for dt in (0.45, 0.73, 1.01): place(sfx, tick(0.11), 39.6 + dt)
place(sfx, shimmer(2.4, 0.11), 41.8)                # ALMARKAZ | ADGM
place(sfx, whoosh(1.1, 0.9, 0.3), 43.4 - 0.9)
place(sfx, boom(3.2, 55, 27, 0.75), 48.0)          # brand
place(sfx, shimmer(2.4, 0.12), 48.1)
# --- music: skip the 0.45 s lead-in so the score lands with the first hit; fade to DUR
mus = load(f'{D}/music/m3.mp3')[int(0.3 * R):][:N]
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
t = np.arange(N) / R; mus *= np.clip((DUR - t) / 1.6, 0, 1)[:, None]
save(vo, f'{B}/vo.wav'); save(sfx, f'{B}/sfx.wav'); save(mus, f'{B}/music.wav')
# duck music under VO (sidechain), sum, gentle bus glue
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B}/music.wav', '-i', f'{B}/vo.wav', '-i', f'{B}/sfx.wav', '-filter_complex',
  '[1:a]asplit=2[v1][v2];[0:a]volume=0.62[m];[m][v1]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350:makeup=1[md];'
  '[v2]highpass=f=80,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=0.12:ratio=3:attack=5:release=120:makeup=1.6[vv];'
  '[md][vv][2:a]amix=inputs=3:normalize=0:weights=1 1 0.75,alimiter=limit=0.95[out]', '-map', '[out]', f'{B}/mix.wav'], check=True)
print('mix ok')
