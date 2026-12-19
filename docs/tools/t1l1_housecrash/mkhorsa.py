"""mkhorsa.py: an Airspeed AS.51 Horsa Mk I assault glider for t1l1, own-made (user 2026-12-15: "Horsa is fine", objective 3
Rendezvous with the Glider Troops). Facts used (REFERENCES.md): span 26.82 m, length 20.42 m, high (shoulder) cantilever wing,
round-section all-wood (plywood) fuselage in sections, large glazed (Plexiglas) cockpit nose, tricycle undercarriage, big fin
and tailplane on the rear fuselage; Normandy markings: upper surfaces Dark Earth / Dark Green, undersides black, black and white
invasion stripes round the rear fuselage and across the wings, C1 roundels on the fuselage sides, B roundels on the upper wings,
fin flash. No lettering (no serials) on purpose. The wreck follows the pictures of Normandy Horsas: nose crushed in, outer
wings torn off at the trees, the fuselage broken behind the wing.
Writes (worktree): models/static/coop_hs/coop_hs_<piece>.skd/.skc, models/static/coop_hs_<piece>.tik for
  fly (intact, in flight), nose (crushed cockpit), body (centre fuselage + wing centre section), tail (rear fuselage + tail),
  wingl, wingr (the outer wings);
textures/coop_fx/horsa/*.tga, scripts/coop_horsa.shader, gags/coop_t1l1_horsa_table.scr (the pieces' pivots, in the fly model's
space, so the script can swap the intact model for the pieces in place).
Model space: +x nose, +y left wing, z up, 1 m = 52.49 u; origin on the fuselage axis at 7.0 m behind the nose tip."""
import sys, os, math, numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, "H:/hzm_work/sh_drop/root/docs/proposals/c96_model_2026-10-18/tools")
import skx
W = r"H:\hzm_work\wt_t1l1crash"
M = 52.49
S0 = 7.0
LEN, SPAN = 20.42, 26.82
HS = SPAN / 2
rng = np.random.default_rng(1944)

# ---------------------------------------------------------------- shape
def rad(s):
    # fuselage radius (m) along s (m from the nose tip)
    P = [(0, 0.0), (0.04, 0.55), (0.15, 0.90), (0.4, 1.12), (0.9, 1.24), (1.8, 1.29), (3.0, 1.30),   # [ref photos] a bluff nose, not a cone
          (11.0, 1.30), (13.5, 1.18), (16.0, 0.92), (18.5, 0.55), (LEN - 0.15, 0.2), (LEN, 0.0)]
    xs, ys = zip(*P)
    return np.interp(s, xs, ys)
def zc(s):
    r = rad(s)
    nose = np.where(s < 3.0, -(1.30 - r) * 0.55, 0.0)
    tail = np.where(s > 11.0, (1.30 - r) * 0.92, 0.0)
    return nose + tail
def xm(s): return (S0 - s) * M
def ring_pt(s, th, scale=1.0):
    # th: 0 = top, pi/2 = left side (+y), pi = bottom; a slightly boxy section, flatter floor
    r = rad(s) * scale
    c, sn = np.cos(th), np.sin(th)
    e = 2.0 / 2.5
    yy = np.sign(sn) * np.abs(sn) ** e * r * 1.02
    zz = np.sign(c) * np.abs(c) ** e * r
    zz = np.where(c < 0, zz * 0.93, zz)
    # [ref na218 / Box214] the cockpit bulges above the fuselage line: a raised, framed canopy over the top of the nose
    zz = zz + 0.24 * np.exp(-((s - 1.25) / 0.8) ** 2) * np.clip(c, 0, 1) ** 2 * (s > 0.05) * scale
    return np.stack([xm(s) + 0 * th, yy * M, (zz + zc(s)) * M], -1)

def jag(n, amp, seed):
    # a smooth random break line: n values, mean 0, +-amp (m)
    r = np.random.default_rng(seed); v = np.cumsum(r.normal(0, 1, n * 3)); v = np.convolve(v, np.ones(5) / 5, 'same')[n:2 * n]
    v -= v.mean(); v /= np.abs(v).max() + 1e-9
    t = r.uniform(-amp * 0.45, amp * 0.45, n); t[::2] *= 0.3     # torn ply: teeth
    return v * amp + t

NT = 48                       # around the fuselage
TH = np.linspace(0, 2 * np.pi, NT + 1)
BRK_A = 2.9 + jag(NT + 1, 0.32, 11)   # nose | body
BRK_B = 13.9 + jag(NT + 1, 0.60, 12)  # body | tail (behind the wing, at the transport joint)
BRK_A[-1] = BRK_A[0]; BRK_B[-1] = BRK_B[0]

def normals_grid(P, ref):
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
    N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    flip = np.sum(N * (P - ref), -1) < 0
    N[flip] *= -1
    return N
def grid_tris(nu, nv):
    T = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1
            T += [(a, b, c), (a, c, d)]
    return np.array(T)
def grid(P, UV, ref, inward=False):
    N = normals_grid(P, ref)
    if inward: N = -N
    nu, nv = P.shape[:2]
    return (P.reshape(-1, 3), N.reshape(-1, 3), UV.reshape(-1, 2), grid_tris(nu, nv))

def fuse(sa, sb, n, scale=1.0, inward=False):
    # sa, sb: per-th arrays (or scalars) of the start and end stations (m)
    sa = np.broadcast_to(np.asarray(sa, float), TH.shape); sb = np.broadcast_to(np.asarray(sb, float), TH.shape)
    t = np.linspace(0, 1, n)[:, None]
    if float(np.max(sa)) == 0.0: t = t ** 1.7     # from the nose tip: rings close together over the bluff front
    S = sa[None, :] + t * (sb - sa)[None, :]
    P = ring_pt(S, TH[None, :], scale)
    ref = np.stack([xm(S), 0 * S, zc(S) * M], -1)
    UV = np.stack([S / LEN, np.broadcast_to(TH / (2 * np.pi), S.shape)], -1)
    return grid(P, UV, ref, inward), S

def band(s_edge, keep_out=True):
    # the plywood edge at a break: outer ring to inner ring (wood)
    o = ring_pt(s_edge, TH, 1.0); i = ring_pt(s_edge, TH, 0.965)
    P = np.stack([o, i], 0)
    c = np.stack([xm(s_edge), 0 * s_edge, zc(s_edge) * M], -1)
    ref = np.stack([c + (xm(s_edge.mean() + (0.3 if keep_out else -0.3)) - xm(s_edge.mean())) * np.array([1, 0, 0])] * 2, 0)
    UV = np.stack([np.stack([TH / (2 * np.pi) * 4, np.zeros_like(TH)], -1), np.stack([TH / (2 * np.pi) * 4, np.full_like(TH, 0.08)], -1)], 0)
    g = grid(P, UV, ref)
    # face the open end: normal along the fuselage axis, the side the piece is missing
    return g

# wings: an airfoil loop, chord stations
NA = 22
def airfoil(nv=NA):
    # closed loop: TE -> upper -> LE -> lower -> TE; returns (xc 0 at LE..1 at TE, zt thickness factor), v (0..1)
    k = np.linspace(0, 1, nv + 1)
    xc = np.where(k <= 0.5, 1 - 2 * k, 2 * k - 1)
    xc = 0.5 - 0.5 * np.cos(np.pi * xc)                  # cluster at the LE / TE
    t = 5 * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3 - 0.1036 * xc ** 4)
    up = k <= 0.5
    zt = np.where(up, t * 1.24, -t * 0.76)        # [review] t is a half thickness: x2 = the real section
    return xc, zt, k
