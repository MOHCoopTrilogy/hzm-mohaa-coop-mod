"""gen_bundle.py <out dir> - t1l1 equipment bundles under coloured canopies (plane/fall item 7, 2026-12-15).

Reference: the US Type A-5 aerial delivery container - a padded canvas roll about 5 ft long carrying extra weapons, ammunition,
rations, medical supplies and radios, closed by three web straps with quick-release buckles, an A-1 identification lamp at the
top end that lit as the canopy opened. Cargo canopies came in five colours (red, green, yellow, blue, natural); red is attested
for ammunition, green for rations (collector and unit-load listings) - the rest are not tied to a load here, only coloured.

Units: game units, ~1.9 cm each. Container: 76 long, 10.5 radius (about 145 x 40 cm).

Output (under <out dir>):
  models/coop_t1l1/bundle_hang.tik/.skd/.skc   upright (top up, origin at the top: the canopy's lines meet there)
  models/coop_t1l1/bundle_lie.tik/.skd/.skc    lying on the ground, origin on the ground
  models/coop_t1l1/bundle_chute_<c>.tik        the coop_para_canopy mesh, its canopy tinted (no new geometry)
  textures/coop_t1l1/bundle_*.jpg, scripts/coop_t1l1_bundle.shader
"""
import math, os, sys
import numpy as np
from PIL import Image

sys.path.insert(0, r"C:\mohaa-coop-dev\docs\proposals\c96_model_2026-10-18\tools")
import skx as X  # noqa: E402

OUT = sys.argv[1]
MD, TD, SD = (os.path.join(OUT, d) for d in ("models/coop_t1l1", "textures/coop_t1l1", "scripts"))
for d in (MD, TD, SD):
    os.makedirs(d, exist_ok=True)
rng = np.random.default_rng(11)
SH = []
COLS = {"red": (0.86, 0.20, 0.15), "green": (0.42, 0.62, 0.30), "yellow": (0.95, 0.82, 0.28), "blue": (0.30, 0.40, 0.72),
        "natural": (1.0, 0.97, 0.88)}


