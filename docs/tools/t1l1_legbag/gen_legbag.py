"""gen_legbag.py <out dir> - the t1l1 leg bag (user 2026-12-15: "find your leg bag").

Reference (H:\\hzm_work\\t1l1dz\\REFERENCES.md): the British-pattern leg bag issued to the US airborne for Normandy - a long
canvas tube worn on the right leg, two webbing straps round the thigh and the shin, a quick-release pin to drop it, and a lowering
line (15-20 ft) that let it hang below the man once the canopy opened. Most tore away at the opening shock.

The film-can recipe (docs/proposals/attic_polish_2026-11-02/tools/gen_byodisc70.py): geometry written straight into .skd/.skc by
skx.py, the textures drawn here with PIL, one shader per texture. Shaders use rgbGen lightingSpherical (the stock model
lighting; lightingGrid washed it pale cream on m2l1 snow, bag1 stills 2026-12-15).

Units: game units, about 1.9 cm each (a man stands 92). Bag: 40 long, 14 wide, 10 deep, stuffed lumpy.

Output (under <out dir>):
  models/coop_t1l1/legbag_ground.tik / .skd / .skc   lying on the ground, the coiled line beside it; origin on the ground
  models/coop_t1l1/legbag_leg.tik / .skd / .skc      upright, the straps open towards -y (the leg side), origin at the top strap
  textures/coop_t1l1/legbag_*.jpg, scripts/coop_t1l1_legbag.shader
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, r"C:\mohaa-coop-dev\docs\proposals\c96_model_2026-10-18\tools")
import skx as X  # noqa: E402

OUT = sys.argv[1]
MD, TD, SD = (os.path.join(OUT, d) for d in ("models/coop_t1l1", "textures/coop_t1l1", "scripts"))
for d in (MD, TD, SD):
    os.makedirs(d, exist_ok=True)
rng = np.random.default_rng(7)


# ------------------------------------------------------------------ textures
def noise(w, h, scale, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // scale + 2, w // scale + 2))
    im = Image.fromarray(np.uint8(a * 255)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, float) / 255.0


def canvas(W=512, H=1024):
    """u round the tube, v along it. British khaki-green duck, a weave, a stitched seam down the back, wear and mud."""
    base = np.array([92, 88, 60], float)
    y, x = np.mgrid[0:H, 0:W]
    weave = (np.sin(x * 1.9) * np.sin(y * 1.9)) * 4 + rng.normal(0, 3.5, (H, W))
    mott = (noise(W, H, 48, 1) - 0.5) * 22 + (noise(W, H, 12, 2) - 0.5) * 8
    a = base[None, None, :] + (weave + mott)[..., None]
    # folds / creases across the stuffed tube: darker soft bands
    for k in range(9):
        v0 = rng.uniform(0.05, 0.95) * H
        a -= (np.exp(-((y - v0 - 30 * np.sin(x / W * 2 * math.pi + k)) / 10.0) ** 2) * rng.uniform(10, 22))[..., None]
    # the seam down the back (u = 0.5): a raised double row of stitches
    s = np.abs(x - W * 0.5)
    a -= (np.exp(-(s / 3.0) ** 2) * 18)[..., None]
    st = ((s > 5) & (s < 8) & ((y // 9) % 2 == 0))
    a[st] -= 25
    # mud and wet towards one end and the underside (u 0.75: the ground side when lying)
    m = noise(W, H, 64, 3)
    under = np.exp(-((x - W * 0.75) / (W * 0.18)) ** 2)
    mud = np.clip((m - 0.45) * 2.4, 0, 1) * (0.35 + 0.65 * under) * np.clip(y / H * 1.4, 0.2, 1)
    a = a * (1 - mud[..., None] * 0.45) + np.array([58, 48, 34]) * (mud[..., None] * 0.45)
    # a stencilled number on the front (u 0.0 / 1.0 side faces out when worn): faded white "D" for the stick
    im = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    return im


def webbing(W=256, H=64):
    """khaki webbing, the weave along the strap (u along, v across)"""
    y, x = np.mgrid[0:H, 0:W]
    a = np.array([128, 116, 80], float)[None, None, :] + (np.sin(y * 2.4) * 6 + np.sin(x * 0.9) * 3 + rng.normal(0, 4, (H, W)))[..., None]
    a -= (np.exp(-((y - 3) / 2.0) ** 2) + np.exp(-((y - H + 4) / 2.0) ** 2))[..., None] * 22   # edges
    a = a * (0.85 + 0.15 * noise(W, H, 32, 5))[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def metal(W=64, H=64):
    a = np.array([70, 68, 60], float)[None, None, :] + rng.normal(0, 6, (H, W))[..., None]
    y, x = np.mgrid[0:H, 0:W]
    a += (np.sin(x * 0.4) * 5)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def rope(W=256, H=32):
    """hemp lowering line: a 3-strand twist"""
    y, x = np.mgrid[0:H, 0:W]
    t = np.sin((x * 0.35 + y * 0.6))
    a = np.array([150, 128, 88], float)[None, None, :] + (t * 22 + rng.normal(0, 5, (H, W)))[..., None]
    a -= (np.abs(y - H / 2) / (H / 2) * 30)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def end_cap(S=256):
    """the gathered, tied end: radial folds"""
    y, x = np.mgrid[0:S, 0:S] - S / 2
    r = np.hypot(x, y) / (S / 2)
    th = np.arctan2(y, x)
    a = np.array([86, 82, 56], float)[None, None, :] + (np.sin(th * 14) * 14 * r + rng.normal(0, 4, (S, S)))[..., None]
    a -= (np.clip(1 - r, 0, 1) * 30)[..., None]
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


SH = []


def tex(name, im):
    pot = lambda n: 1 << (int(n) - 1).bit_length()  # noqa: E731
    im = im.resize((pot(im.size[0]), pot(im.size[1])), Image.LANCZOS)
    im.save(os.path.join(TD, name + ".jpg"), quality=92, subsampling=0)
    SH.append("textures/coop_t1l1/%s\n{\n\t{\n\t\tmap textures/coop_t1l1/%s.jpg\n\t\trgbGen lightingSpherical\n\t}\n}" % (name, name))


tex("legbag_canvas", canvas())
tex("legbag_web", webbing())
tex("legbag_metal", metal())
tex("legbag_rope", rope())
tex("legbag_end", end_cap())


# ------------------------------------------------------------------ geometry (local frame: x along the bag, y across, z up)
L, HW, HD = 40.0, 7.0, 5.0      # length, half width, half depth
SEG, ST = 20, 16                # ring segments, stations along
STRAPS = (0.12, 0.55)           # ankle and knee (the bag's top, +x, is at the hip)
LEG_R = 3.8                     # the leg the worn straps close round


def corner(p, n, uv):
    return (0, tuple(map(float, p)), tuple(map(float, n / (np.linalg.norm(n) + 1e-9))), (float(uv[0]), float(uv[1])))


def tri(a, b, c):
    """a b c counter-clockwise seen from outside -> file winding (skx: inward cross product)"""
    return [a, c, b]


def grid_mesh(P, UV, closed_u=True):
    """P (nv, nu, 3) positions; normals from the grid; quads (v,u)-(v,u+1)-(v+1,u+1)-(v+1,u) outward when u runs
    counter-clockwise about +x seen from +x and v runs +x"""
    nv, nu = P.shape[:2]
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    dv = np.zeros_like(P)
    dv[1:-1] = P[2:] - P[:-2]
    dv[0] = P[1] - P[0]
    dv[-1] = P[-1] - P[-2]
    N = np.cross(dv, du)
    out = []
    for v in range(nv - 1):
        for u in range(nu if closed_u else nu - 1):
            u1 = (u + 1) % nu
            uv = lambda vv, uu, wrap=False: (UV[vv][uu][0] + (1.0 if wrap else 0.0), UV[vv][uu][1])  # noqa: E731
            w = closed_u and u1 == 0
            a = corner(P[v, u], N[v, u], uv(v, u))
            b = corner(P[v, u1], N[v, u1], uv(v, u1, w))
            c = corner(P[v + 1, u1], N[v + 1, u1], uv(v + 1, u1, w))
            d = corner(P[v + 1, u], N[v + 1, u], uv(v + 1, u))
            out.append(tri(a, b, c))
            out.append(tri(a, c, d))
    return out


def bag_shape(flat):
    """the stuffed tube: rings along x. flat = 1: lying, the underside pressed flat on the ground"""
    P = np.zeros((ST + 1, SEG, 3))
    UV = [[None] * SEG for _ in range(ST + 1)]
    for i in range(ST + 1):
        t = i / ST
        x = (t - 0.5) * L
        # the profile: full in the middle, rounded and gathered at both ends, a little fatter at the bottom end (the load sits)
        e = min(t, 1 - t) / 0.12
        s = math.sqrt(max(0.0, 1 - (1 - min(e, 1.0)) ** 2)) * (0.92 + 0.08 * t)
        s = max(s, 0.55)
        lump = 1 + 0.06 * math.sin(t * 9.0) + 0.04 * math.sin(t * 23.0 + 1)
        for j in range(SEG):
            a = 2 * math.pi * j / SEG
            y = math.cos(a) * HW * s * lump
            z = math.sin(a) * HD * s * lump
            if flat and z < -HD * 0.55 * s:
                z = -HD * 0.55 * s + (z + HD * 0.55 * s) * 0.15
                y *= 1.06
            P[i, j] = (x, y, z)
            UV[i][j] = (j / SEG, t)
    return P, UV


def band(P, i0, i1, grow):
    """a strap round the bag between stations i0..i1 (fractional): the bag's rings, pushed out"""
    out = []
    rows = []
    for f in np.linspace(i0, i1, 3):
        k = int(f)
        w = f - k
        r = P[k] * (1 - w) + P[min(k + 1, ST)] * w
        c = np.array([r[:, 0].mean(), 0, 0])
        d = r - c
        d[:, 0] = 0
        rows.append(r + d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9) * grow)
    Q = np.array(rows)
    UV = [[(j / SEG * 4, v / 2.0) for j in range(SEG)] for v in range(3)]
    return grid_mesh(Q, UV)


