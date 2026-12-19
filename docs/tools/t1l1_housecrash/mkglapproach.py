"""mkglapproach.py: the gliders' approach out of the sky before their crash paths (coordinator for the user 2026-12-15: "a real
approach in sight from the sky, ~8-10 s"). Both used to start outside the map (Horsa y 11000, Waco x -9500): the sky walls stand
at y ~7670 and x ~-7700, so each was in sight for only ~2.5-3 s. Now each flies a descending circuit INSIDE the sky volume and
hands over, at a junction, to its old analytic final glide (same position, heading, speed and descent rate there):
  Horsa  [user 2026-12-19 "it does turns that seem unrealistic, may need to change where it approaches from"; was: a full
         descending left orbit r 1000 then a 180 deg left turn r 1100 at ~80 deg/s, banked to 38 deg, rolling out only at the
         junction with -13 deg still on the wing] released off to the east: a long straight glide west along y 6950, high
         and shallow, over the north field; ONE gentle 90 deg left turn (r 1650, ~45 deg/s, bank <= 24 deg, rolled in and out
         over ~1.5 s) onto a short straight, wings level, then the final south at x -4100; junction y 4800 (level.hsJY,
         coop_t1l1_glider.scr::crash phase A from there). The sky walls (y ~7680 north, x ~3650 east) bound it: a straight-in
         from the north has only ~2 k u, so the long leg runs east-west and the turn is the one bend.
  Waco   from the east, west along y 7100 high over the north field, a 180 deg left turn (r 600) near the west sky wall onto
         the final east at y 5900; junction x -5500 (coop_t1l1_waco.scr::play, glide at t 2.222). Any later junction puts the
         end of the turn too low for the banked wing (the old final is only 100-300 u up east of x -5500)
Gliders keep their airspeed and come down steeply (the Horsa's big flaps); the bank follows the turn rate, capped.
Every sample, and each wing tip, is traced against the map (no sky wall, terrain or brush between samples) and kept 250 u
over the ground. [2026-12-19] Also kept clear of the trees the trace cannot see (the card pines are not solid; the static
commontrees are render-only): 150 u over every crown within its radius + the span. Writes gags/coop_t1l1_glider_approach.scr
in this repo. Run: python mkglapproach.py"""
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

