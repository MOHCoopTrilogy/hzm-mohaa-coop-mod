"""mkwaco.py: the Waco CG-4A wreck for t1l1 (user 2026-12-15 "Maybe have Waco crash nearby"), made from the STOCK intact
CG-4A mesh (models/vehicles/cg4aglider) and its stock shaders, damaged the way the references describe a Normandy Waco
that came in too fast and hit trees (REFERENCES.md):
  - the nose crumples: the welded steel-tube cockpit frame folds and goes down, the Plexiglas is mostly gone
  - the doped fabric tears on the fuselage sides and the steel tubes show through
  - the right wing (the one that hit the trees) breaks outboard: the outer panel bent up and back, its tip torn off
    (a separate piece, coop_gl_wacotip, left in the trees); the left wing droops onto the grass
Writes models/static/coop_gl/coop_gl_waco_wreck.skd/.skc + models/static/coop_gl_waco_wreck.tik,
models/static/coop_gl_wacotip.tik, and models/static/coop_gl_waco_fly.tik (the intact glider in flight: the stock mesh,
no cloud emitters). All in model space: +x = nose, +y = left wing? (stock: wings along y), z up."""
import sys, os, numpy as np
sys.path.insert(0, r"H:\hzm_work\t1l1crash"); sys.path.insert(0, "H:/hzm_work/sh_drop/root/docs/proposals/c96_model_2026-10-18/tools")
import rast, skx
W = os.environ.get("WACO_OUT", r"H:\hzm_work\wt_t1l1crash")
MIR = np.array([1.0, float(os.environ.get("WACO_SIDE", "-1")), 1.0])   # [.111] -1: the wing that met the trees is -y, the right one (the new line meets them there); 1 = as in .106
SH = {'interior': 'Sc_V_CG4Alit', 'glider_body_M': 'coop_wc_out', 'glider_gauges': 'Sc_V_CG4Agauge', 'glider_body_glass': 'coop_wc_glass'}
def shader_of(s):
    for k, v in SH.items():
        if s.startswith(k): return v
    return 'coop_wc_out'
