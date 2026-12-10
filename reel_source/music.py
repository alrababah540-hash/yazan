import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 44100
DUR = 30.0
BPM = 120
BEAT = 60 / BPM
N = int(SR * DUR)
rng = np.random.default_rng(7)
DROP = 3.5
END = 27.5
CUTS = [3.5, 6.5, 10.0, 13.0, 17.0, 21.0, 24.5, 27.5]

def t_arr(n): return np.arange(n) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def note(m): return 440 * 2 ** ((m - 69) / 12)

L = np.zeros(N); R = np.zeros(N)
def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N: return
    sig = sig[: N - i]
    L[i:i+len(sig)] += sig * gain * np.sqrt(0.5 * (1 - pan))
    R[i:i+len(sig)] += sig * gain * np.sqrt(0.5 * (1 + pan))

# ---------- chords: Am9 | Fmaj7 | Cmaj7/E | G6 (2s each) ----------
chords = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 69], [52, 55, 60, 64, 71], [55, 59, 62, 64, 67]]
roots = [45, 41, 40, 43]

# Pad: detuned saws, lowpassed, slow attack
def saw(f, n, ph=0):
    t = t_arr(n); return 2 * ((t * f + ph) % 1) - 1
pad = np.zeros(N); padR = np.zeros(N)
bar = 2.0
for b in range(int(DUR / bar) + 1):
    ch = chords[b % 4]; n = int(bar * SR * 1.15); s = int(b * bar * SR)
    env = np.minimum(1, t_arr(n) / 0.35) * np.minimum(1, (n - np.arange(n)) / (0.4 * SR))
    for m in ch:
        f = note(m)
        for d, tgt in ((-0.09, 'L'), (0.0, 'B'), (0.09, 'R')):
            w = saw(f * 2 ** (d / 12), n, rng.random()) * env / len(ch)
            e = min(N, s + n); w = w[: e - s]
            if tgt in 'LB': pad[s:e] += w
            if tgt in 'RB': padR[s:e] += w
# filter opens up over the intro
cut_env = np.interp(t_arr(N), [0, DROP, END, DUR], [500, 2600, 2600, 700])
def sweep_lp(x):
    out = np.zeros_like(x); blk = 2048
    for i in range(0, len(x), blk):
        f = cut_env[i]; out[i:i+blk] = lp(x[max(0, i-4096):i+blk], f)[-len(x[i:i+blk]):]
    return out
pad = sweep_lp(pad); padR = sweep_lp(padR)

# ---------- kick + sidechain ----------
kick_n = int(0.45 * SR); kt = t_arr(kick_n)
freq = 45 + 110 * np.exp(-kt * 28)
kick = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-kt * 7)
kick += 0.4 * np.exp(-kt * 300) * rng.standard_normal(kick_n) * 0.3
kick = np.tanh(kick * 1.6)
duck = np.ones(N)
beats = np.arange(DROP, END, BEAT)
dk = 1 - 0.65 * np.exp(-t_arr(int(BEAT * SR)) * 9)
for bt in beats:
    add(kick, bt, 0.9)
    i = int(bt * SR); duck[i:i+len(dk)] = np.minimum(duck[i:i+len(dk)], dk[: N - i])
L += pad * duck * 0.55; R += padR * duck * 0.55

# ---------- sub bass (follows roots, offbeat pumping) ----------
for b in range(int(DROP / bar), int(END / bar) + 1):
    for k in range(4):
        st = b * bar + k * BEAT + BEAT / 2
        if st < DROP or st >= END: continue
        n = int(BEAT * 0.48 * SR); tt = t_arr(n)
        f = note(roots[b % 4] - 12 + 12)
        s = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
        s *= np.minimum(1, tt / 0.01) * np.exp(-tt * 4)
        add(np.tanh(s * 1.5), st, 0.32)

# ---------- hats / claps / shaker ----------
def hat(n_s=0.06, f=7000):
    n = int(n_s * SR); x = hp(rng.standard_normal(n), f, 4); return x * np.exp(-t_arr(n) * 60)
for bt in np.arange(DROP, END, BEAT):
    add(hat(0.08), bt + BEAT / 2, 0.22, 0.25)
    add(hat(0.03, 9000), bt + BEAT * 0.25, 0.06, -0.4)
    add(hat(0.03, 9000), bt + BEAT * 0.75, 0.06, 0.4)
clap_n = int(0.3 * SR); ct = t_arr(clap_n)
clapsig = bp(rng.standard_normal(clap_n), 900, 3500)
cenv = sum(np.exp(-np.maximum(0, ct - o) * 40) * (ct >= o) for o in (0, 0.012, 0.024))
clap = clapsig * cenv * np.exp(-ct * 12)
for bt in np.arange(DROP + BEAT, END, 2 * BEAT):
    add(clap, bt, 0.28)