def box(c, ex, ey, ez):
    """a small box (buckle / pin housing), axis aligned in the bag frame"""
    c = np.array(c, float)
    out = []
    for ax in range(3):
        for sgn in (-1, 1):
            n = np.zeros(3)
            n[ax] = sgn
            u_ax, v_ax = [a for a in range(3) if a != ax]
            e = np.array([ex, ey, ez])
            def p(su, sv):
                q = c.copy()
                q[ax] += sgn * e[ax]
                q[u_ax] += su * e[u_ax]
                q[v_ax] += sv * e[v_ax]
                return q
            q = [p(-1, -1), p(1, -1), p(1, 1), p(-1, 1)]
            if np.dot(np.cross(q[1] - q[0], q[3] - q[0]), n) < 0:
                q = q[::-1]
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
            cs = [corner(q[k], n, uv[k]) for k in range(4)]
            out.append(tri(cs[0], cs[1], cs[2]))
            out.append(tri(cs[0], cs[2], cs[3]))
    return out


def tube_along(pts, r, seg=8, uscale=1.0):
    """a rope along a polyline"""
    pts = [np.array(p, float) for p in pts]
    rows = []
    UV = []
    acc = 0.0
    for i, p in enumerate(pts):
        t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        t /= np.linalg.norm(t) + 1e-9
        a = np.cross(t, [0, 0, 1.0])
        if np.linalg.norm(a) < 1e-3:
            a = np.cross(t, [0, 1.0, 0])
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        if i:
            acc += np.linalg.norm(p - pts[i - 1])
        rows.append([p + r * (math.cos(2 * math.pi * j / seg) * a + math.sin(2 * math.pi * j / seg) * b) for j in range(seg)])
        UV.append([(j / seg, acc / 8.0 * uscale) for j in range(seg)])
    Q = np.array(rows)
    m = grid_mesh(Q, UV)
    # grid_mesh assumes u counter-clockwise about the run direction: (a, b, t) is right-handed, so it is
    return m