def build(name, pJ, hJ, V0, V1, segs, zJ, vzJ, ztop, pitJ, rollw, tJ, span, smw=13, bcap=38., rollout=0., PW=1.35, treechk=False):
    # walk back in time from the junction: segs = [(kind, length, radius)] in BACKWARD order; 'L' straight, 'A' a left turn
    # forward (heading rises forward, so it falls going back)
    tot = sum(s[1] for s in segs)
    p = np.array(pJ[:2], float); h = hJ; s = 0.; X = []; H = []; R = []
    k = 0; segs = list(segs); rem = segs[0][1]
    while True:
        X.append(p.copy()); H.append(h)
        if s >= tot - 1e-6: break
        f = s / tot; V = V0 + (V1 - V0) * f
        ds = min(V * DT, tot - s)
        kind, L, r = segs[k]
        step = min(ds, rem)
        p = p - step * np.array((math.cos(math.radians(h)), math.sin(math.radians(h))))
        if kind == 'A': h -= math.degrees(step / r)
        rem -= step; s += step
        if rem <= 1e-6 and k + 1 < len(segs): k += 1; rem = segs[k][1]
        # (a sample may straddle a segment end by < 1 step: the error is under a degree)
    n = len(X) - 1; T = n * DT
    # the drop goes as tau^PW (1.35: steep early, flattening into the junction)
    a = (ztop - zJ - vzJ * T) / T ** PW
    X = X[::-1]; H = H[::-1]
    out = []
    rate = [0.] + [(H[i] - H[i - 1]) / DT for i in range(1, len(H))]
    sm = np.convolve(np.pad(rate, smw // 2, mode='edge'), np.ones(smw) / smw, mode='valid')
    for i in range(n + 1):
        tau = T - i * DT                              # time before the junction
        z = zJ + vzJ * tau + a * tau ** PW
        vz = vzJ + PW * a * tau ** (PW - 1)
        V = V0 + (V1 - V0) * min(1, tau * V0 / tot)
        pit = math.degrees(math.atan2(vz, V)) + (pitJ - math.degrees(math.atan2(vzJ, V0)))
        # the bank follows the turn rate, but low down it shallows so the inner wing tip stays 150 u off the ground
        bmax = math.degrees(math.asin(max(0., min(1., (z - C.gz(X[i][0], X[i][1]) - 175) / span))))
        bank = -min(bcap, bmax, 0.55 * sm[i])
        if rollout > 0: bank *= min(1., tau / rollout)   # wings level onto the junction (the final glide has no bank)
        rol = bank + rollw(tJ - tau)
        out.append(((X[i][0], X[i][1], z), (pit, H[i], rol)))
    # checks: over the ground, and nothing (sky wall, terrain, brush) between samples, at the centre and the wing tips
    for i, ((x, y, z), (pt, yw, rl)) in enumerate(out):
        g = C.gz(x, y)
        assert z > g + 250, (name, i, x, y, z, g)
        if i:
            ax = C.axis((pt, yw, rl)) if hasattr(C, 'axis') else None
            for off in (0, span, -span):
                o = np.array((0., off, 0.)); 
                q0 = np.array(out[i - 1][0]) + (C.axis(out[i - 1][1]) @ o if off else 0)
                q1 = np.array(out[i][0]) + (C.axis(out[i][1]) @ o if off else 0)
                t = B.trace(tuple(q0), tuple(q1))
                assert t is None, (name, i, off, tuple(q0), tuple(q1), t and B.shaders[t[2]][0])
            assert z - span * abs(math.sin(math.radians(rl))) > g + 140, (name, i, 'wing tip low', z, g, rl)
    print(name, n, "steps, %.2f s; top %s; top pitch %.1f; max bank %.1f; junction %s" % (T, tuple(round(c) for c in out[0][0]),
          out[0][1][0], min(o[1][2] for o in out), tuple(round(c, 1) for c in out[-1][0])))
    return out

TREES = trees()

def build_horsa(span=660., X0=-4100., YS=4150., XE=3250., YL=6900., RT=1650., VA=1250., VB=1500., ztop=-4900.,
                zclear=-6230., ytree=5323., bcap=24., smw=21, zmid=330., zbarn=-6380., lead=5):
    """[user 2026-12-19] the Horsa, ALL the way to the strike (glider.scr::crash phase B at ( X0 YS gS+200 ), angles ( 2 270 0 ),
    1500 u/s): released off to the east, a long straight glide west along y YL (the north sky wall at ~7680 bounds it),
    ONE gentle 90 deg left turn (radius RT, banked <= bcap, rolled in and out over ~1.5 s) onto the final south along x X0,
    over the last pine on the final (the 670 u tree at ( -3945 5323 ), its crown over the line: zclear keeps the wing
    150 u over it) and down onto the field with full flap, flaring into the strike. The z profile is a monotone PCHIP
    along the track, so the descent never reverses. The old phase A glide (y 5500 .. 4150) is not used any more (level.hsJY)"""
    from scipy.interpolate import PchipInterpolator
    gS = C.gz(X0, YS)
    L1 = XE - (X0 + RT); LA = math.pi / 2 * RT; L2 = (YL - RT) - YS; tot = L1 + LA + L2
    def at(s):                              # position and heading at arc length s from the release
        if s <= L1: return np.array((XE - s, YL)), 180.
        if s <= L1 + LA:
            a = (s - L1) / RT; c = np.array((X0 + RT, YL - RT))
            return c + RT * np.array((-math.sin(a), math.cos(a))), 180. + math.degrees(a)
        return np.array((X0, YL - RT - (s - L1 - LA))), 270.
    # speed: VA on the long leg, building to VB by the end of the turn (it noses down)
    def V(s): f = min(1., s / (L1 + LA)); return VA + (VB - VA) * f * f * (3 - 2 * f)
    S = [0.]
    while S[-1] < tot: S.append(min(tot, S[-1] + V(S[-1]) * DT))
    S = np.array(S)
    sT = L1 + LA + (YL - RT - ytree)
    ze = gS + 200.
    # knots: the release, the turn, over the pine (sT), over the barn ridge east of the line (y 5050, its thatch at
    # -6421 under the left wing), then the flare into the strike
    sB = L1 + LA + (YL - RT - 5050.)
    zk = PchipInterpolator([0., sT - 2500., sT, sB, tot - 260., tot], [ztop, zclear + zmid, zclear, zbarn, ze + 30., ze])
    Z = zk(S); dZ = zk.derivative()(S)
    P = [at(s) for s in S]
    H = np.unwrap(np.radians([h for _, h in P])); H = np.degrees(H)
    n = len(S) - 1; T = n * DT
    rate = np.gradient(H, DT)
    sm = np.convolve(np.pad(rate, smw // 2, mode='edge'), np.ones(smw) / smw, mode='valid')
    # the pilot leads the turn: the bank comes in and goes off a quarter-window early, so the wings are level on the final
    # before it passes over the pine and the barn roof under its left wing
    sm = np.concatenate((sm[lead:], np.full(lead, sm[-1]))) if lead else sm
    out = []
    for i in range(n + 1):
        tau = T - i * DT
        x, y = P[i][0]; z = Z[i]
        pit = math.degrees(math.atan2(-dZ[i], 1.)) * .85          # nose down along the glide (positive = down)
        pit = pit + (2. - pit) * max(0., 1. - tau / .35)          # the flare: 2 deg at the strike, as phase B starts
        bmax = math.degrees(math.asin(max(0., min(1., (z - C.gz(x, y) - 175) / span))))
        bank = -min(bcap, bmax, 0.55 * sm[i])
        rol = bank + 2 * math.sin(math.radians(i * DT * 70)) * min(1., tau / .6)
        out.append(((x, y, z), (pit, H[i] % 360. if H[i] % 360. else 360., rol)))
    out[-1] = ((X0, YS, ze), (2., 270., 0.))
    for i, ((x, y, z), (pt, yw, rl)) in enumerate(out):
        g = C.gz(x, y)
        assert z > g + (250 if T - i * DT > 1. else 190), ('horsa', i, x, y, z, g)
        M = C.axis((pt, yw, rl))
        if i:
            for off in (0, span, -span):
                o = np.array((0., off, 90. if off else 0.))      # a high wing: its tips ~90 u over the fuselage centre
                q0 = np.array(out[i - 1][0]) + C.axis(out[i - 1][1]) @ o
                q1 = np.array(out[i][0]) + M @ o
                t = B.trace(tuple(q0), tuple(q1))
                assert t is None, ('horsa', i, off, tuple(q0), tuple(q1), t and B.shaders[t[2]][0])
        if i < n:          # the last sample is the designed strike into the mid-field tree line (phase B)
            for off in (0, span, -span, span / 2, -span / 2):
                q = np.array((x, y, z)) + M @ np.array((0., off, 90. if off else 0.))
                t = treehit(q)
                assert t is None, ('horsa', i, 'tree', off, tuple(q), t)
    dz = [out[i][0][2] - out[i + 1][0][2] for i in range(n)]
    print('horsa', n, "steps, %.2f s; top %s; max bank %.1f; max turn %.1f deg/s; steepest %.1f deg; end %s" % (T,
          tuple(round(c) for c in out[0][0]), min(o[1][2] for o in out), max(abs(sm)),
          max(math.degrees(math.atan2(d, V(S[i]) * DT)) for i, d in enumerate(dz)), out[-1][0]))
    return out, YS

hs, HJY = build_horsa(zclear=-6350., zmid=330., zbarn=-6440.)
gT = C.gz(-2250, 5900); taW = 7250 / 1800.; tW = 4000 / 1800.; uW = 1 - tW / taW
wc = build('waco', (-5500, 5900), 360., 1800., 1400., [('A', math.pi * 600, 600), ('L', 7500, 0)],
           gT + 91 + 1100 * uW * uW, 2 * 1100 * uW / taW, -4600., 4 * uW, lambda t: 3 * math.sin(math.radians(t * 90)), tW, 620)
def v(x): return "( %.1f %.1f %.1f )" % tuple(x)
s = ["//-------------------------------------------------------------------",
     "// HZM coop [ground set pieces 2026-12-15] the gliders' approach out of the sky, every 0.05 s, ending on the junction with",
     "// their final glides. GENERATED by docs/tools/t1l1_housecrash/mkglapproach.py: do not edit",
     "//-------------------------------------------------------------------", "main:"]
for k, T in (('hsQ', hs), ('wcQ', wc)):
    for i, (p, a) in enumerate(T):
        s += ["\tlevel.%s[%d] = %s" % (k, i, v(p)), "\tlevel.%sA[%d] = %s" % (k, i, v(a))]
    s += ["\tlevel.%sN = %d" % (k, len(T) - 1)]
s += ["\tlevel.hsJY = %.1f" % HJY, "end"]
open(os.path.join(W, "gags", "coop_t1l1_glider_approach.scr"), "w", newline="\n").write("\n".join(s) + "\n")
print("gT", gT)
