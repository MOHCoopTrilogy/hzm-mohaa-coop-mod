"""t1l1 own-view risers (2026-12-15, coordinator QA of bund4: the stock first-person parachute's risers are slab-thick,
flat, untextured and cover a third of the falling view). models/coop_t1l1/own_risers.tik: four thin webbing risers
(2 in wide, dark olive, lit by the scene) in the stock parachute.tik's model frame (its tik scale 0.52, same origin and
angles), from the suspension-line confluences down through his fists to his shoulders (below the view).
The stock strap surface is hidden by models/coop_t1l1/own_chute.tik (retail skd, `surface parachutestrap flags nodraw`).
Usage: python gen_risers.py <outdir> [retail parachute_baseframe.skd]"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, r"C:\mohaa-coop-dev\docs\proposals\c96_model_2026-10-18\tools")
import skx as X  # noqa: E402

OUT = sys.argv[1]
MD, TD, SD = (os.path.join(OUT, d) for d in ("models/coop_t1l1", "textures/coop_t1l1", "scripts"))
for d in (MD, TD, SD):
    os.makedirs(d, exist_ok=True)
rng = np.random.default_rng(5)

# dark olive drab webbing: weave ribs, darker edges
H, W = 64, 32
y, x = np.mgrid[0:H, 0:W]
a = np.array([62, 64, 40], float) + ((np.sin(y * 1.9) * 5) + rng.normal(0, 3, (H, W)))[..., None]
a[(x < 3) | (x > W - 4)] -= 14
Image.fromarray(np.uint8(np.clip(a, 0, 255))).save(os.path.join(TD, "riser_web.jpg"), quality=92)

S = 1 / 0.52                    # world units -> this model's units (tik scale 0.52)
WID = 2.0 * S                   # 2 in webbing
THK = 0.35 * S


def corner(p, n, uv):
    return (0, tuple(map(float, p)), tuple(map(float, n / (np.linalg.norm(n) + 1e-9))), (float(uv[0]), float(uv[1])))


def strap(pts, side):
    """a flat strap along the polyline pts, its broad face turned across (normal ~ y, toward the eye)"""
    out = []
    pts = [np.array(p, float) for p in pts]
    vlen = 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = b - a
        L = np.linalg.norm(d)
        t = d / L
        wv = np.cross(t, (0, 1, 0)); wv /= np.linalg.norm(wv)       # across the strap (mostly x)
        nv = np.cross(wv, t); nv /= np.linalg.norm(nv)               # face normal (mostly y)
        v0, v1 = vlen / 8.0, (vlen + L) / 8.0
        vlen += L
        for sg in (1, -1):                                           # both broad faces
            o = nv * THK * 0.5 * sg
            q = [a - wv * WID / 2 + o, a + wv * WID / 2 + o, b + wv * WID / 2 + o, b - wv * WID / 2 + o]
            n = nv * sg
            if np.dot(np.cross(q[1] - q[0], q[3] - q[0]), n) < 0:
                q = q[::-1]
            cs = [corner(q[k], n, uv) for k, uv in enumerate([(0, v0), (1, v0), (1, v1), (0, v1)])]
            out += [[cs[0], cs[2], cs[1]], [cs[0], cs[3], cs[2]]]
        for sg in (1, -1):                                           # the thin edges
            o = wv * WID * 0.5 * sg
            q = [a + o - nv * THK / 2, a + o + nv * THK / 2, b + o + nv * THK / 2, b + o - nv * THK / 2]
            n = wv * sg
            if np.dot(np.cross(q[1] - q[0], q[3] - q[0]), n) < 0:
                q = q[::-1]
            cs = [corner(q[k], n, uv) for k, uv in enumerate([(0, v0), (0.1, v0), (0.1, v1), (0, v1)])]
            out += [[cs[0], cs[2], cs[1]], [cs[0], cs[3], cs[2]]]
    return out


tris = []
for sx in (1, -1):
    conf = 19.0 * sx            # the stock lines meet at x +-19, y 0, z 73.5
    fist = (18.5 if sx > 0 else -22.0)
    for fy in (2.2, -2.2):      # front and rear riser of each side
        tris += strap([(conf, fy, 73.5), (fist, 16.0 + fy * 0.6, 31.0), (13.0 * sx, -3.0 + fy, -36.0)], sx)

# [bund5] the slabs were not the straps but the canopy's own suspension lines: each is a flat quad a few units wide
# that ends at the confluence just over his eye, so its last stretch fills the lens. The own canopy is rebuilt from the
# retail mesh (mainta pak1 models/static/parachute/parachute_baseframe.skd, bind pose, static): canopy, pack top and
# hands as they are; the 80 line triangles (the ones mapped to the texture's tiny line-colour patch) replaced by
# cords 0.3 in thick from the same skirt points to the same confluences; plus the risers above.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skdread as SR  # noqa: E402
RET = sys.argv[2] if len(sys.argv) > 2 else r"H:\hzm_work\t1l1dz\x\riser\parachute_baseframe.skd"
_, RS = SR.read(RET)
parts = {}
for name, t, V in RS:
    P = np.array([v[0] for v in V]); UV = np.array([v[1] for v in V]); N = np.array([v[2] for v in V])
    keep, tops = [], []
    for tr in t:
        if name == "parachutequarter" and UV[tr].max() < 0.05:
            tops += [P[q] for q in tr if P[q][2] > 300]
            continue
        if name == "parachutestrap":
            continue
        keep.append([(0, tuple(P[q]), tuple(N[q]), tuple(UV[q])) for q in tr])
    if keep:
        parts.setdefault(name, []).extend(keep)
    if tops:
        T = np.array(tops)
        sk = []                                    # the skirt ends, welded
        for q in T:
            if not any(np.linalg.norm(q - r) < 8 for r in sk):
                sk.append(q)
        cords = []
        CW = 0.3 * S / 2
        for q in sk:
            cf = np.array((19.0 * (1 if q[0] > 0 else -1), 0.0, 73.5))
            d = q - cf; L = np.linalg.norm(d); tt = d / L
            for ax in ((1, 0, 0), (0, 1, 0)):      # two crossed ribbons: seen from any side
                wv = np.cross(tt, ax); wv /= np.linalg.norm(wv)
                nv = np.cross(wv, tt)
                qd = [cf - wv * CW, cf + wv * CW, q + wv * CW, q - wv * CW]
                uv = (0.04, 0.04)
                for sg in (1, -1):
                    cs = [(0, tuple(x), tuple(nv * sg), uv) for x in qd]
                    if sg > 0:
                        cords += [[cs[0], cs[1], cs[2]], [cs[0], cs[2], cs[3]]]
                    else:
                        cords += [[cs[0], cs[2], cs[1]], [cs[0], cs[3], cs[2]]]
        parts["cords"] = cords
        print("lines", len(sk), "skirt points")
SHD = {"parachutequarter": "parachutequarter", "cords": "parachutequarter", "uk_pt_top": "uk_pt_top_nocull",
       "pt_hands": "pt_hands", "risers": "textures/coop_t1l1/riser_web"}
parts["risers"] = [[(c[0], c[1], c[2], c[3]) for c in tr] for tr in tris]
surfs, sl = [], []
for k, (nm_, crs) in enumerate(parts.items()):
    ss = X.split_surfaces(nm_ + "_", crs)
    surfs += ss
    sl += ["\tsurface %s shader %s" % (q[0], SHD[nm_]) for q in ss]
Pv = np.array([v[3] for s_ in surfs for v in s_[2]])
nm = "own_chute"
open(os.path.join(MD, nm + ".skd"), "wb").write(X.build_skd(nm, [("root", "worldbone")], surfs))
open(os.path.join(MD, nm + ".skc"), "wb").write(X.build_skc(["root pos", "root rot"], [[(0, 0, 0, 0), (0, 0, 0, 1)]], 0.1,
                                                           (Pv.min(0) - 1).tolist(), (Pv.max(0) + 1).tolist(),
                                                           float(np.linalg.norm(Pv, axis=1).max()) + 1))
open(os.path.join(MD, nm + ".tik"), "w", newline="\n").write(
    "TIKI\n// generated by gen_risers.py (t1l1 own-view canopy, 2026-12-15): the retail first-person parachute with thin cords\n"
    "// and thin olive webbing risers instead of its slab lines and straps\nsetup\n{\n\tscale 0.52\n\tpath models/coop_t1l1\n"
    "\tskelmodel %s.skd\n%s\n}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname effectentity\n\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n"
    % (nm, "\n".join(sl), nm))
open(os.path.join(SD, "coop_t1l1_riser.shader"), "w", newline="\n").write(
    "// generated by gen_risers.py (t1l1 own-view risers)\n\ntextures/coop_t1l1/riser_web\n{\n\tcull none\n\t{\n"
    "\t\tmap textures/coop_t1l1/riser_web.jpg\n\t\trgbGen lightingSpherical\n\t}\n}\n")
print("ok", len(tris), "tris", Pv.min(0).round(1), Pv.max(0).round(1))
