"""Base sheet + hand-drawn insignia -> 2048 uniform sheets. Our own art; stock colours/layout kept (the base IS the
stock sheet upscaled), only the insignia footprints are repainted."""
import sys, os, numpy as np, cv2
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import insignia as I
UP = r"H:\hzm_work\paras\up"; OUT = r"H:\hzm_work\paras\out"
SRCD = r"H:\hzm_work\paras\src\\"
SRC = {"air_coat": SRCD + "air_coat__pak1__maintt_tga.png", "air_pt_coat": SRCD + "air_pt_coat__pak1__maintt_jpg.png", "uk_air_pt_coat": SRCD + "uk_air_pt_coat__pak1__maintt_jpg.png"}
ART = {"us101": lambda: I.make_101st(800), "peg": lambda: I.make_pegasus(600), "strip": lambda: I.make_strip("AIRBORNE", 800, 220),
       "title": lambda: I.make_title("PARACHUTE REGIMENT", 1000), "wings": lambda: I.make_wings(800)}
_cache = {}
def art(k):
    if k not in _cache: _cache[k] = ART[k]()
    return _cache[k]
# sheet -> (base file, source size, [ (art, centre x, centre y, width or None, height or None, rot180) ] in SOURCE px,
#           [ old footprint boxes to inpaint (x0, y0, x1, y1) in source px ])
SHEETS = {
 "air_coat": ("air_coat_x8.png", 256, [("us101", 134.3, 232.6, None, 15.6, True)], [(127.5, 223.5, 141, 242)]),
 "air_pt_coat": ("air_pt_coat_x4.png", 512, [("us101", 267.6, 463.6, None, 36.5, True)], [(254, 443, 282, 485)]),
 "uk_air_pt_coat": ("uk_air_pt_coat_x4.png", 512,
    [("title", 420.0, 302.8, 34.5, None, False), ("wings", 418.0, 314.2, 24.0, None, False), ("peg", 418.6, 332.6, 16.0, 16.0, False),
     ("strip", 418.2, 348.6, 24.0, 6.4, False),
     ("strip", 267.6, 450.0, 22.0, 6.2, True), ("peg", 268.8, 467.6, 16.4, 16.4, True), ("title", 267.0, 485.4, 34.0, None, True)],
    [(400, 293, 440, 322), (408, 322, 429, 343), (403, 343, 433, 355), (254, 444, 281, 456), (258, 456, 280, 479), (247, 475, 287, 496)]),
 "air_pants": ("air_pants_x8.png", 256, [], []),
 "air_pt_pants": ("air_pt_pants_x4.png", 512, [], []),
 "uk_air_pt_pants": ("uk_air_pt_pants_x4.png", 512, [], []),
}
def weave(h, w, seed):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    tw = np.sin(2 * np.pi * (x + y) / 3.4) * 0.55 + np.sin(2 * np.pi * (x - y) / 5.1) * 0.20      # twill + cross thread
    fine = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7)
    mott = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 18); mott /= mott.std() + 1e-6
    return tw, fine / (fine.std() + 1e-6), mott
def shade_from(base_rgb, x0, y0, x1, y1):
    L = base_rgb[y0:y1, x0:x1].astype(np.float32).mean(2)
    L = cv2.GaussianBlur(L, (0, 0), 1.2)
    return np.clip(L / max(1.0, np.median(L)), 0.72, 1.18)
