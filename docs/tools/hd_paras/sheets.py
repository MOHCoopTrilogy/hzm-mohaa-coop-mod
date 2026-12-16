"""before/after sheets from two shot runs: one row per model, columns = before/after at the given yaw/distance.
Brightened (gamma 0.6) for reading on a monitor - t1l1 is a night map; the raw stills sit next to them."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageOps
S = r"H:\hzm_work\paras\shots"; O = r"H:\hzm_work\paras\sheets"; os.makedirs(O, exist_ok=True)
F = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 22)
def br(im):
    lut = [min(255, int(255 * (i / 255.0) ** 0.6)) for i in range(256)]
    return im.point(lut * 3)
def sheet(b, a, views, name, crop=None):
    rows = []
    for tag, yaw, d in views:
        ims = []
        for run in (b, a):
            p = os.path.join(S, run, "paras_%s_%s_%s.jpg" % (tag, yaw, d))
            im = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (1152, 648))
            if crop: im = im.crop(crop)
            im = br(im); dr = ImageDraw.Draw(im)
            dr.text((10, 8), "%s  %s  yaw %s  %su" % ("BEFORE" if run == b else "AFTER", tag, yaw, d), font=F, fill=(255, 255, 0))
            ims.append(im)
        rows.append(ims)
    W, H = rows[0][0].size
    sh = Image.new("RGB", (W * 2 + 6, H * len(rows) + 6 * (len(rows) - 1)), (255, 0, 255))
    for r, ims in enumerate(rows):
        for c, im in enumerate(ims): sh.paste(im, (c * (W + 6), r * (H + 6)))
    sh.save(os.path.join(O, name), quality=90); print(os.path.join(O, name), sh.size)
if __name__ == "__main__":
    b, a, suf = sys.argv[1], sys.argv[2], sys.argv[3]
    sheet(b, a, [("usair", 90, 60), ("usair", 90, 150), ("usc47", 90, 60), ("usc47", 90, 150)], "us_%s.jpg" % suf, (288, 0, 864, 648))
    sheet(b, a, [("ukpara", 90, 60), ("ukpara", 270, 60), ("ukpara", 90, 150), ("ukpara", 180, 150)], "ukpara_%s.jpg" % suf, (288, 0, 864, 648))
    sheet(b, a, [("ukcapt", 90, 60), ("ukcapt", 270, 60), ("ukcapt", 270, 150), ("ukcapt", 180, 150)], "ukcapt_%s.jpg" % suf, (288, 0, 864, 648))
