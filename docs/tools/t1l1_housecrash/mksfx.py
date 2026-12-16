"""t1l1 house crash: the crash's own sounds, cut from real recordings (CC0 / CC BY / CC BY-SA; sources, authors and licences in
docs/proposals/t1l1_housecrash_2026-12-14/CREDITS.txt). Mono 22050 Hz 16-bit for 3D playback. Levels matched to the retail
mix: one-shots like the retail explo_/obj_ files (peak -0.5 dBFS, loud-section RMS ~ -6 dB), loops like amb_fireloop_01.
Source folder (not shipped): H:\\hzm_work\\t1l1crash\\sfx_src. Writes sound/coop/t1l1crash/*.wav in the worktree.
[user 2026-12-15 "make sure you have realistic sound effects, use online resources as needed"]"""
import os, subprocess, numpy as np, wave
from scipy.signal import butter, sosfilt
SRC = r"H:\hzm_work\t1l1crash\sfx_src"; OUT = r"H:\hzm_work\wt_t1l1crash\sound\coop\t1l1crash"; os.makedirs(OUT, exist_ok=True)
FS = 44100; FO = 22050
def ld(d):
    f = next(os.path.join(SRC, d, x) for x in os.listdir(os.path.join(SRC, d)))
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(FS), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(float) / 32768
def cut(x, a, d): return x[int(a * FS):int((a + d) * FS)]
def pitch(x, p): return np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x) if p != 1 else x
def lp(x, f): return sosfilt(butter(4, f, 'low', fs=FS, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'high', fs=FS, output='sos'), x)
def fade(x, i=0.004, o=0.05):
    n, m = int(i * FS), int(o * FS); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[len(x) - m:] *= np.linspace(1, 0, m); return x
def loudrms(x):
    w = x[:len(x) // 2205 * 2205].reshape(-1, 2205); r = np.sqrt((w ** 2).mean(1)); return 20 * np.log10(np.sort(r)[-max(1, len(r) // 10):].mean() + 1e-12)
def level(x, target):
    """soft saturation until the loud 10 % sits at target dB, peak -0.5 dBFS"""
    x = x / (np.abs(x).max() + 1e-12)
    for g in np.arange(1, 12, .25):
        y = np.tanh(x * g) / np.tanh(g)
        if loudrms(y) >= target: break
    return y * 10 ** (-0.5 / 20)
def loop(x, xf=0.4):
    n = int(xf * FS); a, b = x[:n], x[-n:]; r = np.linspace(0, 1, n)
    return np.r_[b * (1 - r) + a * r, x[n:-n]]   # the end flows into the start
def best(x, d, step=0.25):
    """the d-second window with the most even, sustained energy"""
    h = int(step * FS); n = len(x) // h; e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)); k = int(d / step)
    s = [e[i:i + k].min() for i in range(n - k)]; i = int(np.argmax(s)); return i * step
def trim(x):
    """one-shots start on their attack (8 ms before it) and end when they have died 50 dB down"""
    h = FS // 200; n = len(x) // h; e = 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    i = max(0, int(np.argmax(e > e.max() - 24)) * h - int(.008 * FS)); j = (n - int(np.argmax(e[::-1] > e.max() - 50))) * h
    return fade(x[i:j], .002, min(.12, (j - i) / FS * .3))
def save(n, x):
    if n not in ('scrape', 'blaze'): x = trim(x)
    y = np.interp(np.arange(0, len(x) - 1, FS / FO), np.arange(len(x)), x)
    with wave.open(os.path.join(OUT, n + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(FO); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    print('%-16s %5.2f s  loud rms %.1f dB  peak %.1f dBFS' % (n, len(y) / FO, loudrms(x), 20 * np.log10(np.abs(x).max())))

# the fuselage sliding on its belly: a chain dragged over an iron deck, lower and duller, with steel scrap under it (loop)
ch = ld('chain_iron_deck'); a = best(ch, 4.4); s1 = lp(pitch(cut(ch, a, 4.4), 0.72), 3200)
sc = ld('steel_scrap_load'); b = best(sc, 3.4); s2 = lp(pitch(cut(sc, b, 3.4), 0.8), 2600)
m = min(len(s1), len(s2)); save('scrape', loop(level(s1[:m] + 0.45 * s2[:m], -10)))
# the fence: planks snapping
bc = ld('break_crunch_oga')
for i, (a, d) in enumerate(((0.05, 0.8), (1.55, 1.0)), 1): save('fence%d' % i, fade(level(pitch(cut(bc, a, d), 0.9), -7)))
# the windows: real glass
for i, d in enumerate(('glass_break_gs1', 'glass_break_gs3', 'glass_break_oga'), 1): save('pane%d' % i, fade(level(hp(ld(d), 120), -8), o=0.12))
# debris landing: wood and metal pieces thudding and clattering, heavier than the source
bf = ld('breaking_falling_oga')
for i, a in enumerate((1.0, 2.15, 4.25, 7.5), 1): save('debris%d' % i, fade(level(lp(pitch(cut(bf, a, 0.7), 0.68), 2600), -8), o=0.12))
wd = ld('wood_debris_oga')
for i, (a, d) in enumerate(((0.55, 0.9), (1.9, 0.9)), 5): save('debris%d' % i, fade(level(lp(pitch(cut(wd, a, d), 0.75), 3200), -9), o=0.15))
# the house fire grown big: a real bonfire roaring (loop), and its snaps
bo = ld('bonfire_wws'); a = best(bo, 8.4); save('blaze', loop(level(lp(cut(bo, a, 8.4), 7000), -16)))
save('snap1', fade(level(ld('fire_crackle_oga'), -14), o=0.2))
# timber: beams cracking in the heat, and the roof timbers coming down (a real tree going over)
wc = ld('wood_cracks_oga')
for i, a in enumerate((0.15, 5.75, 12.15), 1): save('creak%d' % i, fade(level(pitch(cut(wc, a, 1.0), 0.8), -9), o=0.2))
tf = ld('tree_felling'); save('timber', fade(level(lp(pitch(cut(tf, 16.8, 6.6), 0.85), 6000), -7), o=0.6))