# ---------------------------------------------------------------- [ref 2026-12-15] paint
# Colours from written sources (USAAF: Olive Drab 41 upper surfaces, Neutral Gray 43 under; invasion stripes 5 x 24 in on
# transports and gliders, black and white, round the rear fuselage and across both wings, full chord); the photos (NARA,
# NWWII GPA) give only shape, stripe placement and tone: the skin reads mid-grey, well above the tyres and the shadows.
import zipfile, io
from PIL import Image, ImageFilter
OD = np.array([92, 86, 62.0]); NG = np.array([118, 119, 116.0]); WH = np.array([214, 212, 204.0]); BK = np.array([22, 22, 22.0])
SW = 0.61 * 52.3                 # one stripe, 24 in, in model units (the stock mesh at 0.52: 1 m = 52.3 u)
WB0 = 205.0                      # the wing bands start this far out from the centre line (outboard of the strut feet)
FB0 = -330.0                     # the fuselage bands start here (x), five stripes forward to x -170
TDIR = W + r"\textures\coop_fx\waco"
os.makedirs(TDIR, exist_ok=True)
def noise(h, w, sc, seed):
    r = np.random.default_rng(seed); n = r.random((max(2, h // 16), max(2, w // 16)))
    return np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - 0.5
def tex_out():
    # the mod's own CG-4A skin, stock UVs: lifted from near-black to Olive Drab tone, its own faint stripes painted out
    G = r"G:\GOG\Medal of Honor - Allied Assault War Chest\maintt\zzzzzz_co-op_hzm_mod_assets_tex.pk3"
    im = np.asarray(Image.open(io.BytesIO(zipfile.ZipFile(G).read('textures/models/vehicles/CG4Aglider/Sc_V_CG4Aout.tga'))).convert('RGB')).astype(float)
    L = im.mean(-1); m = ((im[..., 2] > im[..., 0] + 8) & (L > 35)).astype(np.uint8) * 255
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), float)[..., None] / 255
    med = max(1.0, float(np.median(L[L > 2])))
    tone = np.clip((L / med) ** 0.6, 0.35, 1.5)[..., None]          # keep the stock shading and panel lines, at a mid-grey level
    out = OD * tone * (1 - m) + OD * m          # the stock stripes painted out: our own bands (wc_band, wc_wing) replace them
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(TDIR + r"\wc_out.jpg", quality=92)
def tex_wing():
    # planar: u = span (-667..667), v 0..0.5 upper surface (x from the trailing edge to the leading edge), 0.5..1 lower
    H, Wd = 512, 2048
    v, u = np.mgrid[0:H, 0:Wd].astype(float); y = (u + 0.5) / Wd * 1334 - 667; up = v < H / 2
    img = np.where(up[..., None], OD, NG) * (1 + 0.06 * noise(H, Wd, 0, 5)[..., None])
    ay = np.abs(y); k = np.floor((ay - WB0) / SW).astype(int); band = (ay >= WB0) & (k < 5)
    img = np.where(band[..., None], np.where((k % 2 == 0)[..., None], WH, BK), img)
    rib = ((ay % 26) / 26); img = img * (1 - 0.07 * (1 - np.sin(np.pi * rib)))[..., None]      # doped fabric over the ribs
    # national insignia: upper left wing, lower right wing (white star in a blue disc)
    xv = ((v % (H / 2)) + 0.5) / (H / 2) * 170 - 85
    for yc, sel in ((470, up), (-470, ~up)):     # upper LEFT wing (+y), lower RIGHT wing
        d = np.hypot(y - yc, xv); ang = np.arctan2(xv, y - yc)
        star = d < 40 * (0.38 + 0.62 * (np.cos(5 * (ang - np.pi / 2)) * 0.5 + 0.5) ** 3)
        img = np.where(((d < 40) & sel)[..., None], np.array([30, 40, 82.0]), img)
        img = np.where(((d < 40) & star & sel)[..., None], WH, img)
    img = img * (1 - 0.10 * np.clip(noise(H, Wd, 0, 6) * 3, 0, 1))[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(TDIR + r"\wc_wing.jpg", quality=92)
def tex_band():
    # 1-D along the fuselage: u = (x - FB0 + SW) / (7 SW): OD margin, W B W B W, OD margin
    Wd = 512; u = (np.arange(Wd) + 0.5) / Wd * 7 * SW + FB0 - SW
    k = np.floor((u - FB0) / SW).astype(int); band = (u >= FB0) & (k < 5)
    row = np.where(band[:, None], np.where((k % 2 == 0)[:, None], WH, BK), OD)
    img = np.repeat(row[None], 64, 0) * (1 + 0.05 * noise(64, Wd, 0, 7)[..., None])
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(TDIR + r"\wc_band.jpg", quality=92)
def tex_glass():
    # [coordinator 2026-12-15] the windows read as glass: dark (the dim cabin behind), a faint sky sheen high up, the stock
    # frame lines kept; mostly opaque, as dirty Plexiglas at night
    z = zipfile.ZipFile(r"G:\GOG\Medal of Honor - Allied Assault War Chest\maintt\pak1.pk3")
    im = np.asarray(Image.open(io.BytesIO(z.read('textures/models/vehicles/CG4Aglider/Sc_V_CG4Aglass.tga'))).convert('RGBA')).astype(float)
    h, w = im.shape[:2]; L = im[..., :3].mean(-1); fr = L < 60          # the stock frame lines are the dark texels
    v = np.mgrid[0:h, 0:w][0] / h
    pane = np.array([20, 25, 31.0]) + np.array([24, 28, 32.0]) * np.clip(1 - v * 1.6, 0, 1)[..., None]
    rgb = np.where(fr[..., None], np.array([34, 33, 26.0]), pane)
    al = np.where(fr, 255, 165 + 40 * np.clip(noise(h, w, 0, 9) * 2 + 0.5, 0, 1))
    Image.fromarray(np.clip(np.dstack([rgb, al]), 0, 255).astype(np.uint8), 'RGBA').save(TDIR + r"\wc_glass.tga")
tex_out(); tex_wing(); tex_band(); tex_glass()
open(W + r"\scripts\coop_waco.shader", "w", newline="\n").write("""// HZM coop [ground set pieces 2026-12-15] t1l1 Waco CG-4A: own paint (Olive Drab, invasion stripes). GENERATED by mkwaco.py
coop_wc_out
{
\tqer_editorimage textures/coop_fx/waco/wc_out.jpg
\t{
\t\tmap textures/coop_fx/waco/wc_out.jpg
\t\trgbGen lightingSpherical
\t}
}
coop_wc_wing
{
\tqer_editorimage textures/coop_fx/waco/wc_wing.jpg
\tcull none
\t{
\t\tmap textures/coop_fx/waco/wc_wing.jpg
\t\trgbGen lightingSpherical
\t}
}
coop_wc_glass
{
\tqer_editorimage textures/coop_fx/waco/wc_glass.tga
\tcull none
\t{
\t\tmap textures/coop_fx/waco/wc_glass.tga
\t\tblendFunc blend
\t\trgbGen lightingSpherical
\t\tdepthWrite
\t}
}
coop_wc_band
{
\tqer_editorimage textures/coop_fx/waco/wc_band.jpg
\t{
\t\tclampmap textures/coop_fx/waco/wc_band.jpg
\t\trgbGen lightingSpherical
\t}
}
""")
def is_wing(C): return (np.abs(C[:, 1]) > 62) & (C[:, 2] > 12) & (C[:, 0] > -100) & (C[:, 0] < 95)
def is_band(C): return (np.abs(C[:, 1]) < 62) & (C[:, 0] > FB0 - SW * 0.9) & (C[:, 0] < FB0 + SW * 5.9)
def remap(P, N, UV, T, sh):
    # split one stock group into (shader, P, N, UV, T) parts: wing triangles and fuselage-band triangles get our own UVs
    if sh != 'coop_wc_out': return [(sh, P, N, UV, T)]
    C = P[T].mean(1); nz = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])[:, 2]
    w = is_wing(C); b = is_band(C) & ~w; out = []
    if (~w & ~b).any(): out.append((sh, P, N, UV, T[~w & ~b]))
    if w.any():
        Tw = T[w]; Pw = P[Tw.reshape(-1)]; Nw = N[Tw.reshape(-1)]; upper = np.repeat(N[Tw].mean(1)[:, 2] > 0, 3)      # by the stock normals (the stock winding is not consistent)
        uv = np.stack([(Pw[:, 1] + 667) / 1334, np.clip((Pw[:, 0] + 85) / 170, 0.01, 0.99) * 0.5 + np.where(upper, 0, 0.5)], -1)
        out.append(('coop_wc_wing', Pw, Nw, uv, np.arange(len(Pw)).reshape(-1, 3)))
    if b.any():
        Tb = T[b]; Pb = P[Tb.reshape(-1)]; Nb = N[Tb.reshape(-1)]
        uv = np.stack([(Pb[:, 0] - (FB0 - SW)) / (7 * SW), 0.5 + 0 * Pb[:, 0]], -1)
        out.append(('coop_wc_band', Pb, Nb, uv, np.arange(len(Pb)).reshape(-1, 3)))
    return out
