"""Pick reachable landing spots for the t1l1 supply bundles (2026-12-15).
Candidates: info_pathnodes (the AI nav graph = walkable ground) 900-2000 u from the barn centre, with
 - open sky above (no brush within 2500 u straight up: no roof, no clip ceiling),
 - no static model (trees, hedges, carts) within 140 u horizontally,
 - 380 u off every ring-1 enemy lane (entry -> goal segment) and 300 u off every entry/goal point,
 - outside the ring-1 hold circle (r 950 about (-3620,4930)) + 80 so the hold fight is not littered,
 - not lower than the surrounding terrain by > 40 u (no ditches / stream bed).
Prints the picks (greedy, >= 650 u apart, spread by bearing) and writes bundle_spots.json + .png."""
import sys, math, json, struct
sys.path.insert(0, r"H:\hzm_work\t1l1dz\tools")
from topview import *   # B, E, draw, P

BARN = (-3822, 5051)
SEP = float(sys.argv[3]) if len(sys.argv) > 3 else 650
LANE = float(sys.argv[1]) if len(sys.argv) > 1 else 380
DMAX = float(sys.argv[2]) if len(sys.argv) > 2 else 2000
RC, RR = (-3620, 4930), 950
ENT = [(-4920, 4890), (-4840, 4824), (-4844, 4656), (-4880, 3572), (-4876, 3692),
       (-3906, 2988), (-3266, 2292), (-3592, 2544), (-3540, 3298), (-4242, 2864), (-4302, 2320), (-2620, 2496),
       (-1554, 3206), (-1558, 3716), (-1894, 3528), (-2300, 3121), (-1862, 4020), (-1190, 3772),
       (-2468, 5120), (-2140, 4512), (-2268, 5400), (-2050, 5108), (-1609, 5292), (-1378, 4884), (-1022, 5104)]
GOAL = [(-4164, 5348), (-3016, 4996), (-3005, 5430), (-4152, 4772), (-3460, 4372)]

off, ln = struct.unpack_from("<ii", B.b, 12 + 25 * 8)
SM = []
for i in range(ln // 164):
    o = off + i * 164
    name = B.b[o:o + 128].split(b"\0")[0].decode("latin-1")
    x, y, z = struct.unpack_from("<3f", B.b, o + 128)
    SM.append((name, x, y, z))


def segd(p, a, b):
    ax, ay = b[0] - a[0], b[1] - a[1]
    L = ax * ax + ay * ay
    u = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(p[0] - a[0] - u * ax, p[1] - a[1] - u * ay)


# reachability on the engine nav mesh (the MP navdump): BFS from the poly under the barn's south goal
PL, LK = load_nav()
def poly_at(x, y, z):
    best = None
    for i, (a, vs) in PL.items():
        zs = [v[2] for v in vs]
        if not (min(zs) - 60 <= z <= max(zs) + 60): continue
        inside = False
        for k in range(len(vs)):
            x1, y1 = vs[k][:2]; x2, y2 = vs[k - 1][:2]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: inside = not inside
        if inside:
            dz = abs(sum(zs) / len(zs) - z)
            if best is None or dz < best[0]: best = (dz, i)
    return best[1] if best else None
start = poly_at(-3460, 4372, -6991)
seen = {start}; st = [start]
for i in list(LK): pass
UND = {}
for a, bs in LK.items():
    for b in bs: UND.setdefault(a, set()).add(b); UND.setdefault(b, set()).add(a)
while st:
    a = st.pop()
    for b in UND.get(a, ()):
        if b not in seen: seen.add(b); st.append(b)
print("nav polys", len(PL), "reachable from barn", len(seen), "start", start)

nodes = []
for e in E:
    if e.get('classname') == 'info_pathnode':
        nodes.append(list(map(float, (e.get('$origin') or e['origin']).split()[:3])))
cand = []
why = {}
for n in nodes:
    d = math.hypot(n[0] - BARN[0], n[1] - BARN[1])
    if not 900 <= d <= DMAX:
        continue
    def rej(k):
        why[k] = why.get(k, 0) + 1
    h = B.trace((n[0], n[1], n[2] + 40), (n[0], n[1], n[2] - 300))
    fl = [q for q in ((n[2] + 40 - 340 * h[0]) if h else None, B.terrain_z(n[0], n[1])) if q is not None and q < n[2] + 40]
    if not fl:
        rej("nofloor"); continue
    f = max(fl)
    if B.point_solid((n[0], n[1], f + 40)):
        rej("solid"); continue
    if B.trace((n[0], n[1], f + 60), (n[0], n[1], f + 2500)):
        rej("roof"); continue
    t = B.terrain_z(n[0], n[1])
    if t is not None and f < t - 40:
        rej("ditch"); continue
    if math.hypot(n[0] - RC[0], n[1] - RC[1]) < RR + 80:
        rej("inring"); continue
    if min(math.hypot(n[0] - p[0], n[1] - p[1]) for p in ENT + GOAL) < 300:
        rej("entry"); continue
    if min(segd(n, a, g) for a in ENT for g in GOAL) < LANE:
        rej("lane"); continue
    sm = min((math.hypot(n[0] - s[1], n[1] - s[2]) for s in SM if abs(s[3] - f) < 400), default=9999)
    if sm < 140:
        rej("model"); continue
    pi = poly_at(n[0], n[1], f)
    if pi is None or pi not in seen:
        rej("unreach"); continue
    a = math.degrees(math.atan2(n[1] - BARN[1], n[0] - BARN[0])) % 360
    cand.append((int(n[0]), int(n[1]), int(f), int(d), int(a), int(sm)))
print("nodes", len(nodes), "cand", len(cand), "rejected", why)
# greedy spread: walk the bearings, prefer nearer-to-1400 u, keep >= 650 u apart
cand.sort(key=lambda c: abs(c[3] - 1400))
pick = []
for c in cand:
    if all(math.hypot(c[0] - p[0], c[1] - p[1]) >= SEP for p in pick):
        pick.append(c)
    if len(pick) == 6:
        break
for p in pick:
    print("pick", p)
json.dump({"cand": cand, "pick": pick}, open(r"H:\hzm_work\t1l1dz\x\bundle_spots.json", "w"))
box = (BARN[0] - 2300, BARN[0] + 2300, BARN[1] - 2300, BARN[1] + 2300)
im, dr = draw(box, .2)
a = P(RC[0] - RR, RC[1] + RR); b = P(RC[0] + RR, RC[1] - RR); dr.ellipse([*a, *b], outline=(255, 255, 255), width=3)
for c in cand:
    q = P(c[0], c[1]); dr.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=(0, 160, 255))
for p in ENT:
    q = P(*p); dr.rectangle([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(255, 0, 0))
for i, c in enumerate(pick):
    q = P(c[0], c[1]); dr.ellipse([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8], outline=(255, 255, 0), width=3); dr.text((q[0] + 9, q[1]), str(i + 1))
im.save(r"H:\hzm_work\t1l1dz\x\bundle_spots.png")
