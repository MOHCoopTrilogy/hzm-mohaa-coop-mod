#!/usr/bin/env python3
"""gen_t1l2_edge.py - t1l2 (Spearhead, night): the map's edge as woods, and the south end of the convoy road opened.

WHY. User: "the outskirts of this map seem to just cut off, make it into woods" / "I can still see where the next map cuts off
near spawn" / "the back side of the convoy ... maybe remove the barbed wire/tank traps". The retail map closes its south, west and
north with 1024 u tall treeline cards (textures/misc_outside/treeline_center) behind hedges; the whole EAST side (x ~3300, from
the start to the north end) and the south-east corner have none: the ground ends against the sky.

WHAT. A mod copy of maps/t1l2_sml.bsp (the file server and clients load), three kinds of change:
  * lump 25/24 (static models + their baked colours): the map's own two trees and bush in woods outside the clip walls, and the
    map's own treeline picture on standing panels (models/static/coop_t1l2/card_*.tik) closing the east side and the gaps;
    colours are copied from the nearest original tree, panels take the light the retail cards are baked with;
  * the 4 barbwire + 4 hedgehog models across the road at y -5093 are taken out (not the ones at y 1514, 5796, 7700);
  * lump 12: their clip brushes (893-936) get the map's non-solid nodraw shader. The invisible wall there (brush 4007,
    common/clip = player + monster clip: no vehicle, bullet or rocket) stays.
Static models are render-only: nothing here can be walked into, blocks a shot or an enemy's path.
  WHERE NOT (bug-15105, "you spawned a bunch of trees at the dock"): the first version closed the whole east side with panels in the
    canal, one of them straight across the pier, and set trees on the ramp to it. Now the woods end on the bank: KEEP_OUT leaves the
    dock and its bank as the map has them, the ditch stays open to the canal, and site() refuses every tree, bush and panel over or
    beside water, on a road, or within MARGIN of a brush (wall, fence, building, pier, clip) or of another model. site() raises for
    a hand-set piece, so a wrong one cannot be built.
  HEIGHTS: ground() below, not gen_t1l2_woods.terrain_height: that one reads the 9 x 9 heights at 307 instead of 304 (the struct has
    3 bytes of padding at its end), so the last three columns of every 512 u patch came from the next row: 35 of 201 pieces hung up
    to 213 u in the air, 65 were sunk more than 30 u.
  * collision models for the convoy (bug-13821), added at the end of lumps 1, 11, 12, 13 and 14: the stock recipe for a solid
    vehicle is a brush model given to it as its collisionent (retail e1l3 truck_hull, t2l1 halftrack_mask; t1l2 has none), so
    those two are copied brush by brush, and the PaK 40 gets one built on its mesh. No surfaces: they are never drawn. The three
    script_objects that carry them (cv_col_truck, cv_col_ht, cv_col_gun) stand under the ground.
    The truck's side boards and cab are common/paperclip: grenades and shells hit them, a round goes through and the crew behind
    stays hittable. common/clip (v1.10.112) let the grenades through as well; common/woodclip stops the rounds too (BulletAttack
    looks for the exit surface without the entity it has just entered, so wood on a brush model is never passed).
    Chassis, bed, engine, wheels and the halftrack stop bullets.

  python gen_t1l2_edge.py <out.pk3> [preview.png]      (TREES_BASE = game root, read only)
"""
import json
import math
import os
import random
import struct
import sys
import zipfile

MAIN = r"C:\mohaa-coop-dev"
sys.path[:0] = [MAIN + r"\docs\tools", MAIN + r"\docs\proposals\t1l2woods_110", MAIN + r"\hzm-mohaa-coop-mod\_research\nohat"]
os.environ.setdefault("TREES_BASE", r"G:\GOG\Medal of Honor - Allied Assault War Chest")
import numpy as np  # noqa: E402
import gen_t1l2_woods as G  # noqa: E402
import gen_t1l1_ring2 as R2  # noqa: E402
import bsptrace  # noqa: E402

T, SEA = G.T, R2.SEA
STAMP = (2026, 12, 22, 0, 0, 0)
rnd = random.Random(1112)
TREES = {"commontree": ("static/tree_commontree.tik", (1.15, 1.7)), "oak": ("static/tree_oak.tik", (0.95, 1.4)),
         "bush": ("static/bush_regularbush.tik", (0.9, 1.4))}