o, _, _ = rast.posed('models/vehicles/cg4aglider/cg4aglider.skd', 'models/vehicles/cg4aglider/cg4aglider.skc', 0.52)
rng = np.random.default_rng(1944)

def write(name, groups, desc, folder='coop_gl'):
    md = W + r"\models\static\%s" % folder; os.makedirs(md, exist_ok=True); S = []; A = []
    for m, G in groups.items():
        tc = []
        for P, N, UV, T in G:
            for t in T:
                c = [(0, P[i], N[i], UV[i]) for i in t]; cr = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
                if np.dot(cr, N[t[0]] + N[t[1]] + N[t[2]]) > 0: c = [c[0], c[2], c[1]]
                tc.append(c); A += [P[i] for i in t]
        for nm, tr, vs in skx.split_surfaces(m.lower() + '_', tc): S.append((nm, tr, vs, m))
    A = np.array(A); lo, hi = A.min(0), A.max(0); assert len(S) <= 31, len(S)
    open(os.path.join(md, name + '.skd'), 'wb').write(skx.build_skd(name, [('origin', 'worldbone')], [s[:3] for s in S]))
    open(os.path.join(md, name + '.skc'), 'wb').write(skx.build_skc(['origin rot', 'origin pos'], [[(0, 0, 0, 1), (0, 0, 0, 0)]], .05, lo, hi,
                                                                    float(np.linalg.norm(np.maximum(abs(lo), abs(hi))))))
    t = "TIKI\n// HZM coop [ground set pieces 2026-12-15] t1l1: %s. GENERATED by docs/tools/t1l1_housecrash/mkwaco.py\nsetup\n{\n\tscale 1.0\n\tpath models/static/%s\n\tskelmodel %s.skd\n" % (desc, folder, name)
    for s in S: t += "\tsurface %s shader %s\n" % (s[0], s[3])
    t += "}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname scriptmodel\n\t\tnotsolid\n\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n" % name
    open(W + r"\models\static\%s.tik" % name, 'w', newline='\n').write(t)
    print(name, len(S), sum(len(s[1]) for s in S), lo.round(), hi.round())