def spline(ctrl, n=10):
    """Catmull-Rom through the control points: a soft line, no kinks"""
    P = [np.array(c, float) for c in ctrl]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def coil(c, R, r, turns=2.6, seg=36, a0=0.0):
    """a line coiled flat on the ground: loops lying side by side, a little smaller each turn, flat on the grass"""
    pts = []
    for k in range(int(turns * seg) + 1):
        a = a0 + 2 * math.pi * k / seg
        rr = R - 1.05 * r * 2 * k / seg / 1.0 * 0.5
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + r))
    return tube_along(pts, r, 6), pts


def strap_loop(x, yc, ry, rz, w, seg=28):
    """a flat webbing ribbon round an ellipse in the y-z plane at x (centre y = yc), width w along x"""
    out = []
    pts = [np.array([x, yc + ry * math.cos(2 * math.pi * k / seg), rz * math.sin(2 * math.pi * k / seg)]) for k in range(seg + 1)]
    for k in range(seg):
        p0, p1 = pts[k], pts[k + 1]
        n0 = np.array([0, p0[1] - yc, p0[2]]); n1 = np.array([0, p1[1] - yc, p1[2]])
        q = [p0 - (w / 2, 0, 0), p1 - (w / 2, 0, 0), p1 + (w / 2, 0, 0), p0 + (w / 2, 0, 0)]
        nn = [n0, n1, n1, n0]
        uv = [(k / seg * 6, 1), ((k + 1) / seg * 6, 1), ((k + 1) / seg * 6, 0), (k / seg * 6, 0)]
        cs = [corner(np.array(q[i]), nn[i], uv[i]) for i in range(4)]
        if np.dot(np.cross(np.array(q[1]) - q[0], np.array(q[3]) - q[0]), n0 + n1) < 0:
            cs = [cs[0], cs[3], cs[2], cs[1]]
        out += [tri(cs[0], cs[1], cs[2]), tri(cs[0], cs[2], cs[3])]
        inn = [corner(np.array(c[1]), -np.array(c[2]), c[3]) for c in cs]   # the inside face (against the leg)
        out += [tri(inn[0], inn[2], inn[1]), tri(inn[0], inn[3], inn[2])]
    return out


