import numpy as np, wave, os
WORK = os.environ.get("TRAILER_WORK", "/tmp/dotcleaner-trailer"); os.makedirs(WORK, exist_ok=True)
SR = 44100; DUR = 35.5; BPM = 120; beat = 60 / BPM
n = int(SR * DUR); L = np.zeros(n); R = np.zeros(n)
def f(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t0, pan=0.0, g=1.0):
    i = int(t0 * SR); j = min(n, i + len(sig))
    if i >= n: return
    L[i:j] += sig[:j - i] * g * (1 - max(pan, 0)); R[i:j] += sig[:j - i] * g * (1 + min(pan, 0))
def env(l, a=0.004, r=0.08):
    e = np.ones(l); na = int(a * SR); nr = int(r * SR)
    e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e
def pulse(fr, d, duty=0.25):
    t = np.arange(int(d * SR)) / SR; ph = (t * fr) % 1.0
    return (np.where(ph < duty, 1.0, -1.0)) * env(len(t), 0.003, min(0.06, d * 0.5)) * np.exp(-t * 3.0)
def tri(fr, d):
    t = np.arange(int(d * SR)) / SR; return (2 * np.abs(2 * ((t * fr) % 1.0) - 1) - 1) * env(len(t), 0.004, 0.05)
def kick():
    t = np.arange(int(0.22 * SR)) / SR; fr = 120 * np.exp(-t * 22) + 45
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 14)
def hat():
    t = np.arange(int(0.05 * SR)) / SR; return np.random.RandomState(1).randn(len(t)) * np.exp(-t * 90) * 0.5
# chords as root midi + minor/major triad; bars of 2 s (4 beats)
A = [(57, 0), (53, 1), (48, 1), (55, 1)]          # Am F C G  (tense, sparse)
B = [(48, 1), (55, 1), (57, 0), (53, 1)]          # C G Am F  (bright)
def triad(root, major): return [root, root + (4 if major else 3), root + 7]
t_bar = 0.0; bar = 0
while t_bar < DUR - 0.01:
    chord = (A if t_bar < 9.0 else B)[bar % 4]; root, major = chord; notes = triad(root + 12, major)
    bright = t_bar >= 9.0
    for k in range(8):                                  # 8th-note bass
        tb = t_bar + k * beat / 2
        if tb >= DUR: break
        if bright or k % 2 == 0: add(tri(f(root - 12), beat / 2 * 0.9), tb, 0, 0.55)
    for k in range(16):                                 # 16th arpeggio
        tb = t_bar + k * beat / 4
        if tb >= DUR: break
        if not bright and tb > 5.0 and k % 2: continue
        nt = notes[[0, 1, 2, 1][k % 4]] + (12 if k % 8 >= 4 else 0)
        add(pulse(f(nt + 12), beat / 4 * 0.95), tb, 0.35 if k % 2 else -0.35, 0.16 if bright else 0.10)
    if bright:
        for k in range(4):
            tb = t_bar + k * beat
            if tb < DUR - 1.2: add(kick(), tb, 0, 0.9)
        for k in range(8):
            tb = t_bar + k * beat / 2
            if k % 2 and tb < DUR - 1.2: add(hat(), tb, 0.2, 0.5)
    t_bar += 4 * beat; bar += 1
# riser into the reveal (7.2 -> 9.0) and a hit at 9.0
d = 1.8; t = np.arange(int(d * SR)) / SR
rs = np.random.RandomState(3).randn(len(t)) * (t / d) ** 2 * 0.25
rs = np.convolve(rs, np.ones(12) / 12, mode="same"); add(rs, 7.2, 0, 1.0)
t = np.arange(int(0.9 * SR)) / SR; add(np.sin(2 * np.pi * 55 * t) * np.exp(-t * 4) * 0.9 + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 6) * 0.3, 9.0, 0, 0.9)
# final chord ring (C major) at 31.0
for m in (60, 64, 67, 72):
    t = np.arange(int(4.5 * SR)) / SR; add(np.sin(2 * np.pi * f(m) * t) * np.exp(-t * 0.7) * 0.2 * env(len(t), 0.01, 1.5), 31.0, 0, 1.0)
# master: gentle low-pass via smoothing, normalise, fades
for ch in (L, R):
    ch[:] = np.convolve(ch, np.ones(3) / 3, mode="same")
m = max(np.abs(L).max(), np.abs(R).max()); L *= 0.7 / m; R *= 0.7 / m
fi = int(0.6 * SR); fo = int(2.2 * SR)
for ch in (L, R): ch[:fi] *= np.linspace(0, 1, fi); ch[-fo:] *= np.linspace(1, 0, fo)
pcm = (np.stack([L, R], 1) * 32767).astype(np.int16)
with wave.open(f"{WORK}/music.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("music ok", DUR)