def rot(ax, a):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); c, s = np.cos(a), np.sin(a); x, y, z = ax
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])

NOSE0 = 105.0           # the cockpit frame starts here (glass from x 149, nose tip x 248)
RW0, RTIP = 330.0, 560.0  # right wing (+y): breaks at y 330, tip torn off past 560
wreck, tip, fly = {}, {}, {}
def deform(P):
    P = P.copy()
    # nose: folds to 45 % of its length and goes down, crumpled
    m = P[:, 0] > NOSE0
    d = P[m, 0] - NOSE0
    P[m, 0] = NOSE0 + d * 0.45
    P[m, 2] -= d * 0.32
    P[m] += rng.normal(0, 1, (m.sum(), 3)) * (2 + d[:, None] * 0.06)
    # right wing outer panel: bent up 22 deg about a chord line at y RW0, swept back
    m = P[:, 1] > RW0
    q = P[m] - np.array([0, RW0, 30.0]); P[m] = q @ rot((1, 0, 0), np.radians(22)).T + np.array([0, RW0, 30.0])
    P[m, 0] -= (P[m, 1] - RW0) * 0.22
    # left wing droops toward the grass
    m = P[:, 1] < -380
    P[m, 2] -= (-P[m, 1] - 380) * 0.30
    # [ref swm_0074] the whole front half collapsed: the frame flattened, the high wing down on the cabin
    w = np.clip((P[:, 0] + 260) / 60, 0, 1)
    P[:, 2] = P[:, 2] + w * (P[:, 2] * 0.72 - 24 - P[:, 2])
    return P

# the rips: side (+1 = right, the trees' side), centre x z, radii (cabin box: |y| 54, z -55..53, x -40..105)
RIPS = ((1, 30, -8, 62, 36), (1, -20, 25, 22, 16), (-1, 50, -15, 34, 24))
def keep_tri(Pt, surf):
    c = Pt.mean(0) * MIR
    if surf == 'glider_body_glass': return rng.random() < 0.22                     # the Plexiglas: a few shards stay in the frame
    if c[1] > RTIP: return False                                                   # the tip: its own piece
    # fabric torn away on the fuselage sides, two rips each side
    for sd, cx, cz, rx, rz in RIPS:
        if c[1] * sd > 40 and c[1] * sd < 70 and ((c[0] - cx) / rx) ** 2 + ((c[2] - cz) / rz) ** 2 < 1: return False
    return True

for s, g in o.items():
    sh = shader_of(s)
    for P, N, UV, T in g:
        P2 = deform(P * MIR) * MIR
        kt = [t for t in T if keep_tri(P[t], s)]
        tt = [t for t in T if s != 'glider_body_glass' and P[t].mean(0)[1] * MIR[1] > RTIP]
        if kt:
            for sh2, PP, NN, UU, TT in remap(P2, N, UV, np.array(kt), sh): wreck.setdefault(sh2, []).append((PP, NN, UU, TT))
        if tt:
            Q = P[:, :].copy(); Q[:, 1] -= RTIP * MIR[1]   # tip piece about its own root
            for sh2, PP, NN, UU, TT in remap(Q + np.array([0, RTIP * MIR[1], 0]), N, UV, np.array(tt), sh):
                tip.setdefault(sh2, []).append((PP - np.array([0, RTIP * MIR[1], 0]), NN, UU, TT))
        for sh2, PP, NN, UU, TT in remap(P, N, UV, np.array(T), sh): fly.setdefault(sh2, []).append((PP, NN, UU, TT))