OUT_STATICS = range(150, 158)
OUT_BRUSHES = range(893, 937)
NONSOLID = 32                    # textures/common/nodraw, contents 0x28000000
# collision models: targetname -> (map, targetname there, indexes of its brushes that let a round through)
METAL, SOFT = 6, 20              # t1l2_sml shaders: common/metalclip and common/paperclip, both contents 0x28000001
COL_STOCK = {"cv_col_truck": ("maps/e1l3.bsp", "truck_hull", (0, 1, 6, 7, 15)), "cv_col_ht": ("maps/t2l1.bsp", "halftrack_mask", ())}
# models/milkshape/pak40 at scale 2.5 (measured on the mesh; +x = the trails): convex prisms, xy outline + z range
COL_GUN = [
    ([(-58, -66), (4, -66), (4, 67), (-58, 67)], -40, 45),                       # wheels and shield
    ([(-173, -10), (65, -10), (65, 13), (-173, 13)], 12, 36),                    # barrel, breech
    ([(4, 20), (152, 94), (138, 114), (4, 46)], -40, -8),    # trails, spread
    ([(4, -44), (138, -106), (152, -88), (4, -20)], -40, -8),
]

# (x0, y0, x1, y1, spacing, share of oaks)
REGIONS = [
    (-1150, -5690, 1000, -5290, 270, .3),      # south, in front of the retail hedge and cards
    (1000, -6900, 3340, -5300, 215, .4),       # south-east corner, what the start looks at
    (2080, -5300, 2560, -2440, 400, .4),       # east of the start: a field with a few trees ...
    (2560, -5300, 3020, -2440, 255, .4),       # ... thickening ...
    (3020, -5300, 3340, -2440, 165, .4),       # ... into the wood's edge, on the bank of the canal
    (3130, -2440, 3300, -640, 160, .4),
    (3080, -60, 3280, 1180, 175, .4),
    (2790, 5250, 3080, 7500, 215, .4),         # north of the dock's keep-out
    (-2150, -6750, -2020, -5330, 250, .15),    # both verges of the convoy road, on to the bend
    (-1440, -6950, -1240, -5330, 235, .15),
    (-2480, -6600, -2240, -5300, 260, .3),
]
# (x0, y0, x1, y1): nothing is added here
KEEP_OUT = [
    (2640, 1250, 9000, 5150),                  # the dock, the way down to it, the bank on both sides of it, the railway bridge
]
MARGIN = {"commontree": 64, "oak": 64, "bush": 40}     # free space round a trunk
WATER_MARGIN = 72
TWIN = 420                                             # within this no two of a kind that look alike
BUSHES = [(-2160, -6700, -2010, -5250, 130), (-1455, -6900, -1290, -5250, 130), (1300, -5700, 3000, -5290, 260), (2050, -5300, 2700, -2500, 420)]
# undergrowth and three trees before the end of the retail treeline cards beside the road (-2544 -6272): from the wall across the road
# their edge was a straight upright line against the sky (x, y, kind, scale, yaw)
VERGE = [(-2420, -6190, "bush", 2.1, 40), (-2330, -6240, "bush", 1.7, 130), (-2455, -6330, "bush", 2.2, 220), (-2370, -6420, "bush", 1.9, 300),
         (-2250, -6330, "bush", 1.4, 15), (-2300, -6130, "bush", 1.5, 85), (-2395, -6270, "commontree", 1.2, 60), (-2280, -6470, "oak", 1.0, 200),
         (-2470, -6480, "commontree", 1.35, 310),
         # over the ends of the two panels at the ditch: their cut edge stood against the sky
         (3322, -8, "oak", 1.45, 75), (3300, 75, "commontree", 1.45, 20), (3328, -800, "oak", 1.4, 250), (3290, -880, "commontree", 1.3, 160)]
