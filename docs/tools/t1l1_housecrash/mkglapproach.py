"""mkglapproach.py: the gliders' approach out of the sky (coordinator for the user 2026-12-15: "a real approach in sight from the
sky"; user 2026-12-19: "it does turns that seem unrealistic" / "as long as that glider doesnt perfectly turn"). Each track
is laid backward from its fixed end and FLOWN (see flown()): an eased, varying turn rate, the bank following it, small
track corrections, a crab kicked out at the end, gust roll and pitch corrections.
  Horsa  (objective 3) released in the east, a long straight glide west along y ~6900 (the north sky wall at ~7680 bounds
         it), ONE ~90 deg left turn onto the final south on x -4100, over the 670 u pine and the thatched roof east of the line,
         a full-flap descent onto the field and the wing strike: ends on coop_t1l1_glider.scr::crash phase B (level.hsJY 4150).
         Was (.107): a full orbit, then a constant-rate 180 at ~80 deg/s.
  Waco   (hold 1) released high in the north-west corner, a straight descent south-east over the north field, ONE gentle
         ~22 deg left turn onto the final east along y 5900, over the row and the pine, then down to the tree strike: ends where
         coop_t1l1_waco.scr::play's glide reaches x -2440 (level.wcJX). Was (.107): west along y 7100 and a 180 deg turn of
         radius 600 by the west sky wall.
Every sample is traced (centre and the high-wing tips: no sky wall, terrain or brush between samples), kept 250 u over the
ground (less in the last second) and clear of the trees a trace cannot see (the card pines are not solid; the static
commontrees are render-only): cone crowns, 100 u over the top, except each glider's designed strike.
Writes gags/coop_t1l1_glider_approach.scr in this repo. Run: python mkglapproach.py"""
import math, sys, os, numpy as np
sys.path.insert(0, r"H:\hzm_work\wt_t1l1crash\docs\tools\t1l1_housecrash")
from bspgeo import B
import choreo as C
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); DT = .05