def noise(w, h, scale, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // scale + 2, w // scale + 2))
    return np.asarray(Image.fromarray(np.uint8(a * 255)).resize((w, h), Image.BICUBIC), float) / 255.0


def canvas(W=512, H=1024):
    """u round, v along. US olive drab duck, quilted padding seams every ~8 u along, a lacing seam down one side"""
    base = np.array([124, 116, 80], float)   # [drape QA] faded OD duck (was 84 80 56: a black tube at night)
    y, x = np.mgrid[0:H, 0:W]
    a = base + ((np.sin(x * 1.7) * np.sin(y * 1.7)) * 4 + rng.normal(0, 3, (H, W)) + (noise(W, H, 40, 1) - 0.5) * 20)[..., None]
    q = np.abs(((y / H) * 9.5) % 1.0 - 0.5)                      # padding quilt lines round the roll
    a -= (np.exp(-((0.5 - q) / 0.03) ** 2) * 26)[..., None]
    a += (np.exp(-(q / 0.22) ** 2) * 8)[..., None]               # the padding bulges between them
    s = np.abs(x - W * 0.25)
    a -= (np.exp(-(s / 4.0) ** 2) * 20)[..., None]
    a[(s > 6) & (s < 9) & ((y // 14) % 2 == 0)] = [40, 38, 28]   # the lacing
    m = np.clip((noise(W, H, 64, 3) - 0.5) * 2.2, 0, 1) * np.exp(-((x - W * 0.75) / (W * 0.2)) ** 2)
    a = a * (1 - m[..., None] * 0.4) + np.array([56, 46, 32]) * (m[..., None] * 0.4)
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def webbing(W=256, H=64):
    y, x = np.mgrid[0:H, 0:W]
    a = np.array([168, 156, 112], float) + ((np.sin(y * 1.6) * 7) + rng.normal(0, 4, (H, W)))[..., None]   # [drape QA] khaki web, reads against the OD
    a[(y < 4) | (y > H - 5)] -= 22
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def metal(W=64, H=64):
    a = np.array([70, 70, 64], float) + rng.normal(0, 7, (H, W, 1))
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def end_cap(S=256):
    y, x = np.mgrid[0:S, 0:S]
    r = np.hypot(x - S / 2, y - S / 2) / (S / 2)
    a = np.array([116, 108, 74], float) + ((np.sin(np.arctan2(y - S / 2, x - S / 2) * 18) * 6 * r) + rng.normal(0, 4, (S, S)))[..., None]
    a -= (np.exp(-((r - 0.92) / 0.04) ** 2) * 30)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def tex(name, im):
    im.save(os.path.join(TD, name + ".jpg"), quality=92, subsampling=0)
    SH.append("textures/coop_t1l1/%s\n{\n\t{\n\t\tmap textures/coop_t1l1/%s.jpg\n\t\trgbGen lightingSpherical\n\t}\n}" % (name, name))


tex("bundle_canvas", canvas())
tex("bundle_web", webbing())
tex("bundle_metal", metal())
tex("bundle_end", end_cap())
# the A-1 lamp lens (fullbright, a solid colour texture) and the dyed canopy cloth: our own drawn gores, not the retail texture.
# [plane1 2026-12-15] multi-stage shaders with rgbGen const rendered every canopy flat cyan under gl2: single stage only.
def cloth(col, W=256, H=256):
    """dyed rayon/nylon at night: colour mixed 35 % toward grey, gore panels each shaded a little differently, the seams,
    soft folds running along the gores and a billow (lighter crown, darker skirt)"""
    y, x = np.mgrid[0:H, 0:W]
    c = np.array(col, float)
    g = c.mean()
    m = 0.58 if c[2] > c[0] + 0.3 else 0.35          # blue read loudest at night: further toward grey
    k = (c * (1 - m) + g * m) * 235.0
    gw = W // 4
    gore = (x // gw) % 4
    panel = np.array([1.0, 0.93, 0.97, 0.90])[gore]
    u = (x % gw) / gw                                             # across one gore
    cross = 1.0 - 0.10 * (2 * u - 1) ** 2                         # each gore bellies out between its seams
    folds = 1.0 + 0.07 * np.sin(u * math.pi * 3 + noise(W, H, 64, 9) * 4) * (0.5 + 0.5 * noise(W, H, 48, 8))
    billow = 1.05 - 0.22 * (y / H) ** 1.5                         # v runs crown -> skirt
    weave = 1.0 + 0.04 * (noise(W, H, 4, 6) - 0.5)
    shade = panel * cross * folds * billow * weave
    seam = np.exp(-(((x % gw) - 1.5) / 1.4) ** 2) * 0.30 + np.exp(-(((y % (H // 3)) - 1) / 1.4) ** 2) * 0.16
    a = k[None, None, :] * np.clip(shade - seam, 0.25, 1.15)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


for c, v in COLS.items():
    k = tuple(int(255 * min(1.0, 0.35 + 0.65 * t)) for t in v)
    Image.new("RGB", (16, 16), k).save(os.path.join(TD, "bundle_lamp_%s.jpg" % c), quality=95)
    SH.append("textures/coop_t1l1/bundle_lamp_%s\n{\n\tsurfaceparm nolightmap\n\t{\n\t\tmap textures/coop_t1l1/bundle_lamp_%s.jpg\n"
              "\t\trgbGen identity\n\t}\n}" % (c, c))
    cloth(v).save(os.path.join(TD, "bundle_cloth_%s.jpg" % c), quality=92)
    SH.append("coop_bundle_chute_%s\n{\n\tcull none\n\t{\n\t\tmap textures/coop_t1l1/bundle_cloth_%s.jpg\n"
              "\t\trgbGen lightingSpherical\n\t}\n}" % (c, c))


def corner(p, n, uv):
    return (0, tuple(map(float, p)), tuple(map(float, n / (np.linalg.norm(n) + 1e-9))), (float(uv[0]), float(uv[1])))


def tri(a, b, c):
    return [a, c, b]


def grid_mesh(P, UV):
    nv, nu = P.shape[:2]
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    dv = np.zeros_like(P)
    dv[1:-1] = P[2:] - P[:-2]
    dv[0] = P[1] - P[0]
    dv[-1] = P[-1] - P[-2]
    N = np.cross(dv, du)
    out = []
    for v in range(nv - 1):
        for u in range(nu):
            u1 = (u + 1) % nu
            w = 1.0 if u1 == 0 else 0.0
            a = corner(P[v, u], N[v, u], UV[v][u])
            b = corner(P[v, u1], N[v, u1], (UV[v][u1][0] + w, UV[v][u1][1]))
            c = corner(P[v + 1, u1], N[v + 1, u1], (UV[v + 1][u1][0] + w, UV[v + 1][u1][1]))
            d = corner(P[v + 1, u], N[v + 1, u], UV[v + 1][u])
            out.append(tri(a, b, c))
            out.append(tri(a, c, d))
    return out


def box(c, e):
    c, e = np.array(c, float), np.array(e, float)
    out = []
    for ax in range(3):
        for sgn in (-1, 1):
            n = np.zeros(3)
            n[ax] = sgn
            ua, va = [a for a in range(3) if a != ax]
            def p(su, sv):
                q = c.copy()
                q[ax] += sgn * e[ax]
                q[ua] += su * e[ua]
                q[va] += sv * e[va]
                return q
            q = [p(-1, -1), p(1, -1), p(1, 1), p(-1, 1)]
            if np.dot(np.cross(q[1] - q[0], q[3] - q[0]), n) < 0:
                q = q[::-1]
            cs = [corner(q[k], n, uv) for k, uv in enumerate([(0, 1), (1, 1), (1, 0), (0, 0)])]
            out += [tri(cs[0], cs[1], cs[2]), tri(cs[0], cs[2], cs[3])]
    return out


L, R, SEG, ST = 76.0, 10.5, 20, 26
STRAPS = (0.16, 0.5, 0.84)


def radius(t, j):
    """padded roll: rounded ends, slight lumps, pinched under each strap"""
    end = min(t, 1 - t) * L
    r = R * math.sqrt(max(0.0, 1 - max(0.0, 1 - end / 4.0) ** 2)) if end < 4.0 else R
    for s in STRAPS:
        r -= 0.9 * math.exp(-((t - s) * L / 1.6) ** 2)
    return max(r * (1 + 0.035 * math.sin(j * 1.7 + t * 9)), 0.6)


def build():
    """local frame: x along the roll (x = 0 bottom, L top), y/z across"""
    P, UV = [], []
    for i in range(ST + 1):
        t = i / ST
        t = 0.5 - 0.5 * math.cos(math.pi * t)          # denser rings at the ends
        row, uvr = [], []
        for j in range(SEG):
            a = 2 * math.pi * j / SEG
            r = radius(t, j)
            row.append([t * L, r * math.cos(a), r * math.sin(a)])
            uvr.append((j / SEG, t))
        P.append(row)
        UV.append(uvr)
    parts = {"bundle_canvas": grid_mesh(np.array(P), UV), "bundle_web": [], "bundle_metal": [], "bundle_end": []}
    for s in STRAPS:     # the straps: a band a little proud of the canvas, 2.6 wide
        Q, U = [], []
        for k, dx in enumerate((-1.3, 1.3)):
            Q.append([[s * L + dx, (R - 0.5) * math.cos(2 * math.pi * j / SEG), (R - 0.5) * math.sin(2 * math.pi * j / SEG)] for j in range(SEG)])
            U.append([(j / SEG * 4, k) for j in range(SEG)])
        parts["bundle_web"] += grid_mesh(np.array(Q), U)
        parts["bundle_metal"] += box((s * L, 0, R + 0.6), (1.6, 1.4, 0.7))      # the quick-release buckle
    # the top: a web bridle to a steel ring (the canopy's lines meet there) and the A-1 lamp beside it
    for dy in (-6, 6):
        parts["bundle_web"] += box((L + 2.2, dy * 0.6, 0), (2.4, 0.6, 1.2))
    parts["bundle_metal"] += box((L + 5.0, 0, 0), (0.6, 2.2, 2.2))
    parts["lamp"] = box((L - 6.0, 0, R + 1.6), (2.2, 1.8, 1.4))
    parts["bundle_metal"] += box((L - 6.0, 0, R + 0.4), (2.6, 2.2, 0.5))
    # the end caps: discs just inside the rounded ends
    for x0, sg in ((0.15, -1), (L - 0.15, 1)):
        n = np.array([sg, 0, 0.0])
        c0 = corner([x0, 0, 0], n, (0.5, 0.5))
        rr = 3.0
        for j in range(SEG):
            a0, a1 = 2 * math.pi * j / SEG, 2 * math.pi * (j + 1) / SEG
            p0 = corner([x0, rr * math.cos(a0), rr * math.sin(a0)], n, (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0)))
            p1 = corner([x0, rr * math.cos(a1), rr * math.sin(a1)], n, (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1)))
            parts["bundle_end"].append(tri(c0, p0, p1) if sg > 0 else tri(c0, p1, p0))
    return parts


def place(parts, pose):
    if pose == "hang":
        Rm = np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]])     # x -> z, the top up
        off = np.array([0, 0, -(L + 5.0)])
    else:
        a = math.radians(14)
        Rm = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        off = np.array([-L * 0.5 * math.cos(a), -L * 0.5 * math.sin(a), R - 0.8])
    out = {}
    for k, crs in parts.items():
        out[k] = [[(c[0], tuple(Rm @ np.array(c[1]) + off), tuple(Rm @ np.array(c[2])), c[3]) for c in t] for t in crs]
    return out


def write_model(nm, parts, lampcol):
    surfs, sl = [], []
    for k, (sh_, crs) in enumerate(parts.items()):
        if not crs:
            continue
        ss = X.split_surfaces("s%d_" % k, crs)
        surfs += ss
        shn = "bundle_lamp_" + lampcol if sh_ == "lamp" else sh_
        sl += ["\tsurface %s shader textures/coop_t1l1/%s" % (q[0], shn) for q in ss]
    Pv = np.array([v[3] for s_ in surfs for v in s_[2]])
    open(os.path.join(MD, nm + ".skd"), "wb").write(X.build_skd(nm, [("root", "worldbone")], surfs))
    open(os.path.join(MD, nm + ".skc"), "wb").write(X.build_skc(["root pos", "root rot"], [[(0, 0, 0, 0), (0, 0, 0, 1)]], 0.1,
                                                               (Pv.min(0) - 1).tolist(), (Pv.max(0) + 1).tolist(),
                                                               float(np.linalg.norm(Pv, axis=1).max()) + 1))
    open(os.path.join(MD, nm + ".tik"), "w", newline="\n").write(
        "TIKI\nsetup\n{\n\tscale 1.0\n\tpath models/coop_t1l1\n\tskelmodel %s.skd\n%s\n}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname effectentity\n"
        "\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n" % (nm, "\n".join(sl), nm))
    return Pv


B = build()
# one mesh per pose; the lamp colour differs per surface shader, so one .tik per colour sharing the pose's .skd/.skc
for pose in ("hang", "lie"):
    Pv = write_model("bundle_" + pose, place(B, pose), "red")
    print(pose, "bounds", np.round(Pv.min(0), 1), np.round(Pv.max(0), 1))
    base = open(os.path.join(MD, "bundle_%s.tik" % pose)).read()
    for c in COLS:
        open(os.path.join(MD, "bundle_%s_%s.tik" % (pose, c)), "w", newline="\n").write(
            base.replace("bundle_lamp_red", "bundle_lamp_" + c))
    os.remove(os.path.join(MD, "bundle_%s.tik" % pose))
for c in COLS:
    open(os.path.join(MD, "bundle_chute_%s.tik" % c), "w", newline="\n").write(
        "TIKI\n// HZM coop [t1l1 2026-12-15] a cargo canopy: the coop_para_canopy mesh with its cloth dyed %s (gen_bundle.py)\n"
        "setup\n{\n\tscale 0.52\n\tpath models/static/coop_para_canopy\n\tskelmodel coop_para_canopy.skd\n"
        "\tsurface parachutequarter shader coop_bundle_chute_%s\n\tsurface parachutestrap shader parachutestrap\n}\n\n"
        "animations\n{\n\tidle coop_para_canopy.skc\n}\n" % (c, c))


def drape():
    """the collapsed canopy on the ground: an irregular streamed-out sheet ~150 x 60 u, low folds, gores running along it
    (u across, v along), plus 8 suspension lines from its near end back to the container. Origin at the container end."""
    NU, NV = 22, 40
    LEN, WID = 120.0, 74.0
    P, UV = [], []
    r2 = np.random.default_rng(5)
    ph = r2.random(6) * 6.28
    for i in range(NV + 1):
        v = i / NV
        x = 18.0 + v * LEN
        # width: narrow at the skirt end by the lines, widest two thirds along, a rounded crown at the far end
        sm = min(1.0, v / 0.35); sm = sm * sm * (3 - 2 * sm)
        w = WID * (0.3 + 0.7 * sm) * (math.sqrt(max(0.05, 1 - ((v - 0.72) / 0.28) ** 2)) if v > 0.72 else 1.0)
        w *= 1.0 + 0.16 * math.sin(v * 13 + ph[5]) + 0.07 * math.sin(v * 29)   # a ragged, crumpled outline
        bend = 9.0 * math.sin(v * 3.1 + ph[0])                  # it lies a little crooked
        row, uvr = [], []
        for j in range(NU + 1):
            u = j / NU
            yy = (u - 0.5) * w + bend
            # folds: ridges along the gores, a few cross wrinkles, low at the edges (the cloth lies on the grass)
            edge = math.sin(math.pi * u)
            z = 0.6 + edge * (2.0 + 2.8 * abs(math.sin(u * 9 + ph[1] + 2 * math.sin(v * 4))) * (0.6 + 0.4 * math.sin(v * 7 + ph[2]))
                              + 1.6 * math.sin(v * 19 + u * 5 + ph[3]) + r2.normal(0, 0.6))
            yy += 3.0 * math.sin(v * 23 + u * 3)                 # the gores lie in crooked folds, not straight
            z += edge * 3.5 * math.exp(-((v - 0.6) / 0.12) ** 2) * (0.5 + 0.5 * math.sin(u * 7 + ph[4]))   # a trapped air pocket
            # [drape QA 2] a collapsed canopy is a HEAP, not a ribbon: a rumpled mound of cloth toward the apex (to ~22 u),
            # lumps in it, one gore still half-inflated along one side, the skirt scalloped by its lines
            cu = (u - 0.5) * 2
            mound = 19.0 * math.exp(-((v - 0.74) / 0.2) ** 2) * max(0.0, 1 - cu * cu) ** 0.8
            mound *= 0.75 + 0.25 * math.sin(u * 13 + v * 9 + ph[1]) * math.sin(v * 15 + ph[2]) + 0.2 * abs(math.sin(u * 21 + v * 11))
            gore = 11.0 * math.exp(-((u - 0.28) / 0.09) ** 2) * math.exp(-((v - 0.45) / 0.18) ** 2)     # the half-inflated gore
            fold = 6.0 * math.exp(-((u - 0.72) / 0.07) ** 2) * math.exp(-((v - 0.3) / 0.12) ** 2)       # a fold turned over
            z += mound + gore + fold
            if v < 0.12:                                       # the skirt: scalloped where each line pulls it
                yy *= 1.0 + 0.10 * math.sin(u * math.pi * 8) * (1 - v / 0.12)
                z += 1.5 * max(0.0, math.sin(u * math.pi * 8)) * (1 - v / 0.12)
            row.append([x, yy, max(z, 0.4)])
            uvr.append((u * 2.0, v))
        P.append(row)
        UV.append(uvr)
    P = np.array(P)
    out = []
    for i in range(NV):
        for j in range(NU):
            a, b, c, d = P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]
            n = np.cross(c - a, b - d)
            if n[2] < 0:
                n = -n
            cs = [corner(q, n, uv) for q, uv in ((a, UV[i][j]), (b, UV[i][j + 1]), (c, UV[i + 1][j + 1]), (d, UV[i + 1][j]))]
            out += [tri(cs[0], cs[1], cs[2]), tri(cs[0], cs[2], cs[3])]
    lines = []
    for k in range(8):                                          # the lines: skirt edge -> the container's top end
        q = np.array([P[0, int(round(k * NU / 7))][0], P[0, int(round(k * NU / 7))][1], 0.7])
        e = np.array([2.0, (k - 3.5) * 0.6, 1.0])
        # tangled: each line kinks through a crossing point a little off the straight run, and lifts over its neighbours
        m = (q + e) / 2 + np.array([r2.normal(0, 3), r2.normal(0, 6), 0.6 + abs(r2.normal(0, 1.5))])
        for a0, a1 in ((e, m), (m, q)):
            t = a1 - a0
            t /= np.linalg.norm(t)
            wv = np.cross(t, (0, 0, 1.0))
            wv *= 0.25 / np.linalg.norm(wv)
            qd = [a0 - wv, a0 + wv, a1 + wv, a1 - wv]
            cs = [corner(x, np.array([0, 0, 1.0]), (0.5, 0.5)) for x in qd]
            lines += [tri(cs[0], cs[1], cs[2]), tri(cs[0], cs[2], cs[3])]
    return {"drape": out, "bundle_web": lines}


D = drape()
for c in COLS:
    surfs, sl = [], []
    for k, (sh_, crs) in enumerate(D.items()):
        ss = X.split_surfaces("d%d_" % k, crs)
        surfs += ss
        shn = ("coop_bundle_drape_%s" % c) if sh_ == "drape" else "textures/coop_t1l1/" + sh_
        sl += ["\tsurface %s shader %s" % (q[0], shn) for q in ss]
    if c == "red":
        Pv = np.array([v[3] for s_ in surfs for v in s_[2]])
        open(os.path.join(MD, "bundle_drape.skd"), "wb").write(X.build_skd("bundle_drape", [("root", "worldbone")], surfs))
        open(os.path.join(MD, "bundle_drape.skc"), "wb").write(X.build_skc(["root pos", "root rot"], [[(0, 0, 0, 0), (0, 0, 0, 1)]], 0.1,
                                                                    (Pv.min(0) - 1).tolist(), (Pv.max(0) + 1).tolist(),
                                                                    float(np.linalg.norm(Pv, axis=1).max()) + 1))
        print("drape bounds", np.round(Pv.min(0), 1), np.round(Pv.max(0), 1))
    open(os.path.join(MD, "bundle_drape_%s.tik" % c), "w", newline="\n").write(
        "TIKI\n// HZM coop [t1l1 2026-12-15] the %s cargo canopy collapsed on the ground beside its container (gen_bundle.py)\n"
        "setup\n{\n\tscale 1.0\n\tpath models/coop_t1l1\n\tskelmodel bundle_drape.skd\n%s\n}\n\ninit\n{\n\tserver\n\t{\n"
        "\t\tclassname effectentity\n\t}\n}\n\nanimations\n{\n\tidle bundle_drape.skc\n}\n" % (c, "\n".join(sl)))
    # the drape: the same dyed cloth, a touch darker in the folds' shade, both faces (a fold can turn its back up)
    SH.append("coop_bundle_drape_%s\n{\n\tcull none\n\t{\n\t\tmap textures/coop_t1l1/bundle_cloth_%s.jpg\n"
              "\t\trgbGen lightingSpherical\n\t}\n}" % (c, c))
open(os.path.join(SD, "coop_t1l1_bundle.shader"), "w", newline="\n").write(
    "// generated by H:/hzm_work/t1l1dz/tools/gen_bundle.py (t1l1 equipment bundles, 2026-12-15)\n\n" + "\n\n".join(SH) + "\n")
print("ok")
