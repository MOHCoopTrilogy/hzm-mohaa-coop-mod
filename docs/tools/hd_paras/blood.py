"""Re-derive the coop gore variants of the three coats on the new sheets: the stain layer is the ratio of the shipped
blood variant to the base it was painted on (the closest of the candidate bases), applied multiplicatively."""
import sys, os, io, numpy as np, cv2
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
import discstock_vfs as V
from PIL import Image
v = V.VFS(); OUT = r"H:\hzm_work\paras\out"
COATS = {"air_coat": "textures/models/human/usmaps/airborne/air_coat", "air_pt_coat": "textures/models/human/usa_paratrooper/air_pt_coat",
         "uk_air_pt_coat": "textures/models/human/uk_paratrooper/uk_air_pt_coat"}
def load(e):
    return np.asarray(Image.open(io.BytesIO(v.read(e))).convert("RGB")).astype(np.float32)
res = {}
for nm, base in COATS.items():
    cands = [x for ext in ("dds", "jpg", "tga") for x in v.all(base + "." + ext)]
    new = np.asarray(Image.open(os.path.join(OUT, nm + ".png")).convert("RGB")).astype(np.float32)
    for i in (1, 2, 3):
        e = v.find(base + "_blood%d.jpg" % i) or v.find(base + "_blood%d.tga" % i)
        if not e: print("no", nm, i); continue
        bl = load(e); S = bl.shape[0]
        best = None
        for c in cands:
            r = cv2.resize(load(c), (S, S), interpolation=cv2.INTER_AREA)
            err = np.median(np.abs(r - bl))
            if best is None or err < best[0]: best = (err, c, r)
        err, c, ref = best
        refb = cv2.GaussianBlur(ref, (0, 0), 1.0); blb = cv2.GaussianBlur(bl, (0, 0), 1.0)
        # the variant may sit on a differently graded base (air_pt_coat_blood3): match the base's grade to the variant on
        # the unstained texels first (per-channel gain), so only the stain is left in the ratio
        for _ in range(2):
            dev0 = np.abs(blb - refb).max(2); calm = dev0 < np.percentile(dev0, 50)
            g = np.array([np.median(blb[..., c][calm] + 4) / np.median(refb[..., c][calm] + 4) for c in range(3)], np.float32)
            refb = refb * g; ref = ref * g
        ratio = (blb + 4) / (refb + 4)
        dev = np.abs(blb - refb).max(2)
        m = np.clip((dev - 16) / 30.0, 0, 1)
        m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
        ratio = 1 + (np.clip(ratio, 0.05, 1.0) - 1) * m      # a stain only darkens
        opaque = cv2.GaussianBlur(np.clip((dev - 26) / 34.0, 0, 1) * np.clip((bl[..., 0] / (bl[..., 1] + 1) - 1.1) / 0.4, 0, 1), (0, 0), 1.0)[..., None]
        red = np.clip((cv2.medianBlur(np.clip(bl,0,255).astype(np.uint8), 9).astype(np.float32)[..., 0] / (cv2.medianBlur(np.clip(bl,0,255).astype(np.uint8), 9).astype(np.float32)[..., 1] + 1) - 1.15) / 0.35, 0, 1)[..., None]
        opaque = np.maximum(opaque, m * red)
        newS = cv2.resize(new, (S, S), interpolation=cv2.INTER_AREA)
        blsm = cv2.medianBlur(np.clip(bl, 0, 255).astype(np.uint8), 9).astype(np.float32)   # drop base lines baked into the old stain
        o = np.clip((newS * ratio) * (1 - opaque) + blsm * opaque, 0, 255).astype(np.uint8)
        Image.fromarray(o).save(os.path.join(OUT, "%s_blood%d.png" % (nm, i)))
        print(nm, i, "ref", v.short(c[1]), c[2], "median err %.1f" % err, "stain px %.1f%%" % (100 * (m > 0.5).mean()))
