"""mkbell.py: the alarm bell of the burning town (user 2026-12-15 item 12; REFERENCES.md: at Sainte-Mere-Eglise the alarm bell was
rung for help with the fire). From the stock bell (sound/weapons/impact/bellring1.wav, 4.7 s) pitched down for a heavier church
bell, rung in hurried, uneven strokes (a man on a rope in a hurry, not the hour), far off: low-passed, a little reverb.
Writes sound/coop/town/bell_a.wav, bell_b.wav (22050 Hz mono) in the worktree; dry copies stay in scratch vox/bell_dry_*.wav."""
import subprocess, numpy as np, os
from scipy.signal import butter, sosfilt, fftconvolve
import paks
SR = 22050
W = r"H:\hzm_work\wt_t1l1crash\sound\coop\town"; os.makedirs(W, exist_ok=True)
open(r"H:\hzm_work\t1l1crash\vox\bellring1.wav", "wb").write(paks.read("sound/weapons/impact/bellring1.wav"))
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', r"H:\hzm_work\t1l1crash\vox\bellring1.wav", '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                                 stdout=subprocess.PIPE, check=True).stdout, np.int16).astype(float) / 32768
def wr(p, y):
    y = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=y.tobytes(), check=True)
def pitch(y, p): return np.interp(np.arange(int(len(y) / p)) * p, np.arange(len(y)), y)
def seq(seed, n, dur):
    r = np.random.default_rng(seed); out = np.zeros(int(dur * SR)); t = 0.3
    for k in range(n):
        s = pitch(x, r.uniform(0.70, 0.74)) * r.uniform(0.7, 1.0)
        i = int(t * SR); s = s[:len(out) - i]; out[i:i + len(s)] += s
        t += r.uniform(0.75, 1.45) + (r.uniform(1.5, 3.0) if r.random() < 0.12 else 0)   # now and then he loses the rope
        if t > dur - 5: break
    return out
for name, seed, n in (("a", 3, 16), ("b", 8, 13)):
    d = seq(seed, n, 24.0)
    wr(r"H:\hzm_work\t1l1crash\vox\bell_dry_%s.wav" % name, d / max(1e-6, np.abs(d).max()) * 0.9)
    f = sosfilt(butter(2, 2200, 'low', fs=SR, output='sos'), d)               # far off: the highs go first
    f = sosfilt(butter(1, 120, 'high', fs=SR, output='sos'), f)
    ir = np.random.default_rng(1).normal(0, 1, int(1.6 * SR)) * np.exp(-np.arange(int(1.6 * SR)) / (0.45 * SR))
    wet = fftconvolve(f, ir)[:len(f)]; wet /= np.abs(wet).max() + 1e-9
    y = 0.72 * f / (np.abs(f).max() + 1e-9) + 0.28 * wet
    fade = np.ones(len(y)); k = int(3 * SR); fade[-k:] = np.linspace(1, 0, k); y *= fade
    wr(W + r"\bell_%s.wav" % name, y / np.abs(y).max() * 0.8)
    print(name, len(y) / SR)