def trees():
    """(x, y, top z, radius) of every tree a trace cannot see: the card pines (gen_t1l1_trees.card_trees) and the static
    commontrees / bushes of lump 25"""
    import struct
    sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools")
    import gen_t1l1_trees as G
    out = [(x, y, z + h, max(w, 200.) / 2, h) for x, y, z, h, w in G.card_trees(B.b, B.shaders)[2]]
    o, n = struct.unpack_from("<ii", B.b, 12 + 25 * 8)
    hc, wc = G.tree_height("commontree"), G.tree_width("commontree")
    for i in range(n // 164):
        m, x, y, z, _, _, _, sc, _, _ = struct.unpack_from("<128s3f3ffii", B.b, o + i * 164)
        m = m.split(b"\0")[0].decode().lower()
        if "tree_commontree" in m: out.append((x, y, z + hc * sc, wc * sc / 2, hc * sc))
        elif "bush" in m: out.append((x, y, z + 160 * sc, 120 * sc, 160 * sc))
    return out

def treehit(q):
    """the tree a point is inside of (+ 60 u sideways / 100 u over the top), or None. A crown is a cone: full radius
    from 70 % of the height down, narrowing to the top"""
    for tx, ty, tz, tr, th in TREES:
        if q[2] > tz + 100 or q[2] < tz - th: continue
        r = tr * min(1., (tz + 100 - q[2]) / (0.7 * th + 100))
        if math.hypot(q[0] - tx, q[1] - ty) < r + 60: return (tx, ty, tz, tr)
    return None
TREES = None

TREES = trees()

# ----------------------------------------------------------------------------------------------------------------------
# [user 2026-12-19 "as long as that glider doesnt perfectly turn... thats unrealistic"] FLOWN, not drawn: both gliders.
# A track is laid BACKWARD from its fixed end (the strike / the hand-over to the script's own crash), so the end pose is
# exact whatever the noise does upstream:
#   * the turn's rate varies: it eases in and out (rate ~ sin^0.7, ~1-1.5 s each side) and the pilot tightens and eases it
#     once in the middle; the bank follows the smoothed rate (a ~0.35 s lag the pilot leads), so it rolls in and out
#   * the track wanders a little (small heading corrections, ~1-2 deg, slow) - the final drifts and is corrected
#   * the nose is not on the track: a crab into the wind on the final that the pilot kicks out just before the end, and a
#     slow yaw wobble; a gust roll (three slow sines, ~2 deg) and small pitch corrections; the final settles (a shallow sink
#     and recover); everything tapers to the end pose
# Deterministic (fixed phases): the generated file is reproducible.
# ----------------------------------------------------------------------------------------------------------------------
def gust(t, a, f, ph):
    return sum(ai * math.sin(2 * math.pi * fi * t + p) for ai, fi, p in zip(a, f, ph))

def lay(end, hE, segs, wander, step=4.):
    """backward from end (x, y) with heading hE: segs (FORWARD order) [('S', L) | ('T', L, dh, ph)]; returns the forward
    list of (x, y, track heading) every `step` u. A 'T' turns dh deg (+ = left) over L, its rate eased (sin^0.7) with a
    mid-turn tighten/ease (phase ph). wander = (amp deg, wavelength u, phase): slow track corrections, none at the end"""
    tot = sum(s[1] for s in segs)
    def hdg(s):                       # forward track heading at arc length s (0 = the start)
        h = hE; d = tot
        for sg in reversed(segs):
            d -= sg[1]
            if s >= d:
                if sg[0] == 'T':
                    u = (s - d) / sg[1]
                    h -= sg[2] * (1 - TF(u, sg[3]))
                return h
            if sg[0] == 'T': h -= sg[2]
        return h
    a, lam, ph = wander
    P = [np.array(end, float)]; S = [tot]
    s = tot
    while s > 0:
        ds = min(step, s); s -= ds
        dEnd = tot - s
        w = a * math.sin(2 * math.pi * s / lam + ph) * min(1., dEnd / 900.)     # no wander in the last ~900 u
        h = math.radians(hdg(s + ds / 2) + w)
        P.append(P[-1] - ds * np.array((math.cos(h), math.sin(h)))); S.append(s)
    P = P[::-1]; S = S[::-1]
    out = []
    for i in range(len(P)):
        if i + 1 < len(P): d = P[i + 1] - P[i]
        else: d = P[i] - P[i - 1]
        out.append((P[i][0], P[i][1], math.degrees(math.atan2(d[1], d[0]))))
    return np.array(S), out, hdg

_TFc = {}
def TF(u, ph):
    """fraction of a turn done at u (0..1): integral of rate ~ sin(pi u)^0.7 * (1 + 0.22 sin(2 pi 1.3 u + ph)), normalised"""
    k = round(ph, 3)
    if k not in _TFc:
        g = np.linspace(0, 1, 2001); r = np.sin(np.pi * g) ** .7 * (1 + .22 * np.sin(2 * np.pi * 1.3 * g + ph))
        c = np.concatenate(([0], np.cumsum((r[1:] + r[:-1]) / 2))); _TFc[k] = (g, c / c[-1])
    g, c = _TFc[k]
    return float(np.interp(u, g, c))

def flown(name, end, hE, segs, wander, Vs, zk, endpose, span, seed, crab=0., crabT=(1.6, .45), bcap=24., bk=.55,
          tau=.35, lead=.2, settle=0., exempt=(), wingz=90., clear_ground=250., low_tail=1.):
    """Vs(s, tot) -> speed; zk = [(s or -d, z)] PCHIP knots (negative = distance before the end); endpose = (pitch, yaw, roll)
    exactly at the end. crab: deg the nose sits off the track on the final, eased in over crabT[0] s and kicked out over
    the last crabT[1] s. Checks as before: traces at the centre and the wing tips (high wing: wingz), ground clearance,
    every tree the trace cannot see (cone crowns) except `exempt` (the designed strike)."""
    from scipy.interpolate import PchipInterpolator
    rng = np.random.default_rng(seed); ph = rng.uniform(0, 2 * math.pi, 9)
    Sd, trk, hdg = lay(end, hE, segs, wander)
    tot = Sd[-1]
    # resample in time: s(t) from the speed profile
    S = [0.]
    while S[-1] < tot: S.append(S[-1] + Vs(S[-1], tot) * DT)
    # every step a full 0.05 s: the overshoot is spread over the track (a <2 % slower glide), so the last step is not a
    # short one (a one-frame stall at the hand-over)
    S = np.array(S) * (tot / S[-1]); n = len(S) - 1; T = n * DT
    X = np.interp(S, Sd, [p[0] for p in trk]); Y = np.interp(S, Sd, [p[1] for p in trk])
    Hs = np.degrees(np.unwrap(np.radians([p[2] for p in trk]))); H = np.interp(S, Sd, Hs)
    ks = [k if k >= 0 else tot + k for k, _ in zk]
    zf = PchipInterpolator(ks, [z for _, z in zk]); Z = zf(S); dZ = zf.derivative()(S)
    t = np.arange(n + 1) * DT; tau_end = T - t
    # settle: a shallow sink and recover on the final, none in the last 0.4 s
    if settle: Z = Z - settle * np.sin(np.clip((tau_end - .4) / 1.6, 0, 1) * math.pi) ** 2
    # bank from the turn rate: smoothed (first order, both ways = no phase shift) then led by `lead` s
    rate = np.gradient(H, DT)
    a = DT / (tau + DT); sm = rate.copy()
    for i in range(1, n + 1): sm[i] = sm[i - 1] + a * (rate[i] - sm[i - 1])
    for i in range(n - 1, -1, -1): sm[i] = sm[i + 1] + a * (sm[i] - sm[i + 1])
    L = int(round(lead / DT)); sm = np.concatenate((sm[L:], np.full(L, sm[-1]))) if L else sm
    pe, ye, re = endpose
    # the nose off the track: the crab (eased in over crabT[0] s once the final is straight, kicked out over the last
    # crabT[1] s) and a slow yaw wobble
    fin = np.array([1. if abs(hdg(s) - hE) < .5 else 0. for s in S])
    k = max(1, int(crabT[0] / DT)); ker = np.hanning(2 * k + 1); ker /= ker.sum()
    crs = crab * np.convolve(np.pad(fin, k, mode='edge'), ker, mode='valid') * np.minimum(1., tau_end / crabT[1])
    out = []
    for i in range(n + 1):
        x, y, z = X[i], Y[i], Z[i]; te = tau_end[i]
        fade = min(1., te / .5)                              # everything noisy lands on the end pose
        land = max(0., 1. - te / .35)
        bmax = math.degrees(math.asin(max(0., min(1., (z - C.gz(x, y) - 175) / span))))
        bank = -max(-bcap, min(bcap, bk * sm[i])); bank = max(-bmax, min(bmax, bank))
        roll = bank + gust(t[i], (1.7, .9, .35), (.42, 1.05, 2.3), ph[0:3]) * fade
        roll = roll * (1 - land) + re * land
        yaw = H[i] + crs[i] + gust(t[i], (.8, .4), (.33, .9), ph[3:5]) * fade
        pit = math.degrees(math.atan2(-dZ[i], 1.)) * .85 + 1.5 + gust(t[i], (.9, .45), (.28, .75), ph[5:7]) * fade
        pit = pit * (1 - land) + pe * land
        out.append(((x, y, z), (pit, yaw, roll)))
    out[-1] = (tuple(end) + (Z[-1],), (pe, ye, re))
    for i, ((x, y, z), (pt, yw, rl)) in enumerate(out):
        g = C.gz(x, y)
        assert z > g + (clear_ground if T - i * DT > low_tail else 85), (name, i, x, y, z, g)
        M = C.axis((pt, yw, rl))
        if i:
            for off_ in (0, span, -span):
                o = np.array((0., off_, wingz if off_ else 0.))
                q0 = np.array(out[i - 1][0]) + C.axis(out[i - 1][1]) @ o
                q1 = np.array(out[i][0]) + M @ o
                tr = B.trace(tuple(q0), tuple(q1))
                assert tr is None, (name, i, off_, tuple(q0), tuple(q1), tr and B.shaders[tr[2]][0])
        if i < n:
            for off_ in (0, span, -span, span / 2, -span / 2):
                q = np.array((x, y, z)) + M @ np.array((0., off_, wingz if off_ else 0.))
                th = treehit(q)
                if th and not any(math.hypot(th[0] - ex[0], th[1] - ex[1]) < 120 for ex in exempt):
                    raise AssertionError((name, i, 'tree', off_, tuple(q), th))
    yawrate = np.gradient(np.degrees(np.unwrap(np.radians([o[1][1] for o in out]))), DT)
    steep = max(math.degrees(math.atan2(out[i][0][2] - out[i + 1][0][2], math.dist(out[i][0][:2], out[i + 1][0][:2]) + 1e-6)) for i in range(n))
    print(name, n, "steps, %.2f s; start %s; max bank %.1f; turn rate max %.1f mean-in-turn %.1f deg/s; steepest %.1f; end %s" % (
        T, tuple(round(c) for c in out[0][0]), max(abs(o[1][2]) for o in out), max(abs(yawrate)),
        np.mean(np.abs(rate[np.abs(rate) > 5])) if (np.abs(rate) > 5).any() else 0, steep, tuple(round(c, 1) for c in out[-1][0])))
    return out

# --- the Horsa (objective 3): ends on glider.scr::crash phase B ( -4100 4150 gS+200 ), ( 2 270 0 ), 1500 u/s ---------------
gS = C.gz(-4100, 4150)
HL = dict(Lf=1380., Lt=2250., Ls=None)
def horsa_segs(Lf, Lt, Ls): return [('S', Ls), ('T', Lt, 90., 1.1), ('S', Lf)]
# the straight leg's length: from the end of the turn back east to x 3250
def horsa_fit():
    Lf, Lt = HL['Lf'], HL['Lt']
    Sd, trk, _ = lay((-4100, 4150), 270., horsa_segs(Lf, Lt, 10.), (1.6, 2600., .7))
    x0, y0, _ = trk[0]
    return Lf, Lt, 3250. - x0, y0
Lf, Lt, Ls, yL = horsa_fit()
print("horsa straight leg y %.0f, length %.0f" % (yL, Ls))
def hV(s, tot):                      # 1300 on the long leg, bleeding to 1200 in the turn, 1500 by the strike (it noses down)
    f = s / tot; tA = (Ls) / tot; tB = (Ls + Lt) / tot
    if f < tA: return 1300. - 100. * (f / tA) ** 2
    if f < tB: return 1200.
    u = (f - tB) / (1 - tB); return 1200. + 300. * u * u * (3 - 2 * u)
hs = flown('horsa', (-4100., 4150.), 270., horsa_segs(Lf, Lt, Ls), (1.6, 2600., .7), hV,
           [(0., -4950.), (Ls - 300., -5900.), (-(5323. - 4150.), -6350.), (-(5050. - 4150.), -6440.), (-260., gS + 230.), (-0.001, gS + 200.)],
           (2., 270., 0.), 660., 19, crab=-3.5, settle=0., exempt=((-3500, 4097),))
HJY = 4150.

# --- the Waco (hold 1): ends where coop_t1l1_waco.scr::play's glide reaches x -2440 (the left wing into the tree at
# ( -2412 6312 )), on its analytic pose: y 5900, z gT + 91 + 1100 u^2, 1800 u/s, ( 4u 0 3 sin(90 t) ) -----------------------
gT = C.gz(-2250, 5900); taW = 7250 / 1800.; WJX = -2440.; tWJ = (WJX + 9500) / 1800.; uWJ = 1 - tWJ / taW
zWJ = gT + 91 + 1100 * uWJ * uWJ
# released high in the north-west corner, a long straight descent south-east over the north field, ONE gentle left turn
# (~22 deg) onto the final east along y 5900, high enough over the tree row south of y 6500 (the old glide put its left
# wing through the crown at ( -3981 6480 ) and its right through the 670 u pine at ( -3945 5323 ): it clears both, then drops - 'overshot to clear unexpected trees'), a crabbed final that drifts and settles, the wing into the tree
WL = dict(Lf=900., Lt=1400., dh=22.)
def waco_segs(Ls): return [('S', Ls), ('T', WL['Lt'], WL['dh'], 2.3), ('S', WL['Lf'])]
Sd, trk, _ = lay((WJX, 5900.), 0., waco_segs(10.), (1.2, 2200., 2.1))
x0, y0, h0 = trk[0]
# straight back from the turn's start on heading h0 to the north-west corner (inside the sky walls with the wing tips: x -7100 or y 6980)
c, s_ = math.cos(math.radians(h0)), math.sin(math.radians(h0))
WLs = min((x0 - (-7100.)) / c, (6980. - y0) / -s_)
print("waco turn start (%.0f %.0f) heading %.1f, straight %.0f" % (x0, y0, h0, WLs))
# the last 0.5 s: down in the tree row by design (the story: it "clips the tree row on its left with the wing" and the tip
# tears off at ( -2412 6312 ); the crowns east of x -3340 under its left wing, and the one by the right tip at ( -2490 5120 ),
# are passed through low, as in .107 - the old glide was lower still and in them from x -5500)
WEX = ((-3145, 6293), (-3128, 6309), (-2913, 6392), (-2895, 6391), (-2502, 5114), (-2485, 5130), (-2412, 6312), (-2393, 6329))
def wV(s, tot):
    f = s / tot; return 1450. + 350. * (f ** 1.6)
wc = flown('waco', (WJX, 5900.), 0., waco_segs(WLs), (1.2, 2200., 2.1), wV,
           [(0., -5250.), (-1540., -6190.), (-200., zWJ + 25.), (-0.001, zWJ)],
           (4 * uWJ, 0., 3 * math.sin(math.radians(tWJ * 90))), 620., 7, crab=4., settle=18., exempt=WEX,
           low_tail=1.)

def v(x): return "( %.1f %.1f %.1f )" % tuple(x)
s = ["//-------------------------------------------------------------------",
     "// HZM coop [ground set pieces 2026-12-15] the gliders' approach out of the sky, every 0.05 s, ending on the junction with",
     "// their final glides. GENERATED by docs/tools/t1l1_housecrash/mkglapproach.py: do not edit",
     "//-------------------------------------------------------------------", "main:"]
for k, T in (('hsQ', hs), ('wcQ', wc)):
    for i, (p, a) in enumerate(T):
        s += ["\tlevel.%s[%d] = %s" % (k, i, v(p)), "\tlevel.%sA[%d] = %s" % (k, i, v(a))]
    s += ["\tlevel.%sN = %d" % (k, len(T) - 1)]
s += ["\tlevel.hsJY = %.1f" % HJY, "\tlevel.wcJX = %.1f" % WJX, "end"]
open(os.path.join(W, "gags", "coop_t1l1_glider_approach.scr"), "w", newline="\n").write("\n".join(s) + "\n")
print("gS", gS, "gT", gT)