def ends(P):
    """gathered end caps (fans to the axis)"""
    out = []
    for i, sgn in ((0, -1), (ST, 1)):
        ring = P[i]
        c = ring.mean(0) + np.array([sgn * 0.5, 0, 0])
        n = np.array([sgn, 0, 0.0])
        for j in range(SEG):
            a, b = ring[j], ring[(j + 1) % SEG]
            ua = (0.5 + 0.5 * math.cos(2 * math.pi * j / SEG), 0.5 + 0.5 * math.sin(2 * math.pi * j / SEG))
            ub = (0.5 + 0.5 * math.cos(2 * math.pi * (j + 1) / SEG), 0.5 + 0.5 * math.sin(2 * math.pi * (j + 1) / SEG))
            ca, cb, cc = corner(a, n, ua), corner(b, n, ub), corner(c, n, (0.5, 0.5))
            out.append(tri(ca, cc, cb) if sgn > 0 else tri(ca, cb, cc))
    return out


def build(pose):
    flat = pose == "ground"
    P, UV = bag_shape(flat)
    parts = {"legbag_canvas": grid_mesh(P, UV), "legbag_end": ends(P), "legbag_web": [], "legbag_metal": [], "legbag_rope": []}
    for s0 in STRAPS:
        i = s0 * ST
        parts["legbag_web"] += band(P, i, i + 0.75, 0.35)
        # the buckle / quick-release pin on the outer side (+y)
        x = (s0 + 0.024 - 0.5) * L
        parts["legbag_metal"] += box((x, HW * 1.02 + 0.45, 0.6), 1.1, 0.3, 0.8)
        if not flat:
            # worn: the strap goes on round the leg (a thigh ~4.5 u in radius, beside the bag on -y)
            parts["legbag_web"] += strap_loop(x, -(LEG_R + 0.2), HW + LEG_R + 0.6, max(HD, LEG_R) + 0.35, 1.6)
    # the quick-release pin at the top (outer side): a steel housing and its pull ring
    xt = L * 0.5 - 2.2
    parts["legbag_metal"] += box((xt, HW * 0.85, 1.2), 1.0, 0.5, 0.6)
    ring = [(xt + 1.4 + 1.1 * math.cos(a), HW * 0.85 + 0.6, 1.2 + 1.1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)]
    parts["legbag_metal"] += tube_along(ring, 0.22, 5)
    # the carrying handle on top (a webbing loop over the middle)
    hp = [((t - 0.5) * 10, 0, HD * 0.95 + 1.6 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)]
    parts["legbag_web"] += tube_along(hp, 0.45, 6)
    # the lowering line: tied at the top end, then
    top = np.array([L * 0.5 + 0.8, 0, 0.5])
    if flat:
        # coiled on the ground beside the bag, a short run from the knot to the coil, a loose tail
        g = -HD * 0.55                                   # the ground in the bag frame
        cc = np.array([L * 0.5 + 7.5, 4.5, g])
        cm, cp = coil(cc, 3.6, 0.38, a0=math.atan2(top[1] - cc[1], top[0] - cc[0]))
        parts["legbag_rope"] += cm
        run = spline([top, top + (1.6, 0.6, -1.2), top + (3.2, 1.6, g - top[2] + 0.5), np.array(cp[0]) + (0, 0, 0)], 8)
        parts["legbag_rope"] += tube_along(run, 0.38, 6)
        e = np.array(cp[-1])
        tail = spline([e, e + (3.0, 2.5, 0), e + (7.0, 3.2, 0), e + (10.5, 1.0, 0), e + (13.0, 2.6, 0)], 8)
        parts["legbag_rope"] += tube_along(tail, 0.38, 6)
        # the two leg straps, released: their free ends lie flat on the grass beside the bag (-y side)
        for s0 in STRAPS:
            x = (s0 + 0.024 - 0.5) * L
            q = [np.array([x - 0.8, -HW * 0.95, g + 0.15]), np.array([x + 0.8, -HW * 0.95, g + 0.15]),
                 np.array([x + 1.6, -HW * 2.3, g + 0.15]), np.array([x, -HW * 2.3, g + 0.15])]
            n = np.array([0, 0, 1.0])
            cs = [corner(q[k], n, uv) for k, uv in enumerate([(0, 1), (1, 1), (1, 0), (0, 0)])]
            parts["legbag_web"] += [tri(cs[0], cs[2], cs[1]), tri(cs[0], cs[3], cs[2])] if np.dot(np.cross(q[1] - q[0], q[3] - q[0]), n) < 0 else [tri(cs[0], cs[1], cs[2]), tri(cs[0], cs[2], cs[3])]
    else:
        # worn: the line runs from the knot down the outer side under both straps and is tied off at the bottom strap
        parts["legbag_rope"] += tube_along(spline([top, (L * 0.5 - 1.0, HW * 0.8, 2.0)] + [((t - 0.5) * L, HW * 1.03 + 0.4, 2.2) for t in (0.85, 0.6, 0.35, 0.16)], 8), 0.38, 6)
    return parts


