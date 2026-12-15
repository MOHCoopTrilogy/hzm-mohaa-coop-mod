"""SUPERSEDED 2026-12-15: mkwaco.py now paints the Waco (wc_out, wc_wing, wc_band); kept for history only.
t1l1 Waco: the invasion stripes on the stock CG-4A skin are a dim lilac, nearly invisible in the dark; the photos
(NARA / NWWII GPA gallery, REFERENCES.md) show bold white bands. This copies the mod's own Sc_V_CG4Aout and turns the
stripe pixels white, for the coop_gl_waco_* models only (shader coop_wc_out). Run: python mkwacotex.py <maintt dir> <out jpg>"""
import sys, zipfile, io, numpy as np
from PIL import Image, ImageFilter
src = sys.argv[1].rstrip('\\/') + '/zzzzzz_co-op_hzm_mod_assets_tex.pk3'
im = np.asarray(Image.open(io.BytesIO(zipfile.ZipFile(src).read('textures/models/vehicles/CG4Aglider/Sc_V_CG4Aout.tga'))).convert('RGB')).astype(float)
r, g, b = im[..., 0], im[..., 1], im[..., 2]; L = (r + g + b) / 3
m = ((b > r + 8) & (L > 35)).astype(np.uint8) * 255
m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
shade = np.clip(L / max(1.0, np.percentile(L[m[..., 0] > 0.5], 70)), 0.55, 1.0)[..., None]
white = np.array([206, 204, 196.0]) * shade
out = im * (1 - m) + white * m
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2], quality=92)
print('stripe px', float((m > 0.5).mean()))
