"""Hand-drawn WWII insignia, our own vector art rendered with PIL (4x supersampled). Each make_* returns an RGBA
image, upright (top = toward the shoulder). Sizes are free; the compositor scales them to the stock footprint."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SS = 4
GOLD = (233, 182, 40); BLACK = (22, 22, 22); WHITE = (238, 236, 228); RED = (190, 30, 34); YEL = (240, 196, 30)
MAROON = (112, 30, 42); LBLUE = (140, 196, 230); KHAKI = (150, 130, 96)
FB = r"C:\Windows\Fonts\arialbd.ttf"

def bez(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; a = (1 - t) ** 3; b = 3 * (1 - t) ** 2 * t; c = 3 * (1 - t) * t * t; d = t ** 3
        out.append((a*p0[0]+b*p1[0]+c*p2[0]+d*p3[0], a*p0[1]+b*p1[1]+c*p2[1]+d*p3[1]))
    return out

def path(segs):
    """segs: list of bezier control tuples (p0,p1,p2,p3) or line points"""
    pts = []
    for s in segs:
        pts += bez(*s) if len(s) == 4 else list(s)
    return pts

def S(pts, w, h, ox=0, oy=0):
    return [((ox + x * w) * SS, (oy + y * h) * SS) for x, y in pts]

def arc_text(img, text, cx, cy, r, a0, a1, font, fill, track=0.06):
    """text centred on an arc around (cx, cy) at radius r (to the letters' vertical centre), upright outward; letters
    placed by their real advance widths; the span (a0..a1) only caps the size (the text is shrunk to fit)"""
    adv = [font.getlength(ch) for ch in text]
    sz = font.size
    tot = sum(adv) * (1 + track)
    span = math.radians(a1 - a0) * r
    if tot > span:
        font = ImageFont.truetype(font.path, max(4, int(sz * span / tot)))
        adv = [font.getlength(ch) for ch in text]; tot = sum(adv) * (1 + track)
    asc, desc = font.getmetrics()
    pos = -tot / 2
    for ch, a_ in zip(text, adv):
        mid = pos + a_ * (1 + track) / 2; pos += a_ * (1 + track)
        a = mid / r
        x = cx + r * math.sin(a); y = cy - r * math.cos(a)
        g = Image.new("RGBA", (int(a_) + 8, asc + desc + 8), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((4, 4), ch, font=font, fill=fill)
        # crop to the cap height band so the glyph centre is the letter centre
        bb = font.getbbox("H"); cyc = 4 + (bb[1] + bb[3]) / 2
        g = g.crop((0, int(cyc - (asc + desc) / 2), g.width, int(cyc + (asc + desc) / 2)))
        g = g.rotate(-math.degrees(a), resample=Image.BICUBIC, expand=True)
        img.alpha_composite(g, (int(round(x - g.width / 2)), int(round(y - g.height / 2))))

def fin(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)

# ------------------------------------------------------------------ US 101st Airborne
def shield_pts():
    return path([((0.04, 0.0), (0.96, 0.0)), ((0.96, 0.0), (0.97, 0.45), (0.92, 0.78), (0.5, 1.0)),
                 ((0.5, 1.0), (0.08, 0.78), (0.03, 0.45), (0.04, 0.0))])

def make_101st(w=400, tab=True):
    """Screaming Eagle SSI with the AIRBORNE tab above: black shield, white eagle head facing the viewer's left,
    golden-yellow beak open, red tongue; black tab, golden-yellow letters"""
    th = int(w * 0.32) if tab else 0
    gap = int(w * 0.03) if tab else 0
    sh = int(w * 1.12)
    H = th + gap + sh
    im = Image.new("RGBA", (w * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if tab:
        # arched tab: two concentric arcs, letters on the mid radius
        R, band = w * 1.6, w * 0.20
        hw = math.asin(0.5 / (R / w + band / w / 2)) * 0.995
        cyc = R + band / 2 + w * 0.012
        o = [(w / 2 + (R + band / 2) * math.sin(t), cyc - (R + band / 2) * math.cos(t)) for t in [-hw + 2 * hw * i / 80 for i in range(81)]]
        hi = math.asin(0.5 / (R / w - band / w / 2)) * 0.995
        inn = [(w / 2 + (R - band / 2) * math.sin(t), cyc - (R - band / 2) * math.cos(t)) for t in [hi - 2 * hi * i / 80 for i in range(81)]]
        poly = [(x * SS, y * SS) for x, y in o + inn]
        d.polygon(poly, fill=BLACK)
        d.line(poly + poly[:1], fill=(60, 60, 58), width=int(w * 0.016 * SS))
        f = ImageFont.truetype(FB, int(band * 0.66 * SS))
        arc_text(im, "AIRBORNE", w / 2 * SS, cyc * SS, R * SS, -13, 13, f, GOLD, track=0.10)
    oy = th + gap
    sp = shield_pts()
    d.polygon(S(sp, w, sh, 0, oy), fill=BLACK)
    # eagle head (shield-local coords)
    head = path([((0.74, 0.93), (0.80, 0.75), (0.86, 0.55), (0.80, 0.36)),
                 ((0.80, 0.36), (0.75, 0.20), (0.62, 0.10), (0.47, 0.11)),
                 ((0.47, 0.11), (0.38, 0.12), (0.31, 0.17), (0.27, 0.24)),
                 ((0.27, 0.24), (0.30, 0.33), (0.30, 0.42), (0.33, 0.50)),
                 ((0.33, 0.50), (0.40, 0.58), (0.44, 0.70), (0.42, 0.86)),
                 ((0.42, 0.86), (0.55, 0.92), (0.66, 0.95), (0.74, 0.93))])
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d0 = d; d = ImageDraw.Draw(lay)
    d.polygon(S(head, w, sh, 0, oy), fill=WHITE)
    # upper mandible: hooked, open
    upper = path([((0.33, 0.20), (0.22, 0.17), (0.11, 0.22), (0.07, 0.33)),
                  ((0.07, 0.33), (0.06, 0.38), (0.08, 0.42), (0.11, 0.44)),
                  ((0.11, 0.44), (0.12, 0.37), (0.20, 0.33), (0.31, 0.35))])
    lower = path([((0.31, 0.43), (0.24, 0.44), (0.17, 0.47), (0.13, 0.52)),
                  ((0.13, 0.52), (0.20, 0.55), (0.28, 0.53), (0.34, 0.50))])
    tongue = path([((0.30, 0.36), (0.24, 0.37), (0.17, 0.40), (0.14, 0.45)),
                   ((0.14, 0.45), (0.20, 0.45), (0.26, 0.43), (0.31, 0.43))])
    d.polygon(S(tongue, w, sh, 0, oy), fill=RED)
    d.polygon(S(upper, w, sh, 0, oy), fill=YEL)
    d.polygon(S(lower, w, sh, 0, oy), fill=YEL)
    ol = int(w * 0.012 * SS)
    for p in (upper, lower):
        d.line(S(p + p[:1], w, sh, 0, oy), fill=BLACK, width=ol)
    # eye + brow
    ex, ey, er = 0.40, 0.25, 0.035
    d.ellipse([((ex - er) * w) * SS, (oy + (ey - er * 0.8) * sh) * SS, ((ex + er) * w) * SS, (oy + (ey + er * 0.8) * sh) * SS], fill=BLACK)
    d.line(S(path([((0.31, 0.19), (0.37, 0.16), (0.45, 0.17), (0.50, 0.21))]), w, sh, 0, oy), fill=BLACK, width=int(w * 0.022 * SS))
    # feather lines on the neck and crown
    for seg in [((0.52, 0.42), (0.60, 0.48), (0.64, 0.58), (0.62, 0.70)), ((0.62, 0.30), (0.70, 0.38), (0.74, 0.50), (0.72, 0.62)),
                ((0.50, 0.62), (0.56, 0.68), (0.58, 0.76), (0.56, 0.86)), ((0.56, 0.18), (0.63, 0.22), (0.68, 0.28), (0.70, 0.36))]:
        d.line(S(bez(*seg), w, sh, 0, oy), fill=(150, 150, 146), width=int(w * 0.010 * SS))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon(S(shield_pts(), w, sh, 0, oy), fill=255)
    lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", im.size, 0), m))
    im.alpha_composite(lay); d = d0
    # merrowed edge
    d.line(S(sp + sp[:1], w, sh, 0, oy), fill=(58, 58, 56), width=int(w * 0.022 * SS))
    return fin(im)

# ------------------------------------------------------------------ British airborne
def make_pegasus(w=300):
    """Airborne Forces flash: maroon square, light-blue Bellerophon astride the winged Pegasus, flying to the viewer's right"""
    im = Image.new("RGBA", (w * SS, w * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w * SS - 1, w * SS - 1], fill=MAROON)
    L = lambda pts, wd: d.line(S(pts, w, w), fill=LBLUE, width=int(w * wd * SS), joint="curve")
    def cap(p, r):
        d.ellipse([(p[0] - r) * w * SS, (p[1] - r) * w * SS, (p[0] + r) * w * SS, (p[1] + r) * w * SS], fill=LBLUE)
    # wing first (behind the rider): leading edge sweeping up and back, scalloped primaries
    wing = path([((0.50, 0.52), (0.44, 0.34), (0.36, 0.18), (0.18, 0.08)),
                 ((0.18, 0.08), (0.22, 0.14), (0.20, 0.16), (0.14, 0.17)),
                 ((0.14, 0.17), (0.20, 0.22), (0.18, 0.25), (0.12, 0.27)),
                 ((0.12, 0.27), (0.20, 0.31), (0.19, 0.34), (0.14, 0.37)),
                 ((0.14, 0.37), (0.24, 0.40), (0.30, 0.46), (0.36, 0.54))])
    d.polygon(S(wing, w, w), fill=LBLUE)
    for seg in [((0.40, 0.48), (0.32, 0.40), (0.24, 0.31), (0.19, 0.28)), ((0.44, 0.44), (0.36, 0.33), (0.27, 0.22), (0.21, 0.17))]:
        d.line(S(bez(*seg), w, w), fill=MAROON, width=int(w * 0.014 * SS))
    # body (tilted, front up)
    body = [(0.50 + 0.23 * math.cos(t) * math.cos(-0.30) - 0.105 * math.sin(t) * math.sin(-0.30),
             0.60 + 0.23 * math.cos(t) * math.sin(-0.30) + 0.105 * math.sin(t) * math.cos(-0.30)) for t in [i * math.pi / 30 for i in range(60)]]
    d.polygon(S(body, w, w), fill=LBLUE)
    # neck and head, muzzle down-right
    neck = [(0.60, 0.50), (0.69, 0.38), (0.76, 0.28), (0.83, 0.27), (0.86, 0.34), (0.80, 0.43), (0.74, 0.58)]
    d.polygon(S(neck, w, w), fill=LBLUE)
    head = [(0.77, 0.27), (0.79, 0.19), (0.82, 0.24), (0.88, 0.26), (0.95, 0.33), (0.94, 0.38), (0.88, 0.37), (0.81, 0.35)]
    d.polygon(S(head, w, w), fill=LBLUE)
    # forelegs folded forward, hind legs stretched back, tail
    L([(0.64, 0.62), (0.75, 0.66), (0.72, 0.78)], 0.052); cap((0.72, 0.78), 0.028)
    L([(0.66, 0.58), (0.79, 0.58), (0.80, 0.69)], 0.048); cap((0.80, 0.69), 0.026)
    L([(0.36, 0.68), (0.26, 0.76), (0.14, 0.80)], 0.054); cap((0.14, 0.80), 0.026)
    L([(0.38, 0.70), (0.32, 0.80), (0.22, 0.88)], 0.050); cap((0.22, 0.88), 0.026)
    L(bez((0.31, 0.62), (0.22, 0.58), (0.16, 0.64), (0.08, 0.62)), 0.040)
    # Bellerophon: seated, leaning forward, spear held forward and up
    L([(0.55, 0.52), (0.58, 0.40)], 0.050)
    cap((0.595, 0.335), 0.034)
    L([(0.56, 0.52), (0.62, 0.60), (0.61, 0.68)], 0.034)
    L([(0.58, 0.42), (0.64, 0.36)], 0.026)
    L([(0.52, 0.57), (0.76, 0.05)], 0.022)
    d.rectangle([0, 0, w * SS - 1, w * SS - 1], outline=(70, 18, 26), width=int(w * 0.03 * SS))
    return fin(im)

def make_strip(text, w=400, h=90, bg=MAROON, fg=LBLUE):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=int(h * 0.15 * SS), fill=bg, outline=tuple(int(c * 0.6) for c in bg), width=int(h * 0.06 * SS))
    f = ImageFont.truetype(FB, int(h * 0.62 * SS))
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((w * SS - (bb[2] - bb[0])) / 2 - bb[0], (h * SS - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f, fill=fg)
    return fin(im)

def make_title(text, w=500, bg=MAROON, fg=LBLUE):
    """curved shoulder title (arched up), letters along the arc"""
    h = int(w * 0.44)
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = w / 2, w * 1.0
    r0, r1 = w * 0.70, w * 0.92
    a = 32
    outer = [(cx + r1 * math.sin(math.radians(t)), cy - r1 * math.cos(math.radians(t))) for t in [x / 2.0 for x in range(-2 * a, 2 * a + 1)]]
    inner = [(cx + r0 * math.sin(math.radians(t)), cy - r0 * math.cos(math.radians(t))) for t in [x / 2.0 for x in range(2 * a, -2 * a - 1, -1)]]
    oy = -(cy - r1) + 4
    poly = [((x) * SS, (y + oy) * SS) for x, y in outer + inner]
    d.polygon(poly, fill=bg); d.line(poly + poly[:1], fill=tuple(int(c * 0.6) for c in bg), width=int(w * 0.012 * SS))
    f = ImageFont.truetype(FB, int((r1 - r0) * 0.62 * SS))
    arc_text(im, text, cx * SS, (cy + oy) * SS, ((r0 + r1) / 2 - (r1 - r0) * 0.02) * SS, -a + 3, a - 3, f, fg)
    return fin(im)

def make_wings(w=400):
    """parachute qualification wings: white canopy and shroud lines, light-blue wings, on a khaki backing"""
    h = int(w * 0.42)
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=int(h * 0.45 * SS), fill=(118, 104, 78, 120))
    for sgn in (-1, 1):
        wp = path([((0.5 + sgn * 0.08, 0.55), (0.5 + sgn * 0.20, 0.32), (0.5 + sgn * 0.36, 0.30), (0.5 + sgn * 0.47, 0.42)),
                   ((0.5 + sgn * 0.47, 0.42), (0.5 + sgn * 0.38, 0.52), (0.5 + sgn * 0.30, 0.56), (0.5 + sgn * 0.24, 0.60)),
                   ((0.5 + sgn * 0.24, 0.60), (0.5 + sgn * 0.18, 0.66), (0.5 + sgn * 0.12, 0.72), (0.5 + sgn * 0.08, 0.72))])
        d.polygon(S(wp, w, h), fill=LBLUE)
        for k in range(3):
            x0 = 0.5 + sgn * (0.20 + 0.08 * k)
            d.line(S([(x0, 0.40 + 0.03 * k), (x0 - sgn * 0.05, 0.60)], w, h), fill=(96, 140, 170), width=int(w * 0.008 * SS))
    canopy = path([((0.40, 0.42), (0.40, 0.10), (0.60, 0.10), (0.60, 0.42))]) + [(0.57, 0.40), (0.53, 0.43), (0.50, 0.40), (0.47, 0.43), (0.43, 0.40)]
    d.polygon(S(canopy, w, h), fill=WHITE)
    for x in (0.41, 0.47, 0.53, 0.59):
        d.line(S([(x, 0.42), (0.50, 0.78)], w, h), fill=WHITE, width=int(w * 0.008 * SS))
    d.ellipse(S([(0.47, 0.74), (0.53, 0.86)], w, h)[0] + S([(0.47, 0.74), (0.53, 0.86)], w, h)[1], fill=WHITE)
    return fin(im)

if __name__ == "__main__":
    out = r"H:\hzm_work\paras\art"
    a = make_101st(400); a.save(out + r"\us101.png")
    make_pegasus(300).save(out + r"\pegasus.png")
    make_strip("AIRBORNE").save(out + r"\uk_airborne.png")
    make_title("PARACHUTE REGIMENT").save(out + r"\uk_title.png")
    make_wings().save(out + r"\uk_wings.png")
    ims = [Image.open(out + "\\" + n) for n in ("us101.png", "pegasus.png", "uk_airborne.png", "uk_title.png", "uk_wings.png")]
    sh = Image.new("RGBA", (sum(i.width for i in ims) + 60, max(i.height for i in ims)), (150, 130, 96, 255)); x = 0
    for i in ims: sh.alpha_composite(i, (x, 0)); x += i.width + 15
    sh.save(out + r"\sheet.png")