# ---------- pluck arpeggio with ping-pong delay ----------
arp = np.zeros(N); arpR = np.zeros(N)
sx = BEAT / 4
pattern = [0, 2, 4, 1, 3, 4, 2, 1]
t0 = 1.0
k = 0
st = t0
while st < END - 0.01:
    b = int(st / bar); ch = chords[b % 4]
    m = ch[pattern[k % 8] % len(ch)] + 12
    n = int(0.35 * SR); tt = t_arr(n); f = note(m)
    s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt * 14) * np.minimum(1, tt / 0.002)
    g = 0.11 if st >= DROP else 0.11 * (st - t0) / (DROP - t0)
    i = int(st * SR); e = min(N, i + n)
    arp[i:e] += s[: e - i] * g
    st += sx; k += 1
dl = int(BEAT * 0.75 * SR)
for rep in range(1, 5):
    g = 0.45 ** rep
    sh = np.zeros(N); sh[dl * rep:] = arp[: N - dl * rep] * g
    if rep % 2: arpR += sh
    else: arp += sh
L += lp(arp, 5000) * 0.9; R += lp(arpR + arp * 0.5, 5000) * 0.9

# ---------- risers, whooshes, impacts ----------
def whoosh(d=0.6):
    n = int(d * SR); tt = t_arr(n); x = rng.standard_normal(n)
    env = (tt / d) ** 2.2
    out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        fc = 400 + 6000 * (i / n) ** 2
        out[i:i+blk] = bp(x[max(0, i-2048):i+blk], fc * 0.6, min(fc * 1.6, 20000))[-len(x[i:i+blk]):]
    return out * env
def impact():
    n = int(2.2 * SR); tt = t_arr(n)
    boom = np.sin(2 * np.pi * np.cumsum(30 + 80 * np.exp(-tt * 10)) / SR) * np.exp(-tt * 2.2)
    noise = lp(rng.standard_normal(n), 2500) * np.exp(-tt * 5) * 0.5
    return np.tanh((boom + noise) * 1.4)
# long riser into the drop
add(whoosh(2.2), DROP - 2.2, 0.35)
add(impact(), DROP, 0.75)
for c in CUTS[1:-1]:
    add(whoosh(0.5), c - 0.5, 0.22, rng.uniform(-0.5, 0.5))
add(whoosh(1.2), END - 1.2, 0.3)
add(impact(), END, 0.7)
# soft piano-ish chime on the hook
for i, m in enumerate([76, 79, 83]):
    n = int(2.5 * SR); tt = t_arr(n); f = note(m)
    s = (np.sin(2*np.pi*f*tt) + 0.3*np.sin(4*np.pi*f*tt)) * np.exp(-tt * 2.5) * np.minimum(1, tt/0.003)
    add(s, 0.15 + i * 0.25, 0.12, -0.3 + i * 0.3)
# final sparkle
for i, m in enumerate([69, 72, 76, 81]):
    n = int(2.5 * SR); tt = t_arr(n); f = note(m)
    s = np.sin(2*np.pi*f*tt) * np.exp(-tt * 1.8) * np.minimum(1, tt/0.003)
    add(s, END + i * 0.12, 0.10, -0.4 + i * 0.25)

# ---------- reverb ----------
ir_n = int(2.0 * SR); it = t_arr(ir_n)
irL = rng.standard_normal(ir_n) * np.exp(-it * 3.2); irR = rng.standard_normal(ir_n) * np.exp(-it * 3.2)
irL = lp(irL, 6000); irR = lp(irR, 6000)
wetL = fftconvolve(L, irL)[:N]; wetR = fftconvolve(R, irR)[:N]
wetL /= np.abs(wetL).max(); wetR /= np.abs(wetR).max()
pk = max(np.abs(L).max(), np.abs(R).max())
L = L / pk + 0.18 * wetL; R = R / pk + 0.18 * wetR

# master: gentle glue, fades
fade = np.minimum(1, t_arr(N) / 0.05) * np.clip((DUR - t_arr(N)) / 1.6, 0, 1) ** 1.5
L = np.tanh(L * 1.3) * fade; R = np.tanh(R * 1.3) * fade
pk = max(np.abs(L).max(), np.abs(R).max())
out = np.stack([L, R], 1) / pk * 0.89
wavfile.write('/tmp/claude-0/s/488528419612/scratchpad/music.wav', SR, (out * 32767).astype(np.int16))
print('ok')