XC, ZT, KV = airfoil()
def wing_chord(y):  # m
    a = abs(y); return np.interp(a, [0, 1.3, HS], [4.3, 4.3, 2.0])
def wing_le(y):     # s of the leading edge (m)
    a = abs(y); return np.interp(a, [0, 1.3, HS], [5.2, 5.2, 5.9])
def wing_thk(y):
    a = abs(y); return np.interp(a, [0, HS], [0.74, 0.30])
def wing_z(y):      # the chord line height (m, model)
    a = abs(y); return 1.30 + 0.18 + a * math.tan(math.radians(2.0))
def wing_sec(y):
    c = wing_chord(y); le = wing_le(y); th = wing_thk(y)
    s = le + XC * c
    z = wing_z(y) + ZT * th
    P = np.stack([xm(s), np.full_like(s, y * M), z * M], -1)
    ref = np.array([xm(le + c * 0.4), y * M, wing_z(y) * M])
    return P, ref
def wing(ys, jag_at=None):
    # ys: span stations (m, +y left). jag_at: per-loop-vertex y offsets applied to the first or last station
    P = []; R = []
    for i, y in enumerate(ys):
        p, r = wing_sec(y); P.append(p); R.append(np.broadcast_to(r, p.shape))
    P = np.array(P); R = np.array(R)
    if jag_at is not None:
        idx, off = jag_at
        P[idx, :, 1] += off * M
    UV = np.stack([np.broadcast_to((np.array(ys)[:, None] + HS) / SPAN, P.shape[:2]), np.broadcast_to(KV[None, :], P.shape[:2])], -1)
    return grid(P, UV, R)
def cap(loop, centre, uvc, uvs, normal_hint):
    # fan cap over a closed loop
    n = len(loop); P = np.vstack([loop, centre[None]]); N = np.broadcast_to(normal_hint / np.linalg.norm(normal_hint), P.shape).copy()
    UV = np.vstack([uvs, uvc[None]]); T = np.array([(i, (i + 1) % n, n) for i in range(n - 1)])
    return (P, N, UV, T)

# tail surfaces
def tailplane(ys):
    P = []; R = []
    for y in ys:
        a = abs(y); c = np.interp(a, [0, 3.9], [2.3, 1.3]); le = np.interp(a, [0, 3.9], [17.6, 18.3]); th = np.interp(a, [0, 3.9], [0.30, 0.14])
        s = le + XC * c; z = (1.30 + 0.05) + ZT * th
        P.append(np.stack([xm(s), np.full_like(s, y * M), z * M], -1)); R.append(np.broadcast_to(np.array([xm(le + c * 0.4), y * M, 1.35 * M]), (len(s), 3)))
    P = np.array(P); R = np.array(R)
    UV = np.stack([np.broadcast_to((np.array(ys)[:, None] + 3.9) / 7.8 * 0.5, P.shape[:2]), np.broadcast_to(KV[None, :], P.shape[:2])], -1)
    return grid(P, UV, R)
FIN_H = 2.7
def fin(hs):
    P = []; R = []
    for h in hs:
        f = h / FIN_H
        c = np.interp(f, [0, 0.75, 1.0], [3.4, 2.2, 0.9]); le = np.interp(f, [0, 0.75, 1.0], [16.9, 17.9, 18.6]); th = np.interp(f, [0, 1], [0.34, 0.12])
        s = le + XC * c; y = ZT * th
        z = 1.18 + h
        P.append(np.stack([xm(s), y * M, np.full_like(s, z * M)], -1)); R.append(np.broadcast_to(np.array([xm(le + c * 0.4), 0, z * M]), (len(s), 3)))
    P = np.array(P); R = np.array(R)
    UV = np.stack([np.broadcast_to(KV[None, :], P.shape[:2]), np.broadcast_to((np.array(hs)[:, None]) / FIN_H, P.shape[:2])], -1)
    return grid(P, UV, R)

