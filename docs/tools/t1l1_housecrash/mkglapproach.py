"""mkglapproach.py: the gliders' approach out of the sky before their crash paths (coordinator for the user 2026-12-15: "a real
approach in sight from the sky, ~8-10 s"). Both used to start outside the map (Horsa y 11000, Waco x -9500): the sky walls stand
at y ~7670 and x ~-7700, so each was in sight for only ~2.5-3 s. Now each flies a descending circuit INSIDE the sky volume and
hands over, at a junction, to its old analytic final glide (same position, heading, speed and descent rate there):
  Horsa  out of the dark high over the middle field, one full descending left orbit (r 1000; gliders spiralled down over
         their landing zone), north along x -1900, a 180 deg left turn (r 1100) past the barn onto the final south at x -4100;
         junction y 5500 (coop_t1l1_glider.scr::crash, phase A at t 3.667)
  Waco   from the east, west along y 7100 high over the north field, a 180 deg left turn (r 600) near the west sky wall onto
         the final east at y 5900; junction x -5500 (coop_t1l1_waco.scr::play, glide at t 2.222). Any later junction puts the
         end of the turn too low for the banked wing (the old final is only 100-300 u up east of x -5500)
Gliders keep their airspeed and come down steeply (the Horsa's big flaps); the bank follows the turn rate, capped.
Every sample, and each wing tip, is traced against the map (no sky wall, terrain or brush between samples) and kept 250 u
over the ground. Writes gags/coop_t1l1_glider_approach.scr. Run: python mkglapproach.py"""
import math, sys, numpy as np
sys.path.insert(0, r"H:\hzm_work\wt_t1l1crash\docs\tools\t1l1_housecrash")
from bspgeo import B
import choreo as C
W = r"H:\hzm_work\wt_t1l1crash"; DT = .05

def build(name, pJ, hJ, V0, V1, segs, zJ, vzJ, ztop, pitJ, rollw, tJ, span):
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
    PW = 1.35                                    # the drop goes as tau^1.35: steep early, flattening into the junction
    a = (ztop - zJ - vzJ * T) / T ** PW
    X = X[::-1]; H = H[::-1]
    out = []
    rate = [0.] + [(H[i] - H[i - 1]) / DT for i in range(1, len(H))]
    sm = np.convolve(np.pad(rate, 6, mode='edge'), np.ones(13) / 13, mode='valid')
    for i in range(n + 1):
        tau = T - i * DT                              # time before the junction
        z = zJ + vzJ * tau + a * tau ** PW
        vz = vzJ + PW * a * tau ** (PW - 1)
        V = V0 + (V1 - V0) * min(1, tau * V0 / tot)
        pit = math.degrees(math.atan2(vz, V)) + (pitJ - math.degrees(math.atan2(vzJ, V0)))
        # the bank follows the turn rate, but low down it shallows so the inner wing tip stays 150 u off the ground
        bmax = math.degrees(math.asin(max(0., min(1., (z - C.gz(X[i][0], X[i][1]) - 175) / span))))
        bank = -min(38., bmax, 0.55 * sm[i])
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

gS = C.gz(-4100, 4150); taH = (11000 - 4150) / 1500.; tH = (11000 - 5500) / 1500.; uH = 1 - tH / taH
hs = build('horsa', (-4100, 5500), 270., 1500., 1500., [('A', math.pi * 1100, 1100), ('L', 2600, 0), ('A', 2 * math.pi * 1000, 1000)],
           gS + 200 + 1300 * uH * uH, 2 * 1300 * uH / taH, -3800., 2 + 3 * uH, lambda t: 2 * math.sin(math.radians(t * 70)), tH, 660)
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
s += ["end"]
open(W + r"\gags\coop_t1l1_glider_approach.scr", "w", newline="\n").write("\n".join(s) + "\n")
print("gS", gS, "gT", gT)