def place(parts, pose):
    """pose -> the model frame. ground: lying along x, a little turned, origin on the ground under the middle.
    leg: upright (the bag's +x end = up), the strap side towards -y, origin at the top strap"""
    out = {}
    if pose == "ground":
        R = np.eye(3)
        off = np.array([0, 0, HD * 0.55])
    else:
        R = np.array([[0, 0, -1.0], [0, 1.0, 0], [1.0, 0, 0]])  # x -> z (bag top up)
        off = np.array([0, 0, -(0.70 + 0.03 - 0.5) * L])
    for k, crs in parts.items():
        out[k] = [[(c[0], tuple(R @ np.array(c[1]) + off), tuple(R @ np.array(c[2])), c[3]) for c in t] for t in crs]
    return out


def write_model(nm, parts):
    import pickle
    if os.environ.get("LEGBAG_PKL"): pickle.dump({k: [[(c[1], c[2], c[3]) for c in t] for t in v] for k, v in parts.items()}, open(os.path.join(OUT, nm + ".pkl"), "wb"))
    surfs, sl = [], []
    for k, (sh_, crs) in enumerate(parts.items()):
        if not crs:
            continue
        ss = X.split_surfaces("s%d_" % k, crs)
        surfs += ss
        sl += ["\tsurface %s shader textures/coop_t1l1/%s" % (q[0], sh_) for q in ss]
    assert 0 < len(surfs) <= 30, (nm, len(surfs))
    Pv = np.array([v[3] for s_ in surfs for v in s_[2]])
    open(os.path.join(MD, nm + ".skd"), "wb").write(X.build_skd(nm, [("root", "worldbone")], surfs))
    open(os.path.join(MD, nm + ".skc"), "wb").write(X.build_skc(["root pos", "root rot"], [[(0, 0, 0, 0), (0, 0, 0, 1)]], 0.1,
                                                               (Pv.min(0) - 1).tolist(), (Pv.max(0) + 1).tolist(),
                                                               float(np.linalg.norm(Pv, axis=1).max()) + 1))
    open(os.path.join(MD, nm + ".tik"), "w", newline="\n").write(
        "TIKI\nsetup\n{\n\tscale 1.0\n\tpath models/coop_t1l1\n\tskelmodel %s.skd\n%s\n}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname effectentity\n"
        "\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n" % (nm, "\n".join(sl), nm))
    return Pv