# standing treeline panels: polylines, 600 u a panel
CARDS = [
    [(1000, -6270), (1480, -6460), (1940, -6510)],
    [(2800, -5960), (3290, -5760), (3400, -5250), (3400, -4500), (3380, -3700), (3300, -3050), (3270, -2600), (3330, -2200), (3330, -800)],
    [(3320, 10), (3320, 1190)],
    [(2920, 7560), (2300, 7830), (1380, 7850)],
    [(-4660, -2150), (-4566, -2630)],
]


def ground(b):
    """(x, y) -> z of the drawn terrain: patches of 388 bytes, x / y (<< 6) at 36, base at 38, 9 x 9 heights at 304. A cell is drawn as
    two triangles; the lower of the two ways to cut it is taken, so nothing set on it can hang."""
    (o, n), cells = T.lumps_of(b)[22], {}
    for i in range(n // 388):
        p = o + i * 388
        x, y, bz = struct.unpack_from("<bbh", b, p + 36)
        h = b[p + 304:p + 385]
        for j in range(8):
            for k in range(8):
                c = [bz + 2 * h[(j + dj) * 9 + k + dk] for dj in (0, 1) for dk in (0, 1)]
                assert cells.setdefault(((x << 6) + 64 * k, (y << 6) + 64 * j), c) == c
    for (x, y), c in cells.items():            # patches meet without a step: the heights are read right
        r = cells.get((x + 64, y))
        assert r is None or (abs(c[1] - r[0]) <= 4 and abs(c[3] - r[2]) <= 4), (x, y)

    def z(x, y):
        kx, ky = math.floor(x / 64) * 64, math.floor(y / 64) * 64
        c = cells.get((kx, ky))
        if c is None:
            return None
        u, v = (x - kx) / 64.0, (y - ky) / 64.0
        d1 = c[0] + (c[1] - c[0]) * u + (c[3] - c[1]) * v if u > v else c[0] + (c[3] - c[2]) * u + (c[2] - c[0]) * v
        d2 = c[0] + (c[1] - c[0]) * u + (c[2] - c[0]) * v if u + v < 1 else c[3] + (c[2] - c[3]) * (1 - u) + (c[1] - c[3]) * (1 - v)
        return min(d1, d2)
    return z


def panel_files():
    """two halves of the treeline picture (1200 u a repeat, v 0.13-0.91 = 1024 u, both measured on the retail cards)"""
    ref_skd = open(os.path.join(R2.MAINMOD, "models", "coop_helmets", "us_helmetfit.skd"), "rb").read()
    ref_skc = open(os.path.join(R2.MAINMOD, "models", "coop_helmets", "us_helmetfit.skc"), "rb").read()
    ft = SEA.selftest_skc_writer(ref_skc)
    out = {}
    for name, u0 in (("card_a", 0.0), ("card_b", 0.5)):
        vl, tl = [], []
        for i in range(4):
            for j in range(3):
                x, z = -310 + 620 * i / 3.0, 1024 * j / 2.0
                vl.append(((0.0, -1.0, 0.0), (u0 + (x + 310) / 1240 * .517, .91 - .78 * j / 2.0), (x, 0.0, z)))
        for i in range(3):
            for j in range(2):
                a = i * 3 + j
                tl += [(a, a + 3, a + 4), (a, a + 4, a + 1)]
        skd = SEA.build_skd(name + ".skd", [("card", b"".join(struct.pack("<3i", *t) for t in tl), vl)], ref_skd[148:264], tail_from_ref=True)
        skc = SEA.build_skc(ft, (-311., -1., -1.), (311., 1., 1025.), 1070.0, SEA.CHANNELS, [(0.,) * 4, (0., 0., 0., 1.)])
        d = "models/static/coop_t1l2/"
        out[d + name + ".skd"], out[d + name + ".skc"] = skd, skc
        out[d + name + ".tik"] = ("TIKI\n// GENERATED by _research/t1l2edge/gen_t1l2_edge.py\nsetup\n{\n\tscale 1\n\tpath models/static/coop_t1l2\n"
                                  "\tskelmodel %s.skd\n\tsurface card shader coop_t1l2_edgecard\n\tlod_scale 100\n}\n\nanimations\n{\n\tidle %s.skc\n}\n"
                                  % (name, name)).replace("\n", "\r\n").encode()
    out["scripts/zz_coop_t1l2_edge.shader"] = (
        "// GENERATED by _research/t1l2edge/gen_t1l2_edge.py: textures/misc_outside/treeline_center for a static model\n"
        "coop_t1l2_edgecard\n{\n\tsurfaceparm nolightmap\n\tcull none\n\t{\n\t\tmap textures/misc_outside/treeline_cntr.tga\n"
        "\t\tdepthWrite\n\t\talphaFunc GE128\n\t\trgbGen static\n\t}\n}\n").replace("\n", "\r\n").encode()
    return out


def collision(b, L):
    """lumps 1, 11, 12, 13, 14 with the convoy's collision models appended"""
    g = {i: bytearray(b[L[i][0]:L[i][0] + L[i][1]]) for i in (1, 11, 12, 13)}
    sh = b[L[0][0]:L[0][0] + L[0][1]]
    assert sh[METAL * 140:].startswith(b"textures/common/metalclip\0") and sh[SOFT * 140:].startswith(b"textures/common/paperclip\0")
    ents = b[L[14][0]:L[14][0] + L[14][1]].rstrip(b"\0")

    def add(name, brushes, lo, hi, at):
        nonlocal ents
        first = len(g[12]) // 12
        for shader, sides in brushes:
            g[12] += struct.pack("<3i", len(g[11]) // 12, len(sides), shader)
            for pl in sides:
                g[11] += struct.pack("<3i", len(g[1]) // 16, shader, 0)
                g[1] += struct.pack("<4f", *pl)
        n = len(g[13]) // 40
        g[13] += struct.pack("<6f4i", *lo, *hi, 0, 0, first, len(brushes))
        ents += ('{\n"classname" "script_object"\n"targetname" "%s"\n"model" "*%d"\n"origin" "%d %d %d"\n}\n' % (name, n, *at)).encode()

    for k, (name, (mp, tn, soft)) in enumerate(COL_STOCK.items()):
        s = T.pak_read(mp)
        SL = T.lumps_of(s)
        m = [e for e in s[SL[14][0]:SL[14][0] + SL[14][1]].decode("latin1").split("}") if '"targetname" "%s"' % tn in e][0]
        n = int(m.split('"model" "*')[1].split('"')[0])
        *box, _, _, fb, nb = struct.unpack_from("<6f4i", s, SL[13][0] + n * 40)
        out = []
        for i in range(nb):
            fs, ns, _ = struct.unpack_from("<3i", s, SL[12][0] + (fb + i) * 12)
            out.append((SOFT if i in soft else METAL,
                        [struct.unpack_from("<4f", s, SL[1][0] + struct.unpack_from("<i", s, SL[11][0] + (fs + j) * 12)[0] * 16) for j in range(ns)]))
        add(name, out, box[:3], box[3:], (0, -2000 - 600 * k, -900))
    out = []
    for poly, z0, z1 in COL_GUN:
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        sides = [(-1, 0, 0, -min(xs)), (1, 0, 0, max(xs)), (0, -1, 0, -min(ys)), (0, 1, 0, max(ys)), (0, 0, -1, -z0), (0, 0, 1, z1)]
        for p, q in zip(poly, poly[1:] + poly[:1]):        # counter-clockwise: the outside is on the right
            nx, ny = q[1] - p[1], p[0] - q[0]
            r = math.hypot(nx, ny)
            nx, ny = nx / r, ny / r
            d = nx * p[0] + ny * p[1]
            assert all(nx * x + ny * y < d + .01 for x, y in poly), poly
            if abs(nx) < .999 and abs(ny) < .999:
                sides.append((nx, ny, 0, d))
        out.append((METAL, sides))
    add("cv_col_gun", out, (-173, -106, -40), (152, 114, 45), (0, -3200, -900))
    return {**{i: bytes(v) for i, v in g.items()}, 14: ents + b"\0"}


def main(out_pak, preview=None):
    b = T.pak_read("maps/t1l2_sml.bsp")
    L, zf, st = T.lumps_of(b), ground(b), G.statics(b)
    segs = [s for s in G.cards(b) if abs(s[0] - s[2]) + abs(s[1] - s[3]) > 1]
    for i in OUT_STATICS:
        assert ("barbwire" in st[i][0] or "hedgehog" in st[i][0]) and abs(st[i][1][2] + 5093) < 12, st[i][0]
    # clip brushes of the wire and the traps
    br = bytearray(b[L[12][0]:L[12][0] + L[12][1]])
    pl = np.frombuffer(b[L[1][0]:L[1][0] + L[1][1]], "<f4").reshape(-1, 4)
    for i in OUT_BRUSHES:
        fs, ns, sn = struct.unpack_from("<3i", br, i * 12)
        box = [pl[struct.unpack_from("<i", b, L[11][0] + (fs + k) * 12)[0]][3] for k in range(6)]
        assert -box[0] > -2180 and box[1] < -1300 and -box[2] > -5160 and box[3] < -5025, (i, box)
        struct.pack_into("<i", br, i * 12 + 8, NONSOLID)
    col_lumps = collision(b, L)
    br += col_lumps[12][len(br):]
    col_lumps[12] = bytes(br)
    roads = G.roads(b)
    orig = [(e[1], e[2]) for n, e, c in st if "tree" in n]
    road_line = [(-1740, -5000), (-1740, -6350), (-1860, -6780), (-2150, -7060), (-3500, -7128)]
    allcards = segs + [(*p, *q) for pl_ in CARDS for p, q in zip(pl_, pl_[1:])]
    B = bsptrace.BSP(b)
    B.brush_solid = lambda i: bool(B.shaders[B.brushes[i][2]][2] & 0x30001)      # solid, player clip, monster clip
    wet = [(lo, hi) for n, lo, hi in B.surfaces() if ("water" in n or "sludge" in n) and lo[2] > -330]
    # models that are no trees or bushes; the wire and the traps this file takes out do not count
    things = [(e[1], e[2]) for i, (n, e, c) in enumerate(st) if "tree" not in n and "bush" not in n and i not in OUT_STATICS]

    # the drawn road faces (a strip with its verge), triangle by triangle: the box of a bend is mostly field
    road_tris, dv, ix = [], L[4][0], L[5][0]
    for i in range(L[3][1] // 108):
        shn, _, typ, fv, nv, fi, ni = struct.unpack_from("<7i", b, L[3][0] + i * 108)
        if typ in (1, 3) and "road" in B.shaders[shn][0].lower():
            for k in range(0, ni, 3):
                t = [struct.unpack_from("<2f", b, dv + (fv + q) * 44) for q in struct.unpack_from("<3i", b, ix + (fi + k) * 4)]
                road_tris.append((min(q[0] for q in t), min(q[1] for q in t), max(q[0] for q in t), max(q[1] for q in t), t))
    assert road_tris

    def near_tri(x, y, t, m):
        o = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in zip(t, t[1:] + t[:1])]
        return all(v >= 0 for v in o) or all(v <= 0 for v in o) or min(G._seg_dist(x, y, (*p, *q)) for p, q in zip(t, t[1:] + t[:1])) < m

    def site(x, y, m):
        """why nothing may stand at (x, y) with m of free space round it, or None"""
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in KEEP_OUT):
            return "keep-out"
        z = [zf(x + dx * m, y + dy * m) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        if None in z:
            return "no ground"
        w = m + WATER_MARGIN
        for lo, hi in wet:
            if lo[0] - w < x < hi[0] + w and lo[1] - w < y < hi[1] + w:
                g = [zf(x + dx * w, y + dy * w) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
                if any(v is None or v < hi[2] + 12 for v in g):
                    return "water"
        if any(x0 - m < x < x1 + m and y0 - m < y < y1 + m and near_tri(x, y, t, m - 24) for x0, y0, x1, y1, t in road_tris):
            return "road"
        t = max(z) + 8
        if B.trace_box((x, y, t + 60), (x, y, t + 61), (-m, -m, -60), (m, m, 60)) or any(
                B.trace_box((x - m * dx, y - m * dy, t + h), (x + m * dx, y + m * dy, t + h)) for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)) for h in (10, 40, 90)):
            return "brush"
        if any((x - a) ** 2 + (y - c) ** 2 < (m + 40) ** 2 for a, c in things):
            return "model"

    refused = {}

    def ok(x, y, r, m):
        why = site(x, y, m)
        if why:
            refused[why] = refused.get(why, 0) + 1
            return None
        foot = [zf(x + dx, y + dy) for dx, dy in ((0, 0), (40, 0), (-40, 0), (0, 40), (0, -40))]
        if any(f is None for f in foot) or max(foot) - min(foot) > 45:
            return None
        if any((x - a) ** 2 + (y - c) ** 2 < 180 ** 2 for a, c in orig):
            return None
        if min(G._seg_dist(x, y, (*p, *q)) for p, q in zip(road_line, road_line[1:])) < r:
            return None
        if min(G._seg_dist(x, y, s) for s in allcards) < 60:
            return None
        # nothing behind a card as seen from the nearest spot a player can stand on
        vx, vy = min(max(x, -1290.), 1930.), max(y, -5190.)
        if y < -5200 and any(G._cross((vx, vy), (x, y), s[:2], s[2:]) for s in allcards):
            return None
        if y > -5200 and x > 1950 and any(G._cross((2000., y), (x, y), s[:2], s[2:]) for s in allcards):
            return None
        return min(foot) - 8.0

    def look(x, y, k, others):
        """size and turn, unlike every neighbour of the same kind"""
        near = [p for p in others if p[3] == k and (x - p[0]) ** 2 + (y - p[1]) ** 2 < TWIN ** 2]
        best = None
        for _ in range(60):
            sc, yaw = rnd.uniform(*TREES[k][1]), rnd.uniform(0, 360)
            d = min([min(abs(math.log(sc / p[4])) / .12, 1) + min(abs((yaw - p[5] + 180) % 360 - 180) / 50, 1) for p in near] or [2])
            if best is None or d > best[0]:
                best = (d, sc, yaw)
            if d >= 2:
                break
        assert best[0] > 1, (x, y, k, best)
        return best[1:]

    pts = []
    for x0, y0, x1, y1, sp, oak in REGIONS:
        for _ in range(int((x1 - x0) * (y1 - y0) / sp ** 2 * 14) + 40):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < min(sp, p[6]) ** 2 for p in pts):
                continue
            z = ok(x, y, 285, 64)
            if z is None:
                continue
            k = "oak" if rnd.random() < oak else "commontree"
            pts.append((x, y, z, k, *look(x, y, k, pts), sp))
    nt = len(pts)
    for x0, y0, x1, y1, sp in BUSHES:
        bs = []
        for _ in range(int((x1 - x0) * (y1 - y0) / sp ** 2 * 10) + 30):
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < sp ** 2 for p in bs):
                continue
            z = ok(x, y, 275, 40)
            if z is not None:
                bs.append((x, y, z + 4, "bush", *look(x, y, "bush", pts + bs), sp))
        pts += bs
    for x, y, k, sc, yaw in VERGE:
        assert site(x, y, MARGIN[k]) is None, (x, y, k, site(x, y, MARGIN[k]))
        pts.append((x, y, min(zf(x + dx, y + dy) for dx in (-30, 0, 30) for dy in (-30, 0, 30)) - 4.0, k, sc, yaw, 0))
    defs, col, n = bytearray(), bytearray(), 0
    for i, (name, e, c) in enumerate(st):
        if i in OUT_STATICS:
            continue
        defs += struct.pack("<128s3f3ffii", e[0], *e[1:7], e[7], len(col), e[9])
        col += c
    src = {k: [(e[1], e[2], c, e[9]) for nme, e, c in st if nme == v[0]] for k, v in TREES.items()}
    for x, y, z, k, sc, yaw, sp in pts:
        near = min(src[k], key=lambda t: (t[0] - x) ** 2 + (t[1] - y) ** 2)
        defs += struct.pack("<128s3f3ffii", TREES[k][0].encode(), x, y, z, 0., yaw, 0., sc, len(col), near[3])
        col += near[2]
    panels = []
    for line in CARDS:
        P = [np.array(p, float) for p in line]
        cum = np.cumsum([0] + [np.linalg.norm(q - p) for p, q in zip(P, P[1:])])

        def at(s):
            k = min(int(np.searchsorted(cum, s, "right")) - 1, len(P) - 2)
            return P[k] + (P[k + 1] - P[k]) * (s - cum[k]) / (cum[k + 1] - cum[k])
        m = max(1, int(round(cum[-1] / 590)))
        for k in range(m):
            p, q = at(cum[-1] * k / m), at(cum[-1] * (k + 1) / m)
            c = (p + q) / 2
            if k % 2:        # neighbours overlap by up to 60 u: not in one plane
                c = c + np.array([p[1] - q[1], q[0] - p[0]]) / np.linalg.norm(q - p) * 4
            yaw = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            # the foot follows the lowest ground under the panel; every 50 u of it has to be a place to stand
            on = [p + (q - p) * t / 12.0 for t in range(13)]
            for w in on:
                assert site(*w, 24) is None, ("panel", w, site(*w, 24))
            base = min(zf(*w) for w in on) - 6
            g = 9 + 5 * math.sin(k * 1.7) + 2 * math.sin(k * .6)
            panels.append((c[0], c[1], base, yaw, k % 2, np.linalg.norm(q - p) / 600.0, g))
    for x, y, z, yaw, h, sc, g in panels:
        defs += struct.pack("<128s3f3ffii", ("static/coop_t1l2/card_%s.tik" % "ab"[h]).encode(), x, y, z, 0., yaw, 0., 1.0, len(col), 12)
        col += bytes([int(g), int(g), int(g * 1.2)]) * 12
    nb = T.write_bsp(b, {**col_lumps, 24: bytes(col), 25: bytes(defs)})
    files = panel_files()
    files["maps/t1l2_sml.bsp"] = nb
    with zipfile.ZipFile(out_pak + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(files):
            zi = zipfile.ZipInfo(k, STAMP)
            zi.external_attr, zi.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(zi, files[k])
    os.replace(out_pak + ".tmp", out_pak)
    kinds = {k: sum(1 for p in pts if p[3] == k) for k in TREES}
    print("refused:", refused)
    print("statics %d -> %d: %s, %d treeline panels, 8 wire/trap models out, 44 clip brushes off; pak %d bytes"
          % (len(st), len(defs) // 164, kinds, len(panels), os.path.getsize(out_pak)))
    json.dump({"pts": pts, "panels": [tuple(map(float, p)) for p in panels]}, open(os.path.splitext(out_pak)[0] + ".json", "w"))
    if preview:
        from PIL import Image, ImageDraw
        S, X0, Y0, X1, Y1 = 8., -3800., -8100., 4500., 8200.
        im = Image.new("RGB", (int((X1 - X0) / S), int((Y1 - Y0) / S)))
        dr, P = ImageDraw.Draw(im), lambda x, y: ((x - X0) / S, (Y1 - y) / S)
        for gx in range(int(X0), int(X1), 64):
            for gy in range(int(Y0), int(Y1), 64):
                z = zf(gx + 32, gy + 32)
                if z is not None:
                    g, q = max(30, min(200, int(90 + z / 3))), P(gx, gy + 64)
                    dr.rectangle([q[0], q[1], q[0] + 8, q[1] + 8], fill=(g // 3, g // 2, g // 3))
        for x0, y0, x1, y1 in KEEP_OUT:
            dr.rectangle([*P(x0, y1), *P(x1, y0)], outline=(255, 60, 60))
        for lo, hi in wet:
            dr.rectangle([*P(lo[0], hi[1]), *P(hi[0], lo[1])], outline=(60, 110, 255))
        for x0, y0, x1, y1 in roads:
            dr.rectangle([*P(x0, y1), *P(x1, y0)], outline=(150, 110, 60))
        for s in segs:
            dr.line([P(*s[:2]), P(*s[2:])], fill=(255, 255, 255), width=2)
        for x, y, z, yaw, h, sc, g in panels:
            c, s_ = math.cos(math.radians(yaw)) * 300, math.sin(math.radians(yaw)) * 300
            dr.line([P(x - c, y - s_), P(x + c, y + s_)], fill=(0, 255, 255) if h else (255, 0, 255), width=3)
        for x, y in orig:
            q = P(x, y); dr.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(255, 255, 0))
        for p in pts:
            q, r = P(p[0], p[1]), 2 if p[3] == "bush" else 4
            dr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=(120, 255, 120) if p[3] != "oak" else (255, 160, 60))
        im.save(preview)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) if len(sys.argv) > 1 else print(__doc__)