def build(name):
    bf, src, items, olds = SHEETS[name]
    base = np.asarray(Image.open(os.path.join(UP, bf)).convert("RGB"))
    if base.shape[0] != 2048:
        base = np.asarray(Image.fromarray(base).resize((2048, 2048), Image.LANCZOS))
    k = 2048 / src
    out = base.copy()
    if olds:   # paint the stock insignia out of the base first: only the texels the stock art actually covers (its
               # deviation from a median-filtered copy of the stock sheet), dilated one source texel, feathered
        srcim = np.asarray(Image.open(SRC[name]).convert("RGB"))
        bg = cv2.medianBlur(srcim, 15).astype(np.float32)
        dev = (np.abs(srcim.astype(np.float32) - bg).max(2) > 20) | (srcim.mean(2) < 60) | ((srcim.max(2).astype(int) - srcim.min(2)) > 45)
        ms = np.zeros(srcim.shape[:2], np.uint8)
        for x0, y0, x1, y1 in olds:
            ms[int(y0):int(np.ceil(y1)), int(x0):int(np.ceil(x1))] = dev[int(y0):int(np.ceil(y1)), int(x0):int(np.ceil(x1))]
        ms = cv2.dilate(ms, np.ones((5, 5), np.uint8))
        m = cv2.resize(ms * 255, (2048, 2048), interpolation=cv2.INTER_NEAREST)
        fill = cv2.inpaint(out, m, int(2 * k), cv2.INPAINT_TELEA)
        feather = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 0.8 * k)[..., None]
        feather = np.maximum(feather, m[..., None] / 255.0)
        out = (fill * feather + out * (1 - feather)).astype(np.uint8)
    outf = out.astype(np.float32)
    for key, cx, cy, wd, ht, rot in items:
        a = art(key)
        ar = a.width / a.height
        if wd is None: wd = ht * ar
        if ht is None: ht = wd / ar
        W, H = max(2, int(round(wd * k))), max(2, int(round(ht * k)))
        im = a.resize((W, H), Image.LANCZOS)
        if rot: im = im.rotate(180)
        im = im.filter(ImageFilter.GaussianBlur(0.45 * k / 4))           # thread softness, no vector-crisp edges
        rgba = np.asarray(im).astype(np.float32)
        x0, y0 = int(round(cx * k - W / 2)), int(round(cy * k - H / 2))
        x1, y1 = x0 + W, y0 + H
        sh = shade_from(base, x0, y0, x1, y1)[..., None]
        al = rgba[..., 3:4] / 255.0
        col = rgba[..., :3]
        cloth = outf[y0:y1, x0:x1]
        col = col * 0.90 + cloth * 0.10                                   # pick up the cloth's cast (dust, fade)
        col = col * (sh ** 0.9)                                           # fold shading from the base sheet
        grime = cv2.GaussianBlur(np.random.default_rng(int(cx * 7 + cy)).standard_normal((H, W)).astype(np.float32), (0, 0), 1.5 * k / 4)
        col = col * (1 - 0.06 * np.clip(grime / (grime.std() + 1e-6), -2, 2))[..., None]
        col = col * 0.93 + 6                                              # thread is never pure black or white
        # embroidered edge: a soft dark lip just outside the patch
        lip = cv2.GaussianBlur(rgba[..., 3], (0, 0), 0.9 * k / 4) / 255.0
        lip = np.clip(lip - al[..., 0], 0, 1)[..., None] * 0.55
        cloth = cloth * (1 - lip * 0.55)
        outf[y0:y1, x0:x1] = cloth * (1 - al) + col * al
    # fabric weave over the whole sheet (patches included, at half strength they read as embroidery)
    tw, fine, mott = weave(2048, 2048, __import__("zlib").crc32(name.encode()) & 0xffff)
    mul = 1 + 0.030 * tw + 0.022 * fine + 0.025 * mott
    outf = outf * mul[..., None]
    o = np.clip(outf, 0, 255).astype(np.uint8)
    # light unsharp on the folds (ESRGAN leaves them plasticky-soft)
    o = np.asarray(Image.fromarray(o).filter(ImageFilter.UnsharpMask(radius=2.5, percent=35, threshold=2)))
    Image.fromarray(o).save(os.path.join(OUT, name + ".png"))
    return o
if __name__ == "__main__":
    for n in (sys.argv[1:] or SHEETS):
        build(n); print("built", n, flush=True)