for pose in ("ground", "leg"):
    Pv = write_model("legbag_" + pose, place(build(pose), pose))
    print(pose, "bounds", np.round(Pv.min(0), 1), np.round(Pv.max(0), 1))
# attached to the thigh bone (attachmodel ... "Bip01 R Thigh"): bone +x runs hip -> knee; which side of the bone is "outside" is
# not known before it is seen, so one variant per side (the bag's centre on bone +y / -y / +z / -z)
def place_thigh(parts, side):
    sv = np.array(side, float)
    ex = np.array([-1.0, 0, 0])
    R = np.column_stack([ex, sv, np.cross(ex, sv)])
    pin = np.array([L * 0.5 - 3.0, -(HW + LEG_R + 0.4), 0])     # bag frame point that sits on the bone axis, 3 u below the bag's top
    out = {}
    for k, crs in parts.items():
        out[k] = [[(c[0], tuple(R @ (np.array(c[1]) - pin)), tuple(R @ np.array(c[2])), c[3]) for c in t] for t in crs]
    return out


# bone +y is the outside of the right thigh (four-way test on m2l1, bag1 stills 2026-12-15)
write_model("legbag_thigh", place_thigh(build("leg"), (0, 1, 0)))
open(os.path.join(SD, "coop_t1l1_legbag.shader"), "w", newline="\n").write(
    "// generated by H:/hzm_work/t1l1dz/tools/gen_legbag.py (t1l1 leg bag, user 2026-12-15)\n\n" + "\n\n".join(SH) + "\n")
print("ok")