def tube(a, b, r):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); f = d / L
    u = np.cross(f, (0, 0, 1)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-3 else np.array([0, 1.0, 0]); v = np.cross(f, u)
    k = 8; P = []; N = []; UV = []
    for e in (0, 1):
        for i in range(k + 1):
            g = 2 * np.pi * i / k; n = u * np.cos(g) + v * np.sin(g)
            P.append(a + d * e + n * r); N.append(n); UV.append((0.45, 0.5))   # the black under the fuselage
    T = []
    for i in range(k):
        T += [(i, i + 1, k + 1 + i + 1), (i, k + 1 + i + 1, k + 1 + i)]
    return (np.array(P), np.array(N), np.array(UV, float), np.array(T))
def wheel(c, r, w, axis=(0, 1, 0)):
    c = np.array(c, float); ax = np.array(axis, float); u = np.array([1.0, 0, 0]); v = np.cross(ax, u)
    k = 14; P = []; N = []; UV = []
    for e in (-0.5, 0.5):
        for i in range(k + 1):
            g = 2 * np.pi * i / k; n = u * np.cos(g) + v * np.sin(g)
            P.append(c + ax * w * e + n * r); N.append(n); UV.append((0.45, 0.5))
    T = []
    for i in range(k):
        T += [(i, i + 1, k + 1 + i + 1), (i, k + 1 + i + 1, k + 1 + i)]
    g = (np.array(P), np.array(N), np.array(UV, float), np.array(T))
    caps = []
    for e in (-0.5, 0.5):
        loop = np.array([c + ax * w * e + (u * np.cos(2 * np.pi * i / k) + v * np.sin(2 * np.pi * i / k)) * r * 0.98 for i in range(k + 1)])
        caps.append(cap(loop, c + ax * w * e, np.array([0.45, 0.5]), np.tile([0.45, 0.5], (k + 1, 1)), ax * e))
    return [g] + caps
def gear():
    out = []
    zb = -2.30
    # nose wheel under the cockpit
    out.append(tube((xm(1.9), 0, -1.05 * M), (xm(1.75), 0, (zb + 0.42) * M), 0.07 * M))
    out += wheel((xm(1.75), 0, (zb + 0.42) * M), 0.42 * M, 0.22 * M)
    for sd in (-1, 1):
        hub = (xm(7.4), sd * 1.95 * M, (zb + 0.48) * M)
        out.append(tube((xm(7.4), sd * 1.05 * M, -0.85 * M), hub, 0.08 * M))
        out.append(tube((xm(6.6), sd * 1.15 * M, -0.55 * M), hub, 0.06 * M))
        out.append(tube((xm(8.3), sd * 1.15 * M, -0.55 * M), hub, 0.06 * M))
        out += wheel(hub, 0.48 * M, 0.26 * M)
    return out

# ---------------------------------------------------------------- textures (painted in metres, so markings are round)
# [review 2026-12-15] muted real colours (Dark Earth ~#5b4a33, Dark Green ~#3a3f2a, night black), plywood grain, baked panel
# shading (pillowed ply panels, sagging fabric between rib tapes on the control surfaces), dirt, streaks running aft,
# mud spray behind the wheels, and invasion stripes brushed on by hand: wobbly edges, thin spots, chips.
TD = W + r"\textures\coop_fx\horsa"; os.makedirs(TD, exist_ok=True)
DE = np.array([91, 74, 51.0]); DG = np.array([58, 63, 42.0]); BLK = np.array([26, 26, 28.0])
WHT = np.array([172, 170, 160.0]); SBK = np.array([30, 30, 31.0])
RED = np.array([128, 34, 30.0]); BLU = np.array([34, 42, 82.0]); YEL = np.array([168, 140, 46.0]); WT = np.array([176, 174, 166.0])
_ph = np.random.default_rng(7).uniform(0, 2 * np.pi, (6, 3))
def camo(a, b):
    # the RAF temperate pattern: big flowing patches with soft-ish sprayed edges (a, b in metres along / across)
    f = 0
    for k, (p1, p2, p3) in enumerate(_ph):
        f = f + np.sin(a * (0.21 + 0.05 * k) + p1 + 1.3 * np.sin(b * (0.17 + 0.04 * k) + p2)) * np.cos(b * (0.13 + 0.03 * k) + p3)
    return np.clip((f - 0.05) * 6 + 0.5, 0, 1)[..., None]
def mix(a, b, w): return a * (1 - w) + b * w
def noise(h, w, blur, seed, ax=None):
    # smooth noise -1..1; ax = (bx, by) for an anisotropic blur (streaks)
    r = np.random.default_rng(seed); n = r.normal(0, 1, (h, w)).astype(np.float32)
    im = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8))
    if ax is None: im = im.filter(ImageFilter.GaussianBlur(blur))
    else:
        im = im.resize((max(1, w // ax[0]), max(1, h // ax[1])), Image.BILINEAR).resize((w, h), Image.BICUBIC)
    a = np.asarray(im, float) - 128; a /= np.abs(a).max() + 1e-6
    return a
def grain(h, w, amp, seed):
    # plywood: fine grain running one way (along u)
    g = noise(h, w, 0, seed, (24, 1)) * 0.6 + noise(h, w, 0.8, seed + 1) * 0.4
    return g[..., None] * amp
def pillow(fu, fv, amp):
    # baked shading of a panel: fu, fv = 0..1 inside the panel; lit from above (v small), darker in the joins
    e = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    return (1 - amp * np.exp(-e * 18) + amp * 0.35 * (0.5 - fv))[..., None]
def stripes(d, wob, chip):
    # invasion stripes across a band: d metres from the band start; 5 stripes, 0.46 m each (W B W B W), painted by hand:
    # the edges wander (wob, metres), and where chip > 0 the camouflage shows through
    dd = d + wob
    k = np.floor(dd / 0.46).astype(int)
    inb = (dd >= 0) & (k < 5) & (chip <= 0)
    return inb, (k % 2 == 0)
def roundel(dist, kind):
    if kind == 'C1':
        R = [(0.54, YEL), (0.49, BLU), (0.20, WT), (0.16, RED)]
    else:
        R = [(0.90, BLU), (0.36, RED)]
    m = np.zeros(dist.shape, bool); out = np.zeros(dist.shape + (3,))
    for r, c in R:
        sel = dist < r; out[sel] = c; m |= sel
    return m, out
def save(name, img, alpha=None):
    a = np.clip(img, 0, 255).astype(np.uint8)
    if alpha is not None:
        a = np.concatenate([a, np.clip(alpha, 0, 255).astype(np.uint8)[..., None]], -1)
    if alpha is None:      # [review] opaque ones as JPG (the shaders still name .tga: the engine falls back to .jpg, as stock does)
        Image.fromarray(a).save(TD + "\\" + name + ".jpg", quality=90)
        if os.path.exists(TD + "\\" + name + ".tga"): os.remove(TD + "\\" + name + ".tga")
    else:
        Image.fromarray(a).save(TD + "\\" + name + ".tga")
    return a
def weather(img, H, Wd, seed, streak_ax, dirt=0.22, streak=0.16):
    d = noise(H, Wd, 18, seed)[..., None]
    img = img * (1 - dirt * np.clip(d, 0, 1))
    st = noise(H, Wd, 0, seed + 5, streak_ax)[..., None]
    img = img * (1 - streak * np.clip(st, 0, 1) ** 1.5)
    img = img * (0.96 + 0.04 * noise(H, Wd, 0.6, seed + 9)[..., None])
    return img

def tex_fuse():
    H, Wd = 1024, 2048
    v, u = np.mgrid[0:H, 0:Wd].astype(np.float32)
    s = (u + 0.5) / Wd * LEN; th = (v + 0.5) / H * 2 * np.pi
    r = rad(s); arc = th * r
    side = np.cos(th)
    img = mix(DE, DG, camo(s, arc))
    # the night black underneath, its sprayed edge wandering a little
    edge = -0.30 + 0.05 * noise(H, Wd, 30, 21)
    img = np.where((side < edge)[..., None], BLK, img)
    # stripes round the rear fuselage
    wob = 0.035 * noise(H, Wd, 0, 22, (2, 40)) + 0.01 * noise(H, Wd, 1, 23)
    chip = noise(H, Wd, 2.5, 24) - 0.80
    inb, wht = stripes(s - 12.2, wob, chip)
    sc = np.where(wht[..., None], WHT, SBK) * (0.92 + 0.08 * noise(H, Wd, 0, 25, (1, 30))[..., None])   # brush marks round the band
    img = np.where(inb[..., None], sc, img)
    for thc in (np.pi / 2, 3 * np.pi / 2):
        d = np.sqrt((s - 10.9) ** 2 + ((th - thc) * r) ** 2)
        m, c = roundel(d, 'C1'); img = np.where(m[..., None], c * 0.95, img)
    # doors
    # [ref na218] the big port loading door right behind the cockpit, standing open: a dark opening with a lit sill
    pd = (s > 3.0) & (s < 4.65) & (th > np.pi / 2 - 0.80) & (th < np.pi / 2 + 0.55)
    img = np.where(pd[..., None], np.array([15, 13, 11.0]) + 18 * np.clip((th - (np.pi / 2 + 0.25)) / 0.3, 0, 1)[..., None], img)
    pe = (~pd) & (s > 2.95) & (s < 4.70) & (th > np.pi / 2 - 0.86) & (th < np.pi / 2 + 0.61)
    img = np.where(pe[..., None], img * 0.45, img)
    for sc0, sc1, t0, t1 in ((4.0, 5.6, 3 * np.pi / 2 - 0.35, 3 * np.pi / 2 + 0.55),):
        e = ((np.abs(s - sc0) < 0.02) | (np.abs(s - sc1) < 0.02)) & (th > t0) & (th < t1)
        e |= ((np.abs(th - t0) * r < 0.02) | (np.abs(th - t1) * r < 0.02)) & (s > sc0) & (s < sc1)
        img = np.where(e[..., None], img * 0.4, img)
        hg = (np.abs(s - sc0 - 0.06) < 0.025) & ((np.abs(th - (t0 + 0.15)) * r < 0.06) | (np.abs(th - (t1 - 0.15)) * r < 0.06))
        img = np.where(hg[..., None], img * 0.55, img)   # hinges
    # cabin windows
    for thc in (np.pi / 2 - 0.25, 3 * np.pi / 2 + 0.25):
        for k in range(7):
            scn = 5.9 + k * 0.8
            if 10.4 < scn < 11.5: continue
            d = np.maximum(np.abs(s - scn) / 0.16, np.abs(th - thc) * r / 0.13)
            img = np.where((d < 1)[..., None], np.array([14, 17, 22.0]) + 10 * np.clip(0.4 - (th - thc), 0, 1)[..., None], img)
            img = np.where(((d >= 1) & (d < 1.3))[..., None], img * 0.55, img)
    # ply panels: 1.22 m sheets along, 0.9 m round; baked pillow shading and dark joins, a line of tacks on the joins
    fu = ((s + 0.3) % 1.22) / 1.22; fv = ((arc + 0.2) % 0.9) / 0.9
    img = img * pillow(fu, fv, 0.16)
    jn = (np.minimum(fu, 1 - fu) * 1.22 < 0.012) | (np.minimum(fv, 1 - fv) * 0.9 < 0.012)
    img = np.where(jn[..., None], img * 0.62, img)
    tk = (np.minimum(fu, 1 - fu) * 1.22 < 0.03) & ((((arc * 12) % 1) < 0.18))
    img = np.where(tk[..., None], img * 0.8, img)
    img = img + grain(H, Wd, 6, 3)
    # dirt, streaks running aft (along u), oil and dirt under the wing root on both sides, mud thrown up behind the wheels
    img = weather(img, H, Wd, 30, (60, 2))
    wr = np.exp(-((s - 8.0) / 2.5) ** 2) * np.exp(-((np.abs(side) - 0.1) / 0.25) ** 2) * (s > 6.0)
    img = img * (1 - 0.25 * (wr * np.clip(noise(H, Wd, 0, 33, (40, 2)) + 0.3, 0, 1))[..., None])
    mud = (side < -0.2) & (s > 2.0) & (s < 12.0)
    mn = np.clip(noise(H, Wd, 2, 34), 0, 1) * mud * np.clip((12 - s) / 8, 0, 1)
    img = mix(img, np.array([84, 70, 52.0]), (0.55 * mn)[..., None])
    save("hs_fuse", img)
def tex_wing():
    H, Wd = 512, 2048
    v, u = np.mgrid[0:H, 0:Wd].astype(np.float32)
    y = (u + 0.5) / Wd * SPAN - HS; k = (v + 0.5) / H
    xc = np.interp(k, KV, XC); c = wing_chord(y); ch = xc * c
    upper = (k <= 0.5)[..., None]
    sx = wing_le(y) + ch
    img = mix(DE, DG, camo(sx, y * 1.0 + 40))
    img = np.where(upper, img, BLK)
    ay = np.abs(y)
    wob = 0.03 * noise(H, Wd, 0, 42, (40, 2)) + 0.01 * noise(H, Wd, 1, 43)
    chip = noise(H, Wd, 2.5, 44) - 0.78
    inb, wht = stripes(ay - 5.6, wob, chip)
    sc = np.where(wht[..., None], WHT, SBK) * (0.92 + 0.08 * noise(H, Wd, 0, 45, (30, 1))[..., None])
    img = np.where(inb[..., None], sc, img)
    for yc in (-10.4, 10.4):
        d = np.sqrt((y - yc) ** 2 + (ch - c * 0.42) ** 2)
        m, col = roundel(d, 'B'); img = np.where((m[..., None] & upper), col * 0.95, img)
    # control surfaces: ailerons outboard, flaps inboard; fabric over rib tapes (sag between them), a dark hinge gap
    ail = (ay > 8.2) & (ay < 12.9) & (xc > 0.74)
    flp = (ay > 1.4) & (ay < 7.6) & (xc > 0.70)
    cs = ail | flp
    rib = (ay % 0.30) / 0.30
    sag = np.where(cs, 1 - 0.10 * (1 - np.sin(np.pi * rib)), 1.0)     # the fabric sags between the rib tapes
    img = img * sag[..., None]
    tape = cs & (np.minimum(rib, 1 - rib) * 0.30 < 0.015)
    img = np.where(tape[..., None], img * 1.08, img)
    gap = ((np.abs(xc - 0.74) * c < 0.02) & (ay > 8.2) & (ay < 12.9)) | ((np.abs(xc - 0.70) * c < 0.02) & (ay > 1.4) & (ay < 7.6))
    gap |= ((np.abs(ay - 8.2) < 0.02) | (np.abs(ay - 12.9) < 0.02)) & (xc > 0.74)
    gap |= ((np.abs(ay - 1.4) < 0.02) | (np.abs(ay - 7.6) < 0.02)) & (xc > 0.70)
    img = np.where(gap[..., None], img * 0.35, img)
    # ply skin of the fixed wing: sheets with pillow shading
    fu = ((ay + 0.1) % 1.22) / 1.22; fv = np.clip(xc / 0.7, 0, 1)
    img = np.where(cs[..., None], img, img * pillow(fu, (fv * 3) % 1, 0.10))
    img = img + grain(H, Wd, 5, 5)
    img = weather(img, H, Wd, 50, (2, 50))       # streaks run chordwise, aft
    # leading edge worn
    img = img * (1 - 0.12 * np.exp(-xc / 0.03))[..., None]
    save("hs_wing", img)
def tex_tail():
    H, Wd = 512, 1024
    v, u = np.mgrid[0:H, 0:Wd].astype(np.float32)
    img = np.zeros((H, Wd, 3))
    h2 = Wd // 2
    kv = (v[:, :h2] + 0.5) / H; ku = (u[:, :h2] + 0.5) / h2
    yy = ku * 7.8 - 3.9; xc = np.interp(kv, KV, XC)
    tp = mix(DE, DG, camo(xc * 2 + 17, yy + 9))
    tp = np.where((kv <= 0.5)[..., None], tp, BLK)
    el = xc > 0.62
    rib = (np.abs(yy) % 0.25) / 0.25
    tp = tp * np.where(el, 1 - 0.10 * (1 - np.sin(np.pi * rib)), 1.0)[..., None]
    tp = np.where(((np.abs(xc - 0.62) < 0.012) | (np.abs(yy) < 0.12) & el)[..., None], tp * 0.35, tp)
    img[:, :h2] = tp
    kf = (u[:, h2:] - h2 + 0.5) / h2; hf = (v[:, h2:] + 0.5) / H
    xf = np.interp(kf, KV, XC)
    fn = mix(DE, DG, camo(xf * 3 + 30, hf * 3))
    fl = (hf * FIN_H > 0.25) & (hf * FIN_H < 1.15)
    fn = np.where((fl & (xf < 0.14))[..., None], RED, fn)
    fn = np.where((fl & (xf >= 0.14) & (xf < 0.20))[..., None], WT, fn)
    fn = np.where((fl & (xf >= 0.20) & (xf < 0.34))[..., None], BLU, fn)
    ru = xf > 0.58
    rib = ((hf * FIN_H) % 0.25) / 0.25
    fn = fn * np.where(ru, 1 - 0.10 * (1 - np.sin(np.pi * rib)), 1.0)[..., None]
    tab = ru & (xf > 0.9) & (hf > 0.1) & (hf < 0.3)
    fn = np.where(((np.abs(xf - 0.58) < 0.01) | (tab & ((np.abs(xf - 0.9) < 0.008) | (np.abs(hf - 0.1) < 0.006) | (np.abs(hf - 0.3) < 0.006))))[..., None], fn * 0.35, fn)
    img[:, h2:] = fn
    img = img + grain(H, Wd, 5, 6)
    img = weather(img, H, Wd, 60, (40, 2))
    save("hs_tail", img)
def tex_glass():
    H, Wd = 512, 512
    v, u = np.mgrid[0:H, 0:Wd].astype(np.float32)
    s = (u + 0.5) / Wd * 2.6; th = (v + 0.5) / H * 2 * np.pi
    # [ref Box214 / na218, coordinator 2026-12-15] a cockpit canopy of a few large RECTANGULAR panes: frames at fixed
    # heights (z) and fixed side offsets (y) in the hull's own metres, plus hoops at fixed stations, so from ahead the
    # windscreen is a grid, not wedges converging on the tip
    r = rad(s); c = np.cos(th)
    yy = np.sin(th) * r; zz = c * r + 0.24 * np.exp(-((s - 1.25) / 0.8) ** 2) * np.clip(c, 0, 1) ** 2 + zc(s)   # true height (the nose drops: zc)
    hoop = np.min(np.abs(s[..., None] - np.array([0.40, 1.10, 1.80, 2.42])), -1) < 0.03
    vb = np.min(np.abs(yy[..., None] - np.array([-0.95, -0.45, 0.0, 0.45, 0.95])), -1) < 0.035
    hb = np.min(np.abs(zz[..., None] - np.array([0.55, 1.05])), -1) < 0.035
    fr = hoop | vb | hb
    # glass: dark (the dim cockpit behind it), a faint sky sheen towards the top of each pane
    sheen = np.clip((zz - 0.55) / 0.9, 0, 1)
    pane = np.array([20, 25, 31.0]) + np.array([26, 30, 34.0]) * sheen[..., None] * (0.7 + 0.3 * noise(H, Wd, 4, 72)[..., None])
    img = np.where(fr[..., None], np.array([40, 38, 28.0]), pane)
    img = img * (0.9 + 0.1 * noise(H, Wd, 6, 70)[..., None])
    al = np.where(fr, 255, 150 + 50 * np.clip(noise(H, Wd, 8, 71), 0, 1))     # dark, dirty glass: mostly opaque
    # the whole nose (s < 2.6) wears this texture: below the canopy sill it is the hull's own paint, copied texel for texel
    # from hs_fuse, opaque; so the sill is a level line in the texture, not a staircase of mesh quads
    fz = Image.open(TD + "\\hs_fuse.jpg").convert("RGB"); fw, fh = fz.size
    hull = np.asarray(fz.crop((0, 0, int(round(2.6 / LEN * fw)), fh)).resize((Wd, H), Image.BICUBIC), float)
    gl = zz > 0.42
    sill = (zz > 0.38) & (zz <= 0.42)
    img = np.where(gl[..., None], img, np.where(sill[..., None], np.array([40, 38, 28.0]), hull))
    al = np.where(gl, al, 255)
    save("hs_glass", img + grain(H, Wd, 3, 8), al)
def tex_wood():
    H, Wd = 512, 512
    v, u = np.mgrid[0:H, 0:Wd].astype(np.float32)
    base = np.array([138, 108, 72.0])
    g = noise(H, Wd, 0, 80, (32, 1)) * 0.5 + 0.5
    img = base * (0.72 + 0.28 * g[..., None])
    # the edge band: plies (light / dark layers), torn fibres
    ply = ((v / 6) % 2) < 1
    img = np.where(((v < 60) & ply)[..., None], img * 0.68, img)
    img = img * (0.85 + 0.15 * noise(H, Wd, 1, 81)[..., None])
    save("hs_wood", img + grain(H, Wd, 8, 10))
    fr = np.abs(((u + 4) % 128) - 64) > 58
    img2 = np.where(fr[..., None], base * 0.40, base * 0.62 * (0.85 + 0.15 * g[..., None]))
    img2 = img2 * (0.8 + 0.2 * noise(H, Wd, 20, 82)[..., None])
    save("hs_inner", img2 + grain(H, Wd, 6, 11))
for f in (tex_fuse, tex_wing, tex_tail, tex_glass, tex_wood): f()

open(W + r"\scripts\coop_horsa.shader", "w", newline="\n").write("""// HZM coop [ground set pieces 2026-12-15] t1l1: the Horsa glider (GENERATED by docs/tools/t1l1_housecrash/mkhorsa.py, own art)
coop_hs_fuse
{
	{
		map textures/coop_fx/horsa/hs_fuse.tga
		rgbGen lightingSpherical
	}
}

coop_hs_wing
{
	{
		map textures/coop_fx/horsa/hs_wing.tga
		rgbGen lightingSpherical
	}
}

coop_hs_tail
{
	{
		map textures/coop_fx/horsa/hs_tail.tga
		rgbGen lightingSpherical
	}
}

coop_hs_glass
{
	cull none
	{
		map textures/coop_fx/horsa/hs_glass.tga
		blendFunc blend
		rgbGen lightingSpherical
		depthWrite
	}
}

coop_hs_wood
{
	cull none
	{
		map textures/coop_fx/horsa/hs_wood.tga
		rgbGen lightingSpherical
	}
}

coop_hs_inner
{
	{
		map textures/coop_fx/horsa/hs_inner.tga
		rgbGen lightingSpherical
	}
}
""")

# ---------------------------------------------------------------- meshes
def tag(d, sh, g): d.setdefault(sh, []).append(g)
def split_glass(g, S):
    # the cockpit glazing: the upper half of the nose, s < 2.3
    P, N, UV, T = g
    s = UV[:, 0] * LEN; th = UV[:, 1] * 2 * np.pi
    # [ref photos] glazing on the upper half; the windscreen comes down the bluff front; the lower nose is solid
    zr = np.cos(th) * rad(s) + 0.24 * np.exp(-((s - 1.25) / 0.8) ** 2) * np.clip(np.cos(th), 0, 1) ** 2
    isg = (s < 2.45) & (zr > 0.40)      # the upper part only, a level lower edge: more than half the nose height is solid ply
    # by the centre of each grid QUAD (grid_tris emits its two triangles in a row), so the edge is clean, not saw-toothed
    sq = s[T].mean(1).reshape(-1, 2).mean(1); zq = zr[T].mean(1).reshape(-1, 2).mean(1)
    tg = np.repeat(sq < 2.45, 2)       # the whole nose: hs_glass carries both the canopy and the hull paint below its sill
    UVg = np.stack([s / 2.6, th / (2 * np.pi)], -1)
    return (P, N, UV, T[~tg]), (P, N, UVg, T[tg])
def fuselage_parts(sa, sb, n, d, glass=True, inner=True):
    g, S = fuse(sa, sb, n)
    if glass:
        a, b = split_glass(g, S); tag(d, 'coop_hs_fuse', a); tag(d, 'coop_hs_glass', b)
    else:
        tag(d, 'coop_hs_fuse', g)
    if inner:
        gi, _ = fuse(sa, sb, n, 0.965, inward=True); P, N, UV, T = gi
        tag(d, 'coop_hs_inner', (P, N, np.stack([UV[:, 0] * 12, UV[:, 1] * 4], -1), T))

def wing_parts(d, ys, jag_at=None, tipcap=None, rootcap=None):
    g = wing(ys, jag_at); tag(d, 'coop_hs_wing', g)
    P = g[0].reshape(len(ys), -1, 3)
    for which, sh in ((tipcap, 'coop_hs_wing'), (rootcap, 'coop_hs_wood')):
        if which is None: continue
        loop = P[which]; c = loop.mean(0); n = np.array([0, np.sign(c[1] - P[1 if which == 0 else -2].mean(0)[1]) or 1.0, 0])
        uvs = np.full((len(loop), 2), 0.5) if sh == 'coop_hs_wood' else g[2].reshape(len(ys), -1, 2)[which]
        tag(d, sh, cap(loop, c, uvs.mean(0) if sh != 'coop_hs_wood' else np.array([0.5, 0.5]), uvs, n))

def write(name, groups, desc, pivot):
    md = W + r"\models\static\coop_hs"; os.makedirs(md, exist_ok=True); S = []; A = []
    for m, G in groups.items():
        tc = []
        for P, N, UV, T in G:
            P = P - pivot
            for t in T:
                c = [(0, P[i], N[i], UV[i]) for i in t]; cr = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
                if np.dot(cr, N[t[0]] + N[t[1]] + N[t[2]]) > 0: c = [c[0], c[2], c[1]]
                tc.append(c); A += [P[i] for i in t]
        for nm, tr, vs in skx.split_surfaces(m.lower().replace('coop_', '') + '_', tc): S.append((nm, tr, vs, m))
    A = np.array(A); lo, hi = A.min(0), A.max(0); assert len(S) <= 31, len(S)
    open(os.path.join(md, name + '.skd'), 'wb').write(skx.build_skd(name, [('origin', 'worldbone')], [s[:3] for s in S]))
    open(os.path.join(md, name + '.skc'), 'wb').write(skx.build_skc(['origin rot', 'origin pos'], [[(0, 0, 0, 1), (0, 0, 0, 0)]], .05, lo, hi,
                                                                    float(np.linalg.norm(np.maximum(abs(lo), abs(hi))))))
    t = "TIKI\n// HZM coop [ground set pieces 2026-12-15] t1l1: %s. Own-made, GENERATED by docs/tools/t1l1_housecrash/mkhorsa.py\nsetup\n{\n\tscale 1.0\n\tpath models/static/coop_hs\n\tskelmodel %s.skd\n" % (desc, name)
    for s in S: t += "\tsurface %s shader %s\n" % (s[0], s[3])
    t += "}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname scriptmodel\n\t\tnotsolid\n\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n" % name
    open(W + r"\models\static\%s.tik" % name, 'w', newline='\n').write(t)
    print(name, len(S), sum(len(s[1]) for s in S), lo.round(), hi.round())
    return lo, hi

def centroid(d):
    A = np.vstack([g[0] for G in d.values() for g in G]); return (A.min(0) + A.max(0)) / 2

# ---------------------------------------------------------------- break detail
# [review 2026-12-15] breaks are not sawn tubes: torn ply flaps hanging off the edge, broken stringers and a former sticking
# out, the cabin floor torn ragged and bent down, splintered spars and ribs out of the torn wing roots.
SHAT = np.array([-1.0, 0, 0])            # +s in model space
def radial(th): return np.array([0 * th + 0, np.sin(th), np.cos(th)]).T
def woodtube(d, a, b, r):
    P, N, UV, T = tube(a, b, r); tag(d, 'coop_hs_wood', (P, N, np.full((len(P), 2), 0.5), T))
def flap(d, s_edge, i, sign, L, droop, rg):
    # a torn ply panel still hanging on at the edge between ring vertices i and i+2
    j = min(i + 2, NT)
    h0 = ring_pt(np.array(s_edge[i]), np.array(TH[i])); h1 = ring_pt(np.array(s_edge[j]), np.array(TH[j]))
    th = (TH[i] + TH[j]) / 2; ro = np.array([0, np.sin(th), np.cos(th)])
    dv = SHAT * sign * math.cos(droop) + ro * math.sin(droop) * 0.6 + np.array([0, 0, -1.0]) * math.sin(droop) * 0.8
    dv /= np.linalg.norm(dv)
    tw = rg.uniform(-0.25, 0.25)
    f0 = h0 + dv * L * M; f1 = h1 + (dv + ro * tw) / np.linalg.norm(dv + ro * tw) * L * 0.8 * M
    P = np.array([h0, h1, f1, f0]); n = np.cross(h1 - h0, f0 - h0); n /= np.linalg.norm(n) + 1e-9
    if np.dot(n, ro) < 0: n = -n
    s0 = s_edge[i]; uv = np.array([[s0 / LEN, TH[i] / (2 * np.pi)], [s0 / LEN, TH[j] / (2 * np.pi)],
                                   [(s0 + sign * L) / LEN, TH[j] / (2 * np.pi)], [(s0 + sign * L) / LEN, TH[i] / (2 * np.pi)]])
    T = np.array([(0, 1, 2), (0, 2, 3)])
    tag(d, 'coop_hs_fuse', (P + n * 0.3, np.tile(n, (4, 1)), uv, T))
    tag(d, 'coop_hs_inner', (P - n * 0.3, np.tile(-n, (4, 1)), uv * 8, T))
def stringers(d, s_edge, sign, n, rg):
    for i in rg.choice(np.arange(NT), n, replace=False):
        th = TH[i]; ro = np.array([0, np.sin(th), np.cos(th)])
        a = ring_pt(np.array(s_edge[i] - sign * 0.25), np.array(th), 0.975)
        b = a + SHAT * sign * rg.uniform(0.2, 0.5) * M + ro * rg.uniform(-0.05, 0.12) * M
        c = b + SHAT * sign * rg.uniform(0.1, 0.45) * M + ro * rg.uniform(-0.2, 0.3) * M + np.array([0, 0, -1]) * rg.uniform(0, 0.25) * M
        woodtube(d, a, b, 0.028 * M); woodtube(d, b, c, 0.024 * M)
def former(d, s_edge, sign, rg):
    sf = float(np.mean(s_edge)) - sign * 0.18
    t0 = rg.uniform(0, 2 * np.pi); span = rg.uniform(3.4, 4.6); k = 12
    pts = [ring_pt(np.array(sf), np.array(t0 + span * q / k), 0.955) for q in range(k + 1)]
    for q in range(k): woodtube(d, pts[q], pts[q + 1], 0.04 * M)
    th = t0 + span; ro = np.array([0, np.sin(th), np.cos(th)])
    woodtube(d, pts[-1], pts[-1] + SHAT * sign * 0.45 * M - ro * 0.35 * M, 0.035 * M)     # its broken end, bent in
def floor(d, sa, sb, rg, rag_a=0, rag_b=0):
    # the cabin floor, ply on bearers; a broken end tears ragged and the boards bend down
    ny = 7; ns = 12
    ss = np.linspace(sa, sb, ns)
    P = np.zeros((ns, ny, 3))
    for i, s in enumerate(ss):
        r = rad(s); zf = (zc(s) - 0.62 * r); w = 0.80 * r
        for j, f in enumerate(np.linspace(-1, 1, ny)):
            P[i, j] = (xm(s), f * w * M, zf * M)
    for rag, i0, sg in ((rag_a, 0, -1), (rag_b, ns - 1, 1)):
        if not rag: continue
        ext = rg.uniform(-0.3, 0.5, ny)
        P[i0, :, 0] += -sg * ext * M
        P[i0, :, 2] -= np.clip(ext, 0, None) * rg.uniform(0.3, 0.9, ny) * M
    UV = np.stack([np.repeat(np.linspace(0, 4, ns)[:, None], ny, 1), np.repeat(np.linspace(0, 1, ny)[None], ns, 0)], -1)
    tag(d, 'coop_hs_wood', grid(P, UV, P + np.array([0, 0, -10.0])))
def break_detail(d, s_edge, sign, seed, flaps=3):
    rg = np.random.default_rng(seed)
    stringers(d, s_edge, sign, 7, rg)
    former(d, s_edge, sign, rg)
    for i in rg.choice(np.arange(2, NT - 4), flaps, replace=False):
        flap(d, s_edge, int(i), sign, rg.uniform(0.35, 0.8), math.radians(rg.uniform(25, 80)), rg)
def wing_root_detail(d, ys_edge, sd, jag_off, out_sign, seed):
    # splintered spars and ribs out of a torn wing edge at |y| = ys_edge; out_sign: +1 = they stick out toward +|y|
    rg = np.random.default_rng(seed)
    y = ys_edge * sd; c = wing_chord(y); le = wing_le(y); z = wing_z(y)
    for xcs, rr in ((0.25, 0.07), (0.62, 0.05)):
        a = np.array([xm(le + xcs * c), y * M, z * M + 0.05 * M])
        b = a + np.array([rg.uniform(-0.1, 0.1), sd * out_sign * rg.uniform(0.3, 0.7), rg.uniform(-0.15, 0.05)]) * M
        woodtube(d, a, b, rr * M)
        woodtube(d, b, b + np.array([rg.uniform(-0.15, 0.15), sd * out_sign * rg.uniform(0.1, 0.3), rg.uniform(-0.2, 0.1)]) * M, rr * 0.6 * M)
    for q in range(3):
        xa = rg.uniform(0.1, 0.8)
        a = np.array([xm(le + xa * c), y * M, z * M]); b = a + np.array([rg.uniform(-0.4, 0.4), sd * out_sign * rg.uniform(0.15, 0.4), rg.uniform(-0.2, 0.2)]) * M
        woodtube(d, a, b, 0.025 * M)
    # a strip of the upper skin peeled back
    xa = rg.uniform(0.3, 0.6)
    p0 = np.array([xm(le + xa * c), y * M, (z + 0.2) * M]); p1 = np.array([xm(le + (xa + 0.18) * c), y * M, (z + 0.2) * M])
    up = np.array([0, sd * out_sign * 0.45, 0.45]) * M
    P = np.array([p0, p1, p1 + up * 1.1, p0 + up]); n = np.cross(p1 - p0, up); n /= np.linalg.norm(n)
    uv = np.array([[0.5, 0.2], [0.52, 0.2], [0.52, 0.25], [0.5, 0.25]])
    T = np.array([(0, 1, 2), (0, 2, 3)])
    tag(d, 'coop_hs_wing', (P + n * 0.3, np.tile(n, (4, 1)), uv, T)); tag(d, 'coop_hs_wood', (P - n * 0.3, np.tile(-n, (4, 1)), uv, T))

PIV = {}
WSTA = [1.3, 4.5, 8.0, 11.0, 12.6, HS]
# fly: the intact glider
d = {}
fuselage_parts(0.0, LEN, 64, d)
floor(d, 0.6, 13.5, np.random.default_rng(1))
for sd in (1, -1):
    wing_parts(d, [sd * y for y in [0] + WSTA], tipcap=len(WSTA))
tag(d, 'coop_hs_tail', tailplane(list(np.linspace(-3.9, 3.9, 9))))
tag(d, 'coop_hs_tail', (lambda g: (g[0], g[1], np.stack([0.5 + g[2][:, 0] * 0.5, g[2][:, 1]], -1), g[3]))(fin(list(np.linspace(0, FIN_H, 8)))))
for g in gear(): tag(d, 'coop_hs_fuse', g)
PIV['fly'] = np.zeros(3)
write('coop_hs_fly', d, 'the Horsa assault glider, intact, in flight', PIV['fly'])

# nosei: the cockpit still whole, for the slide (the crushed one takes over when it hits the trees)
d = {}
fuselage_parts(0.0, BRK_A, 18, d)
tag(d, 'coop_hs_wood', band(BRK_A))
PIV['nosei'] = centroid(d)
write('coop_hs_nosei', d, 'the Horsa\'s cockpit nose, whole (the slide, before it hits)', PIV['nosei'])

# nose: the cockpit, crumpled and flattened back, its frame bent, the glazing nearly all gone; its shape still a Horsa nose.
# Smooth deformation only (no per-vertex noise): folded back to ~65 % of its length, the front pushed down and a little
# right, and a few broad dents where it hit
DENTS = [((0.6, 2.95), 0.55, 0.28), ((1.5, -2.7), 0.5, 0.22), ((0.5, 0.3), 0.55, 0.30), ((1.2, -0.9), 0.6, 0.22), ((0.9, 1.6), 0.5, 0.18), ((1.9, 0.4), 0.6, 0.15), ((0.3, -2.4), 0.5, 0.2)]
def crush(P):
    P = P.copy(); s = S0 - P[:, 0] / M
    f = np.clip((2.9 - s) / 2.9, 0, 1)
    y = P[:, 1] / M; z = P[:, 2] / M - zc(np.clip(s, 0, LEN)); th = np.arctan2(y, z)
    rr = np.sqrt(y * y + z * z)
    for (sc, thc), rd, dp in DENTS:
        g = np.exp(-(((s - sc) / rd) ** 2 + ((np.angle(np.exp(1j * (th - thc))) * 1.2) / rd) ** 2))
        k = 1 - dp * g / np.maximum(rr, 0.2)
        y = y * np.where(rr > 0.05, k, 1); z = z * np.where(rr > 0.05, k, 1)
    P[:, 1] = y * M; P[:, 2] = (z + zc(np.clip(s, 0, LEN))) * M
    P[:, 0] = xm(np.where(s < 2.9, 2.9 - (2.9 - s) * (0.65 - 0.08 * f), s))
    P[:, 2] -= (f ** 1.6) * 0.38 * M
    P[:, 1] -= (f ** 2) * 0.16 * M
    return P
d = {}
fuselage_parts(0.0, BRK_A, 18, d)
tag(d, 'coop_hs_wood', band(BRK_A))
floor(d, 0.6, float(np.mean(BRK_A)), np.random.default_rng(5), rag_b=1)
r = np.random.default_rng(21)
for sh in list(d):
    out = []
    for P, N, UV, T in d[sh]:
        Q = crush(P)
        if sh == 'coop_hs_glass':
            # only the canopy loses its panes (8 % kept); the hull paint below the sill (same texture) stays whole
            ss = UV[:, 0] * 2.6; tt = UV[:, 1] * 2 * np.pi; cc = np.cos(tt)
            zv = cc * rad(ss) + 0.24 * np.exp(-((ss - 1.25) / 0.8) ** 2) * np.clip(cc, 0, 1) ** 2 + zc(ss)
            canopy = zv[T].mean(1) > 0.42
            T = T[~canopy | (r.random(len(T)) < 0.08)]
        out.append((Q, N, UV, T))
    d[sh] = out
# the glazing frame, bent with the nose: hoops round it and bars along it, some broken out
fr = {}
for sh in (2.25, 1.75, 1.25, 0.8, 0.4):
    k = 10; ths = np.linspace(-1.65, 1.65, k + 1)
    pts = [ring_pt(np.array(sh), np.array(t), 1.01 - (r.random() < 0.35) * r.uniform(0.12, 0.32)) for t in ths]   # [review] some bent in
    for q in range(k):
        if r.random() < 0.18: continue
        woodtube(fr, pts[q], pts[q + 1], 0.035 * M)
for t in (-1.2, -0.6, 0.0, 0.6, 1.2):
    ss = np.linspace(0.2, 2.3, 7)
    pts = [ring_pt(np.array(s_), np.array(t), 1.01 - (r.random() < 0.3) * r.uniform(0.1, 0.28)) for s_ in ss]
    for q in range(6):
        if r.random() < 0.2: continue
        woodtube(fr, pts[q], pts[q + 1], 0.03 * M)
d['coop_hs_wood'] = d.get('coop_hs_wood', []) + [(crush(P), N, UV, T) for P, N, UV, T in fr['coop_hs_wood']]
break_detail(d, BRK_A, +1, 101, flaps=2)
PIV['nose'] = centroid(d)
write('coop_hs_nose', d, 'the Horsa\'s crushed cockpit nose', PIV['nose'])

# body: centre fuselage, wing centre section, no gear (sheared), both ends broken
d = {}
fuselage_parts(BRK_A, BRK_B, 44, d, glass=False)
tag(d, 'coop_hs_wood', band(BRK_A, False)); tag(d, 'coop_hs_wood', band(BRK_B))
floor(d, float(np.mean(BRK_A)), float(np.mean(BRK_B)), np.random.default_rng(6), rag_a=1, rag_b=1)
break_detail(d, BRK_A, -1, 102); break_detail(d, BRK_B, +1, 103, flaps=4)
WJ = jag(NA + 1, 0.45, 31); WJ[-1] = WJ[0]
for sd in (1, -1):
    wing_parts(d, [sd * y for y in [0, 1.3, 4.5]], jag_at=(2, WJ * sd), rootcap=2)
    wing_root_detail(d, 4.5, sd, WJ, +1, 200 + sd)
for sd in (1, -1):
    P, N, UV, T = tube((xm(7.4), sd * 1.05 * M, -0.85 * M), (xm(8.6), sd * 1.5 * M, -1.15 * M), 0.08 * M); tag(d, 'coop_hs_fuse', (P, N, UV, T))
PIV['body'] = centroid(d)
write('coop_hs_body', d, 'the Horsa\'s centre fuselage and wing centre section', PIV['body'])

# tail: rear fuselage from the break, tailplane, fin
d = {}
fuselage_parts(BRK_B, LEN, 24, d, glass=False)
tag(d, 'coop_hs_wood', band(BRK_B, False))
floor(d, float(np.mean(BRK_B)), 15.5, np.random.default_rng(7), rag_a=1)
break_detail(d, BRK_B, -1, 104, flaps=3)
tag(d, 'coop_hs_tail', tailplane(list(np.linspace(-3.9, 3.9, 9))))
tag(d, 'coop_hs_tail', (lambda g: (g[0], g[1], np.stack([0.5 + g[2][:, 0] * 0.5, g[2][:, 1]], -1), g[3]))(fin(list(np.linspace(0, FIN_H, 8)))))
PIV['tail'] = centroid(d)
write('coop_hs_tail', d, 'the Horsa\'s rear fuselage and tail, broken off', PIV['tail'])

# the outer wings, torn off at the trees
for nm, sd in (('wingl', 1), ('wingr', -1)):
    d = {}
    wing_parts(d, [sd * y for y in WSTA[1:]], jag_at=(0, WJ * sd), tipcap=len(WSTA) - 2, rootcap=0)
    wing_root_detail(d, 4.5, sd, WJ, -1, 300 + sd)
    PIV[nm] = centroid(d)
    write('coop_hs_' + nm, d, 'the Horsa\'s outer %s wing, torn off' % ('left' if sd > 0 else 'right'), PIV[nm])

# [user 2026-12-15 "it lands and then its parts fall off"] the pieces it sheds WHILE it crashes:
# the three undercarriage legs (fixed tricycle gear, REFERENCES.md) that collapse at touchdown and fly off,
G = gear()   # nose: tube + wheel(3); then sd -1 (right): 3 tubes + wheel(3); then sd +1 (left)
for nm, idx in (('gearn', range(0, 4)), ('gearr', range(4, 10)), ('gearl', range(10, 16))):
    d = {}
    for i in idx: tag(d, 'coop_hs_fuse', G[i])
    PIV[nm] = centroid(d)
    write('coop_hs_' + nm, d, 'a Horsa undercarriage leg, torn off at touchdown', PIV[nm])
# plywood skin panels torn out of the belly and sides along the slide (painted outside, bare ply inside, ragged edges),
def plypatch(s0, s1, t0, t1, seed):
    r = np.random.default_rng(seed); nu = nv = 6
    iu = np.arange(nu)[:, None]; iv = np.arange(nv)[None, :]
    S = np.linspace(s0, s1, nu)[:, None] * np.ones((1, nv)); T = np.ones((nu, 1)) * np.linspace(t0, t1, nv)[None, :]
    S = S + r.uniform(-0.14, 0.14, S.shape) * ((iu == 0) | (iu == nu - 1)) + r.uniform(-0.05, 0.05, S.shape)
    T = T + r.uniform(-0.10, 0.10, T.shape) * ((iv == 0) | (iv == nv - 1))
    Po = ring_pt(S, T, 1.0); Pi = ring_pt(S, T, 0.975)
    ref = np.stack([xm(S), 0 * S, zc(S) * M], -1)
    UV = np.stack([S / LEN, T / (2 * np.pi)], -1)
    d = {}; tag(d, 'coop_hs_fuse', grid(Po, UV, ref)); tag(d, 'coop_hs_wood', grid(Pi, UV * 4, ref, inward=True))
    return d
for i, (s0, s1, t0, t1) in enumerate(((6.0, 7.0, 2.55, 3.15), (9.2, 10.1, 1.75, 2.30), (11.8, 12.9, 3.30, 3.85), (8.0, 8.8, 4.15, 4.70)), 1):
    d = plypatch(s0, s1, t0, t1, 500 + i)
    PIV['ply%d' % i] = centroid(d)
    write('coop_hs_ply%d' % i, d, 'a torn-out plywood panel of the Horsa\'s skin', PIV['ply%d' % i])
# and one length of the furrow its belly ploughs (laid behind it piece by piece: the furrow grows as it goes; the house
# crash's own ploughed-earth shader and cross profile, docs/tools/t1l1_housecrash/mkchunks.py)
PROF = [(-118, -3), (-92, 9), (-70, 21), (-52, 10), (-24, 2.6), (0, 3.4), (24, 2.6), (52, 11), (72, 22), (94, 8), (120, -3)]
r = np.random.default_rng(77); xs = np.linspace(-90, 90, 8)
P = np.zeros((len(xs), len(PROF), 3)); UV = np.zeros((len(xs), len(PROF), 2))
for i, x in enumerate(xs):
    e = 0.75 + 0.25 * np.cos(np.pi * x / 90) ** 2
    for j, (o, h) in enumerate(PROF):
        k = 0.7 + 0.6 * r.random()
        P[i, j] = (x, o * (0.9 + 0.2 * r.random()), (h * k * e if h > 0 else h))
        UV[i, j] = (o / 128 + 0.5, (x + 90) / 170)
d = {}; tag(d, 'coop_hc_furrow', grid(P, UV, P + np.array([0, 0, -1000.0])))
write('coop_hs_fur', d, 'a length of the furrow the Horsa\'s belly ploughs', np.zeros(3))

L = ["// HZM coop [ground set pieces 2026-12-15] GENERATED by docs/tools/t1l1_housecrash/mkhorsa.py - do not hand-edit.",
     "// each wreck piece's pivot in the intact glider's model space (coop_hs_fly: +x nose, +y left, z up)", "main:"]
for k, v in PIV.items(): L.append("\tlevel.hsPiv[\"%s\"] = ( %.1f %.1f %.1f )" % (k, v[0], v[1], v[2]))
L.append("end\n")
open(W + r"\gags\coop_t1l1_horsa_table.scr", "w", newline="\n").write("\n".join(L))
print(PIV)