# the steel tubes that show where the fabric is gone: longerons and diagonals, 2.2 u square, in the interior's olive paint
def tube(a, b, r=1.1):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); f = d / L
    u = np.cross(f, (0, 0, 1)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-3 else np.array([0, 1.0, 0]); v = np.cross(f, u)
    C = [a + (u * sx + v * sy) * r for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; C += [c + d for c in C]
    P = np.array(C); N = np.array([(c - (a + d / 2)) / np.linalg.norm(c - (a + d / 2)) for c in C])
    UV = np.array([[0, 0], [0.05, 0], [0.05, 0.05], [0, 0.05]] * 2) + 0.4
    T = []
    for k in range(4):
        k2 = (k + 1) % 4; T += [(k, k2, k2 + 4), (k, k2 + 4, k + 4)]
    return P, N, UV, np.array(T)
for sd, cx, cz, rx, rz in RIPS:
    side = 52.0 * sd
    x0, x1, z0, z1 = cx - rx * 0.8, cx + rx * 0.8, cz - rz * 0.8, cz + rz * 0.8
    segs = [((x0, side, z0), (x1, side, z0)), ((x0, side, z1), (x1, side, z1))]
    nb = max(2, int(rx / 22))
    for k in range(nb):
        xa = x0 + (x1 - x0) * k / nb; xb = x0 + (x1 - x0) * (k + 1) / nb
        segs += [((xb, side, z0), (xb, side, z1)), ((xa, side, z0), (xb, side, z1))]
    for a, b in segs:
        P, N, UV, T = tube(a, b); P = deform(P) * MIR; N = N * MIR; T = T[:, ::-1] if MIR[1] < 0 else T
        wreck.setdefault('Sc_V_CG4Alit', []).append((P, N, UV, T))

# [ref swm_0074] debris everywhere: torn fabric, loose tubes, the load's crates and kit, flat on the grass round the hull
GZ = -86.0
def quad(c, a, b, uv0, uv1):
    c, a, b = np.array(c, float), np.array(a, float), np.array(b, float)
    P = np.array([c - a - b, c + a - b, c + a + b, c - a + b]); n = np.cross(a, b); n /= np.linalg.norm(n)
    return P, np.array([n] * 4), np.array([uv0, (uv1[0], uv0[1]), uv1, (uv0[0], uv1[1])]), np.array([(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])
def box(c, sx, sy, sz, yaw):
    R = rot((0, 0, 1), yaw); G = []
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1)):
        e = np.zeros(3); e[ax] = sg; o2 = [i for i in range(3) if i != ax]
        half = np.array([sx, sy, sz]); a = np.zeros(3); b = np.zeros(3); a[o2[0]] = half[o2[0]]; b[o2[1]] = half[o2[1]]
        P, N, U, T = quad(np.array(c) + R @ (e * half), R @ a, R @ b, (0.1, 0.2), (0.6, 0.6)); G.append((P, N, U, T[:2] if sg > 0 else T[2:]))
    return G
# [bug-13513, 2026-12-22] user: "looks a bit ugly" - flat square sheets and plain boxes at one height, hanging over the creek. The pieces
# are no longer part of the wreck: torn fabric (jagged outline, crumpled, three of them) is its own model, and coop_t1l1_waco.scr::debris
# lays those, stock crates and stock splintered planks one by one on the real ground, none over the water
def torn(name, seed, rx, ry, u0, v0):
    g = np.random.default_rng(seed); n = 22; C = []; U = []
    for ring, f in ((0, 0.0), (1, 0.45), (2, 1.0)):
        for k in range(1 if ring == 0 else n):
            a = 2 * np.pi * k / n; q = f * (g.uniform(0.55, 1.12) if ring == 2 else 1.0)
            x, y = np.cos(a) * rx * q, np.sin(a) * ry * q
            C.append((x, y, 1.0 + g.uniform(0, 5.5) * (1.3 - f) + (g.uniform(0, 4) if ring == 1 else 0))); U.append((u0 + x / rx * 0.05, v0 + y / ry * 0.07))
    T = []
    for k in range(n):
        k2 = (k + 1) % n; a, b, c, d = 1 + k, 1 + k2, 1 + n + k, 1 + n + k2
        T += [(0, a, b), (a, c, d), (a, d, b)]
    T += [t[::-1] for t in T]
    C = np.array(C, float); N = np.tile((0, 0, 1.0), (len(C), 1)) + np.random.default_rng(seed + 1).normal(0, 0.28, (len(C), 3)); N /= np.linalg.norm(N, axis=1)[:, None]
    write(name, {'coop_wc_wing': [(C, N, np.array(U), np.array(T))]}, 'a torn piece of the Waco\'s fabric')
torn('coop_gl_wacofab1', 11, 34, 20, 0.12, 0.20); torn('coop_gl_wacofab2', 12, 22, 17, 0.55, 0.30); torn('coop_gl_wacofab3', 13, 44, 14, 0.80, 0.15)
write('coop_gl_waco_wreck', wreck, 'the Waco CG-4A wreck (stock mesh, crumpled nose, torn fabric, broken right wing)')
write('coop_gl_wacotip', tip, 'the torn-off right wing tip of the Waco')
# in flight: the stock mesh and skeleton as they are, without the stock tik's cloud emitters
write('coop_gl_waco_fly', fly, 'the Waco CG-4A in its last glide (the stock mesh in our own paint, no cloud emitters)')
